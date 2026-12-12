# Sample Loop Seam Audit

Measure endpoint amplitude and slope discontinuities before looping normalized audio samples.

![Sample run from Sample Loop Seam Audit](docs/demo.webp)

## Run

Install Python 3.11 or newer. Run these commands from the repository root.

```sh
python app.py sample.json
```

Replace `sample.json` with a JSON file following the same structure. The app prints a JSON report to standard output.

Provide at least three normalized finite samples between -1 and 1 and a positive sample rate. The endpoint difference measures the last-to-first sample jump. The slope difference compares the first and last adjacent-sample slopes. These diagnostics help inspect a seam and do not guarantee inaudibility.

Set `maxTrimSamples` to a number from 1 to 128 to search nearby loop bounds, removing at most that many samples from each end. The suggestion minimizes the sum of amplitude and slope differences, with ties favoring fewer removed samples. It returns a zero-based start index and exclusive end index. The report retains the original loop metrics, and the input stays unchanged.

## Verify

Run `python check.py` with Python 3.11 or newer after the build step when applicable. The check verifies the bundled scenario and confirms that an invalid input returns an error.
