"""Reproducible computational pilot. Only --capture writes, once."""
import argparse
import hashlib
import json
import math
from pathlib import Path


ROOT = Path(__file__).resolve().parent


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def require(condition, message):
    if not condition:
        raise ValueError(message)


def encode(data):
    return json.dumps(data, sort_keys=True, indent=2, allow_nan=False) + "\n"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--capture", action="store_true")
    mode.add_argument("--verify", action="store_true")
    args = parser.parse_args()
    protocol = ROOT / "protocol.json"
    spec = json.loads(protocol.read_bytes())
    inputs = {path.name: digest(path) for path in ROOT.glob("ME-*.json")}
    require(inputs == spec.get("inputs_sha256", {}), "exchange fixture mismatch")
    result = {
        "id": spec["id"], "version": spec["version"], "evidence": spec["evidence"],
        "protocol_sha256": digest(protocol), "code_sha256": digest(Path(__file__)),
        "inputs_sha256": inputs, **experiment(),
    }
    output = ROOT / "result.json"
    data = encode(result)
    if args.capture:
        with output.open("x", encoding="utf-8") as file:
            file.write(data)
    else:
        require(output.read_bytes() == data.encode(), "result mismatch")
    print(encode(result["summary"]), end="")


def amplitude(values):
    # First harmonic of an evenly sampled full period.
    n = len(values)
    a = 2 * sum(x * math.cos(2 * math.pi * i / n) for i, x in enumerate(values)) / n
    b = 2 * sum(x * math.sin(2 * math.pi * i / n) for i, x in enumerate(values)) / n
    return complex(a, b)


def stress(width, block):
    # Equal-area rectangular cantilever with two perpendicular bending moments.
    h = 300 / width
    normal = [sample[0] for sample in block["samples"]]
    suspension = [sample[2] for sample in block["samples"]]
    mean = sum(normal) / len(normal)
    a = [(f - mean) * 6 * 80 / (width * h**2) for f in normal]
    b = [v * 6 * 80 / (h * width**2) for v in suspension]
    peak_bound = abs(amplitude(a)) + abs(amplitude(b))
    synchronized = max(abs(amplitude(a) + sign * amplitude(b)) for sign in (-1, 1))
    sampled = max(abs(x) + abs(y) for x, y in zip(a, b))
    require(sampled <= synchronized + 1e-4 and synchronized <= peak_bound + 1e-8,
            "phase envelope violated")
    require(sampled + 1e-4 >= synchronized * math.cos(math.pi / len(a)),
            "sampling bound violated")
    return peak_bound, synchronized


def experiment():
    source = json.loads((ROOT / "ME-02.json").read_bytes())
    require(source["producer"] == "ME-02@1.0", "wrong producer")
    train = [row for row in source["blocks"] if row["case"][2] < 10]
    test = [row for row in source["blocks"] if row["case"][2] > 10]
    require((len(train), len(test)) == (8, 4), "incomplete transfer")
    widths = [b for b in range(12, 26) if min(b, 300 / b)**2 * 300 / 12 >= 3800]
    scores = []
    for width in widths:
        pairs = [stress(width, event) for event in train]
        scores.append((width, max(x for x, _ in pairs), sum((2*y/100)**4 for _, y in pairs)))
    designs = {"square": math.sqrt(300), "peaks": min(scores, key=lambda x: x[1])[0],
               "paired": min(scores, key=lambda x: x[2])[0]}
    summary, cases = {}, []
    for name, width in designs.items():
        worst = 0
        for event in test:
            bound, amp = stress(width, event)
            for factor in (0.85, 1, 1.15):
                proxy = (2 * factor * amp / 100)**4
                cases.append({"arm": name, "case": event["case"], "scale": factor,
                              "amplitude_MPa": amp * factor, "independent_MPa": bound * factor,
                              "proxy": proxy})
                worst = max(worst, proxy)
        summary[name + "_width_mm"] = round(width, 5)
        summary[name + "_worst_proxy"] = round(worst, 6)
    return {"summary": summary, "cases": cases,
            "checks": {"area_mm2": 300, "minimum_I_mm4": 3800,
                       "train_scores": scores, "sample_vs_harmonic_bound": True}}



if __name__ == "__main__":
    main()
