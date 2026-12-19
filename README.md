# Contraprova

Check two recorded LLM runs before shipping a prompt change. No model credentials or network calls required.

```sh
python verdictdiff.py cases.jsonl baseline.jsonl candidate.jsonl
```

Both fixtures pass 50%. The candidate fixes the FAQ but breaks routing. The default gate exits 1 on that regression. Set --budget 1 to tolerate one loss. Exit 2 signals malformed or unpaired inputs.

## Contract

Use one JSON object per line with a unique string id. Runs carry a text output. Cases accept a group and lists of required substrings (contains), forbidden substrings (excludes), or required top-level object keys (json_keys). Matching ignores case for substrings. All rules must pass. Reports omit raw responses.

The two-sided exact McNemar test compares fixes and losses under equal odds among discordant pairs. Interpret it only for independent cases. The gate counts pass-to-fail transitions regardless of significance. It cannot measure semantic quality or rule changes within an already failing case. Inputs fit in memory.

Python 3.12. Run `python -m unittest` to verify pairing and scoring.
