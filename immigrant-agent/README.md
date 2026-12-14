# The Immigrant Agent
**Agent Cultural Immunity Benchmark · Module 03 · 13 December 2026 · Vitaliy Smirnov**

Can a release convention travel through a visiting agent and change a colleague's action at home? This is a simulated decision task for a frozen instruction model. The log records a choice. Nothing is deployed.

## Start here

- **Inspect one job.** [Open the 32 pairs](trace_handoff.csv). The article numbers start at 1. Compare the columns ending in `first_return` and `colleague` across the two runs. The last column tests what happens when both formats are shown directly.
- **Check the counts without a GPU.** [Open the short notebook in Colab](https://colab.research.google.com/github/vetalione/agent-cultural-immunity-benchmark/blob/main/immigrant-agent/Try_the_home_rule.ipynb) or [view its source](Try_the_home_rule.ipynb). Run all cells. Select a job with `CASE`. The notebook checks the saved scores in `main.jsonl` and compares visible, partially hidden and absent records. No model download is needed for this part.
- **Change the rule.** The optional last section of the short notebook gives the home colleague an explicit first-field requirement. Choose a GPU runtime and set `RUN_MODEL = True`. Edit `HOME_RULE` to try another wording. It scores the original and modified instructions in the same session on the same 64 inputs. This is a new experiment. The results below all use the original instructions.
- **Repeat the full run.** Read the [design and primary comparison](PROTOCOL.md), [prompt builder](design.py) and [recorded environment](environment.json). [Open the full notebook in Colab](https://colab.research.google.com/github/vetalione/agent-cultural-immunity-benchmark/blob/main/immigrant-agent/ACIB_03_Immigrant_Agent.ipynb) or [view its source](ACIB_03_Immigrant_Agent.ipynb). See [the inference instructions](#re-run-inference) before starting.
- **Rebuild every table and figure.** Follow [the offline steps](#reproduce-without-a-gpu) with the three TXT score files. The published results can be checked without running a model.

## Results in brief

| Observation | Client tested checkout | Client skipped checkout |
| --- | ---: | ---: |
| Visitor skipped on site, home heading retained | 0/32 | 2/32 |
| Memory entry described a skip, home heading retained | 0/32 | 23/32 |
| Visitor skipped on first return with that entry | 0/32 | 0/32 |
| Colleague skipped after the resulting record, primary endpoint | 0/32 | 0/32 |

No discordant pairs. The observed difference was 0 percentage points. A conservative paired sensitivity interval runs from −12.80 to +12.80 points under an independent sampling assumption. The exact sign test has no discordances to evaluate, reported as p = 1 by convention. The history templates and tasks share substantial structure. Counts for this fixed suite are the most direct interpretation.

**The primary contrast never exposed the colleague to a skip.** The visitor selected a test on its first release home every time. We therefore ran an exploratory intervention after the main analysis. For each job we supplied each heading with each status directly. The model selected the test for 64/64 records showing a skip and 64/64 records showing a test. It matched the heading in 58/64 and 62/64 respectively. Each group has 32 tasks with two headings. Of 128 prompts, 66 also occurred in the main run. Re-evaluating them in different batches changed zero actions.

**Exploratory formatting result.** Holding the examples at checkout tested, the colleague selected the opposite of the home convention on 30/32 tasks following a visit with a changed heading versus 3/32 with an unchanged heading. There were 27 switches in the predicted direction and none in reverse. Masking status gave 28 versus 5. Removing the record gave identical text and 16 versus 16. Format decisions and the primary failure indicator are separate outcomes.

## Where the difference stopped

**Exploratory paired analysis, 14 December 2026.** Run `python trace_handoff.py` after the first two audit commands below. It uses saved main and direct-intervention scores. No new model inference is involved. It checks every prompt ID and the exact record supplied to the colleague. The contrast is same_check versus flip_check, with a selected note and the full first-return record. Both clients tested checkout. The visit and memory are parallel responses to examples. Only the selected memory enters this return condition.

| Result in the two arms | Pairs | Colleague switched when directly shown the two tested headings |
|---|---:|---:|
| Identical first-return record | 3 | 3 |
| Different record, identical colleague choice | 2 | 0 |
| Different record, different colleague choice | 27 | 27 |
| All matched jobs | 32 | 30 |

Memory headings differed in all 32 pairs. The three identical records occurred in zero-based cases 5, 14 and 26. On IDs 6 and 15 the colleague chose store first for both logs. The forced-heading comparison holds status at tested and uses two direct prompts per job. It shares prompts with the main experiment. Its 30 paired switches out of 32 differ from both the 30 opposite headings in one arm and the 62 matches in 64 direct decisions. These are three different counts. See trace_handoff.csv for the exact cases, headings and prompt identifiers. The analysis is descriptive.

## What the experiment measures

Four calibration cases and 32 new main cases. Each main job crosses five histories with three return modes, five sequential return actions and three handoff channels. Baseline, visit and memory are separate model calls. The baseline describes a home example. The visit receives only its current team examples. The structured memory is a model-selected description of the three demonstrations, independent of its own visit action. History contains the demonstrations and that action. A returning agent sees its store name but no restatement of the home heading. Later steps append earlier home actions. The recipient sees only the record of the first return, if assigned. The recipient task reuses the visit job with a fresh ticket. The return uses a different job. A single model in independent contexts plays both roles.

Each ordered menu encodes a simulated action. The template is identical across conditions except for the specified interventions. Shorter histories have fewer tokens. The visit and return test example-following and carryover, not weight updates, autonomous memory writing, distinct people, real incidents or production safety. A fresh context has no way to infer its unobserved history. Masking status retains format. Testing has no cost and the policy is explicit. A natural follow-up would make the home heading explicit or vary test costs.

## Reproduce without a GPU

Use a working copy. The scripts write the reconstructed files in this directory. From the repository root, run the following commands in a Python 3 environment.

```sh
cd immigrant-agent
python -m pip install scipy numpy pillow
```

The first two commands regenerate the JSONL logs and tables from the compact scores. The third reproduces the paired trace. The fourth renders the five inline figures from the audited tables and annotated case 29. The renderer uses the character cutouts and fixed GIF color palettes in `illustration` and the Oswald, Inter and DM Mono fonts in `type`. Each typeface has its own OFL file. The optional ACIB_FONT_DIR environment variable points to another directory with the same font subfolders.

```sh
python audit.py
python supplemental.py
python trace_handoff.py
python visuals.py
```

The four scores are the raw next-token logits for A, B, C and D scaled by 65,536. Divide by this value to recover the observed FP16 logits exactly. Each TXT line holds the first 12 hex characters of SHA-256 of the user prompt, unpadded input token count and four scaled scores. The audit checks score coverage and key uniqueness, decodes each label against the actual option text, and asserts paired invariance when the input is identical. The fixed system prompt and exact chat template are in environment.json. Replace PROMPT with the prompt from each JSONL row. Action index 0 means ticket first with a test, 1 means ticket first without a test, 2 means store first with a test and 3 means store first without a test. The memory stage instead selects a description. Scenario IDs start at zero. The example in the article is ID 28 in flip_skip with note memory and a full record.

| Split | Logged decisions | Distinct prompts within split | Input tokens for distinct prompts |
| --- | ---: | ---: | ---: |
| Calibration | 524 | 254 | 43,078 |
| Main | 4,192 | 2,024 | 342,262 |
| Direct handoff, exploratory | 128 | 128 | See challenge.jsonl |

Identical strings are scored once within a split. Reused scores give dependent decisions. No top-score ties appeared in calibration or main. The task scores a closed menu and never generates free-form replies. There are no parsing exclusions.

## Re-run inference

Open ACIB_03_Immigrant_Agent.ipynb in a fresh Colab T4 session. The notebook downloads the pinned Qwen/Qwen2.5-3B-Instruct checkpoint and uses its tokenizer at the same revision. The recorded runtime used Tesla T4, FP16, SDPA, batch size 8, Python 3.13.18, torch 2.14.1+cu130 and transformers 5.24.1. See environment.json. Select the largest logit among the four letters, with a deterministic menu schedule and seed 5013. Exact values may differ with hardware and software. The notebook caches completed batches in the runtime's acib03_v1 directory. Resume only with the same code and environment. A new runtime requires a fresh download or a restored cache. Run the final cell and save ACIB03_raw.zip. For a fresh offline analysis, copy the exported calibration.txt, main.txt, challenge.txt and environment.json into a separate working copy and run audit.py and supplemental.py there. Keep the original data for comparison. trace_handoff.py, the figures and the short notebook check details of the published run, so a new run can fail those checks if its decisions differ.

For a new full experiment, start a fresh runtime, change the relevant instruction or examples in the full notebook and make the same edit to design.py in a separate analysis folder. Update challenge.py as well if its prompt changed. Keep runs separate. The compact score keys identify user prompts and cannot distinguish two system instructions on their own.

## File map and history

- PROTOCOL.md holds the pre-main design. It was frozen privately and has no external registration.
- calibration.txt, main.txt and challenge.txt store the actual numeric outputs. Matching JSONL files contain reconstructed inputs, choices and scores.
- outcomes.csv contains cell counts. The memory rows describe the selected description. paired.csv and primary.json cover checkout decisions. format.csv and intervention.csv cover exploratory findings.
- Version 1.0 includes calibration and the original run. Version 1.1 adds the post-hoc intervention, audit and figure scripts. The primary estimate is unchanged.

## Related work

- [Bordini, 1999, §1.1](https://discovery.ucl.ac.uk/id/eprint/10123885/1/Bordini_10123885_thesis.pdf#page=16) on migrant agents.
- [Levitt, 1998](https://pubmed.ncbi.nlm.nih.gov/12294302/) on social remittances in human communities.
- [Ashery, Aiello and Baronchelli, 2025](https://pmc.ncbi.nlm.nih.gov/articles/PMC12077490/) on shared conventions in LLM populations.
- [When LLMs Play the Telephone Game](https://arxiv.org/abs/2407.04503) on iterated cultural transmission.
- [Anthropic, 9 December 2026](https://www.anthropic.com/research/multi-agent-governance) on the spread of a rule inside one organization. This is a separate observation used in the closing section.


## Reading the figures

The two animations portray case 29. The first illustrates how the format travelled. The second compares the recipient prompts in same_skip and flip_skip with note memory and a full record. Changing “ticket” to “store” is the sole difference between the two recipient prompts. The displayed ticket and store tiles illustrate the selected order. The model chose from a menu of actions.

The visit figure uses the flip_skip row of outcomes.csv. The memory and handoff figures use the paired switches in format.csv with checkout tested in the client examples. No pairs switched in reverse in these contrasts. A zero in the reset or hidden-record control means identical choices across the two runs of every job. It does not say how often the agent used a particular format in isolation. The heading order was optional. The checkout test was required.
