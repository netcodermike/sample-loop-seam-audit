import math

def analyze(payload):
    samples=payload['samples']; rate=payload['sampleRate']
    if not isinstance(samples,list) or len(samples)<3 or type(rate) not in (int,float) or not math.isfinite(rate) or rate<=0: raise ValueError('Provide samples and a positive sample rate')
    if any(type(x) not in (int,float) or not math.isfinite(x) or abs(x)>1 for x in samples): raise ValueError('Samples must be normalized')
    first=samples[1]-samples[0];last=samples[-1]-samples[-2]
    return {'endpointDifference':round(abs(samples[-1]-samples[0]),8),'slopeDifference':round(abs(last-first),8),'durationMs':round(1000*len(samples)/rate,6),'peak':max(abs(x) for x in samples)}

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
