import math


def seam(samples, start, end):
    outgoing_slope = samples[start + 1] - samples[start]
    incoming_slope = samples[end - 1] - samples[end - 2]
    return abs(samples[end - 1] - samples[start]), abs(incoming_slope - outgoing_slope)


def duration_ms(count, rate):
    result = count / rate * 1000
    if not math.isfinite(result):
        raise ValueError("The loop duration exceeds the supported numeric range")
    return round(result, 6)


def suggest_bounds(samples, limit, rate):
    count = len(samples)
    original = seam(samples, 0, count)
    best = (sum(original), 0, 0)
    best_seam = original
    for start in range(min(limit, count - 3) + 1):
        for right in range(min(limit, count - start - 3) + 1):
            measures = seam(samples, start, count - right)
            score = (sum(measures), start + right, start)
            if score < best:
                best = score
                best_seam = measures
    _, removed, start = best
    end = count - (removed - start)
    return {
        "startSample": start,
        "endSampleExclusive": end,
        "endpointDifference": round(best_seam[0], 8),
        "slopeDifference": round(best_seam[1], 8),
        "durationMs": duration_ms(end - start, rate),
    }


def analyze(payload):
    samples = payload["samples"]
    rate = payload["sampleRate"]
    if (not isinstance(samples, list) or len(samples) < 3
            or type(rate) not in (int, float) or not math.isfinite(rate) or rate <= 0):
        raise ValueError("Provide samples and a positive sample rate")
    if any(type(value) not in (int, float) or not math.isfinite(value) or abs(value) > 1 for value in samples):
        raise ValueError("Samples must be normalized")
    limit = payload.get("maxTrimSamples", 0)
    if type(limit) is not int or not 0 <= limit <= 128:
        raise ValueError("maxTrimSamples must be an integer between 0 and 128")
    amplitude, slope = seam(samples, 0, len(samples))
    report = {
        "endpointDifference": round(amplitude, 8),
        "slopeDifference": round(slope, 8),
        "durationMs": duration_ms(len(samples), rate),
        "peak": max(abs(value) for value in samples),
    }
    if limit:
        report["suggestedBounds"] = suggest_bounds(samples, limit, rate)
    return report

if __name__ == "__main__":
    import json
    from pathlib import Path
    import sys
    try:
        path, = sys.argv[1:]
        result = analyze(json.loads(Path(path).read_text(encoding="utf-8")))
        print(json.dumps(result, ensure_ascii=True, allow_nan=False))
    except (OSError, ValueError, TypeError, KeyError, AttributeError, OverflowError) as error:
        print(f"Invalid input: {error}", file=sys.stderr)
        sys.exit(2)
