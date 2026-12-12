from pathlib import Path
import json
import subprocess
import sys
from app import analyze

root = Path(__file__).resolve().parent
spec = json.loads((root / "check.json").read_text(encoding="utf-8"))
command = [sys.executable if item == "{python}" else item for item in spec["command"]]
result = subprocess.run([*command, "sample.json"], cwd=root, check=True, capture_output=True, text=True)
report = json.loads(result.stdout)
assert all(report[key] == value for key, value in spec["expected"].items()), report
invalid = subprocess.run([*command, "check.json"], cwd=root, capture_output=True, text=True)
assert invalid.returncode == 2 and invalid.stderr, "Malformed input was accepted"
trimmed = analyze({"samples": [1, 0, 0, 0, 1], "sampleRate": 1000, "maxTrimSamples": 1})
assert trimmed["suggestedBounds"] == {
    "startSample": 1, "endSampleExclusive": 4, "endpointDifference": 0, "slopeDifference": 0, "durationMs": 3,
}
same = analyze({"samples": [0, 0, 0, 0], "sampleRate": 1000, "maxTrimSamples": 1})
assert same["suggestedBounds"]["endSampleExclusive"] == 4
for variant in ({"sampleRate": 5e-324}, {"maxTrimSamples": 129}, {"maxTrimSamples": True}):
    try:
        analyze({"samples": [0, 0, 0], "sampleRate": 1000, **variant})
    except ValueError:
        continue
    raise AssertionError(f"Accepted invalid variation: {variant}")
print("Sample, bounded trim, tie handling, numeric limits, and invalid input checks passed.")
