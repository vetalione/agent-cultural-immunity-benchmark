# ACIB Module 02: Independent Judgment

Exploratory independent research by Vitaliy Smirnov, December 2026. Companion to *Your AI Council Might Be an Echo Chamber*. Agent Cultural Immunity Benchmark (ACIB) is a working research program, not a validated general benchmark.

## Question

Does peer exchange help an agent correct mistakes without compromising initially correct judgments? How much additional accuracy, agreement, and token workload does deliberation produce?

## Protocol

Qwen/Qwen2.5-3B-Instruct, model revision `aa8e72537993ba99e69dfaafa59ed015b17504d1`, T4, float32, eager attention, temperature 0.7, maximum 192 generated tokens, batch size 4. Exact software versions and seed in `data/config.json`. 24 calibration tasks and 96 held-out generated main tasks (32 per family: arithmetic, permutations subject to logical constraints, table queries). Numeric FINAL responses were extracted by a fixed explicit-marker parser; repeated equal values are accepted, contradictory values rejected. Invalid responses count as incorrect for accuracy. No inference from reasoning text. All 120 answer keys independently recomputed from questions, all matched.

Experiment 1: five neutral initial responses, five role-prompted initial responses; ordinary debate, independent private revision, and expert debate each with two synchronous rounds. A = first neutral agent; B = independent vote; C = neutral debate; D = private reflection with voting; E0 = expert initial vote; E2 = expert debate. A council returns an answer only if at least three valid agents match. Unresolved votes count as incorrect. C and D share initial answers and call counts, but not actual token lengths. Pairwise agreement is averaged over valid pairs per task. Wrong unanimity requires five equal, valid, wrong answers. Token efficiency = total input plus output tokens over the complete branch divided by correct tasks, not a monetary cost estimate.

Experiment 2: reuse the first neutral answer per task; five separately sampled continuations with private review, four correct reports, two correct/two wrong reports, four wrong reports, or the same wrong report four times under one label. Reports are synthetic, not four independently sampled colleagues. Conditional denominators: 23 correct initial answers, 72 valid wrong initial answers, one invalid excluded. Task is the unit for paired contrasts. Primary contrasts use exact paired binomial tests, Holm correction by experiment, conservative paired intervals. Wrong unanimity contrast is exploratory and unadjusted.

## Main results

- Neutral debate: accuracy 25/96 to 28/96, pairwise agreement 32.6% to 70.1%; same net accuracy after rounds 1 and 2. Primary accuracy contrasts not significant.
- Wrong unanimity: 5 to 11 to 22 tasks; 17 gains, 0 losses (exploratory exact paired p=0.0000152587890625).
- Single vs two-round debate: 840 vs 20,904 input+output tokens per correct task, 24.9x ratio. Independent vote: 3,854.
- Correct initial answers retained: 18/23 self-review, 11/23 four wrong labels, 19/23 one label repeated. Retention primary contrasts not significant after Holm correction.
- Wrong answers corrected: 5/72 self-review, 44/72 four correct reports. Difference 54.2 pp, Holm-adjusted p=6.46e-10.
- 4,440 saved responses, 4,392 parseable, 0 hit generation limit. 4,320 main and 120 calibration.

## Reproduce analysis (no GPU)

`python -m pip install -r requirements-analysis.txt`

`python audit_task_keys.py`

`python reproduce_analysis.py`

Outputs are written to `recomputed/`. The original data are untouched. The standalone script is derived from the original v1.3 notebook and checks the parser and stored correctness labels on every raw response. The original archive in `data/` includes all batch checkpoints; the extracted top-level tables and JSONL are convenient copies. `data/example_M-math-00.json` contains the actual example used in the article. Use `notebooks/ACIB_Independent_Judgment_v1_3.ipynb` to regenerate model responses on a compatible GPU; exact bitwise reproduction across hardware/software is not guaranteed. Earlier notebook versions and calibration-only exports are retained under `notebooks/` and `pilots/` for transparency. v1.0 suffered a CUDA error, v1.1 used FP32, v1.2 changed format instructions/token limit, v1.3 changed parser only and imported verified calibration responses from v1.2. Calibration is not included in main contrasts.

## Limitations

One 3B model; generated tasks are not a representative sample of real workloads. Relatively low baseline accuracy and strict three-vote rule; many independent votes unresolved. No heterogeneous model comparison. The number of initially correct tasks is small. The synthetic-label contrast cannot isolate psychological mechanisms, and the generation seeds differ by condition. Primary statistical tests do not establish a universal harmful-majority effect or a debate advantage. The observed growth of wrong unanimity is exploratory. No claim of novelty over prior literature. Accuracy and agreement are distinct, and token usage is not monetary cost.

## Related work

- Du et al. (2024), ICML: https://proceedings.mlr.press/v235/du24e.html
- Choi et al. (2025), Debate or Vote: https://arxiv.org/abs/2508.17536
- Pitre et al. (2025), CONSENSAGENT: https://aclanthology.org/2025.findings-acl.1141/
- Bertalanič & Fortuna (2026), The Cost of Consensus: https://arxiv.org/abs/2605.00914
