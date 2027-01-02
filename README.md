# Local AI Index

Which AI model runs best on your computer, how fast it writes, and how smart it is. Free to use.

**[Pick your computer on the Index](https://greencube.app/local-ai-index)**

This repository holds the numbers behind that page: 708 open models, 200 computers and 8,847 speed tests, with a link to where each one came from.

## Send your speed

It takes about five minutes, and slow results help just as much as fast ones.

1. Get [llama.cpp](https://github.com/ggml-org/llama.cpp/releases) and run `llama-bench -m your-model.gguf -ngl 99 -o json`
2. Paste what it prints into the [speed form](../../issues/new?template=speed.yml)

A script checks it and answers in the issue. If the speed is possible for that computer, a person adds it with your name on it, or without it if you prefer. You can also use Ollama, LM Studio or any other app and type the speed it shows.

What we need most: AMD and Intel cards, 8 and 12 GB cards, and models that sit partly in RAM. For those, please add your RAM type and speed.

## What is in the data

| File | What it holds |
|---|---|
| [speeds.csv](data/speeds.csv) | The middle speed for each model on each computer, with the slowest, the fastest and the engine it was tested with |
| [other-engines.csv](data/other-engines.csv) | Speeds with Basalt, Strata, vLLM and other engines, with and without guessing ahead (a draft model) |
| [models.csv](data/models.csv) | Size, licence, maker, score, which tests each model has taken and what it runs on |
| [computers.csv](data/computers.csv) | Memory and memory speed of each computer |
| [tests.csv](data/tests.csv) | 2,907 single tests whose sources allow copying |
| [linked-tests.csv](data/linked-tests.csv) | The other 5,940 tests: the model, the computer and a link to the number |
| [set-aside.csv](data/set-aside.csv) | 638 tests we don't count, and why |
| [sources.csv](data/sources.csv) | The people and projects who ran the tests, with their licences |
| [community/speeds.csv](community/speeds.csv) | Results sent through the form |

## How it works

**Speed.** Tests of the 4-bit version of a model, one user, no draft model. We show the middle result and the range around it, always from one engine. Other engines, and speeds with a draft model, are in `other-engines.csv`.

**Score.** The share of questions a model gets right, averaged over six public tests: GPQA Diamond, OTIS Mock AIME, MMLU-Pro, SWE-bench Verified, BFCL and IFBench. No model has taken all six, so missing ones are worked out from the tests it did take. When we hid the known results of 63 models and worked them out again, half came within 3 points. A model gets a rank once two testers other than its maker have tested it, or one has and that tester’s results alone pin the score to within 5 points. If only its maker has tested it, the score is shown without a rank, and `tested_by` in models.csv says so. When a maker's numbers and other people's are more than 10 points apart, we use the other people's. Last updated on 29 December 2026.

**What we don't count.**

| Tests | Why |
|---|---|
| 333 | Faster than the computer's memory can deliver |
| 253 | The app wasn't using the graphics card properly |
| 33 | About three times away from everything else known about that model and computer (17 pairs) |
| 18 | The model was running from the disk |
| 1 | A 30,000-token chat was already open |

**What to be careful with.** The tests come from different people, versions and settings, so a small gap between two numbers means nothing. When a model sits partly in RAM, the speed depends a lot on the RAM, and most sources don't say which RAM they had.

The scripts are in [method](method). They need the original files, which we can't share when a source doesn't allow it, so read them as a description of each step. The check that runs on the form is in [scripts/check.py](scripts/check.py), and it runs on any computer with Python.

## Found a mistake?

[Tell us](../../issues/new?template=mistake.yml), with a link if you have one. If your own results are here and you want them changed or removed, say so and we will do it.

## Who makes this

The team behind [GreenCube](https://greencube.app), an open-source app that runs AI models on Windows and Linux. The 25 speeds we measured ourselves are marked `GreenCube` in the source column and follow the same rules as the rest.

## Licence

Our own data is [CC BY 4.0](LICENSE-DATA.md) and the scripts are [MIT](LICENSE). Tests from other people keep the licence of their source, shown on every row. To credit the Index, link to https://greencube.app/local-ai-index.
