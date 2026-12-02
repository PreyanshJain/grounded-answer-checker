# Grounded or not

A small, deterministic checker that compares each sentence in an answer with the closest sentence in a reference document. It uses content-word overlap and returns `supported`, `partially_supported`, or `unsupported`, plus the matched reference sentence and a similarity score.

## Run it

Requires Python 3.10 or newer. From this folder:

```powershell
python grounded.py examples/policy.txt "Unused items can be returned within 30 days of delivery."
```

Or provide the answer on standard input:

```powershell
Get-Content answer.txt -Raw | python grounded.py examples/policy.txt
```

The output is JSON, with one object per answer sentence. Thresholds are visible in `grounded.py`: scores of 0.75 or higher are supported, 0.35 or higher are partial, and lower scores are unsupported.

## Check the examples

```powershell
python -m unittest discover -s tests -v
```

The tests cover a supported claim, an unsupported claim, and a claim that mixes a supported detail with an unmentioned promise.

## What it gets wrong

Word overlap is not meaning. A paraphrase using different words can be marked unsupported, while a sentence that repeats policy words but reverses their meaning can look supported. It also compares against one reference sentence at a time, so it may miss support spread across sentences. I would improve it by adding explicit negation and contradiction checks, and by evaluating more varied paraphrases before setting the thresholds.
