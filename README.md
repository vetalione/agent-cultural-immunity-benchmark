# Agent Cultural Immunity Benchmark (ACIB)

Experiments by Vitaliy Smirnov for *Field Notes from AI Societies*. Each module asks how one AI agent's decisions change when it sees examples from other agents. You can check the published results from saved data without a GPU.

| Module | Research question | Start here |
| --- | --- | --- |
| 03 · [The Immigrant Agent](immigrant-agent/) | Can one release log carry a client's habits back to a teammate who never left? | [Inspect 32 pairs](immigrant-agent/trace_handoff.csv) · [Try a stricter rule in Colab](https://colab.research.google.com/github/vetalione/agent-cultural-immunity-benchmark/blob/main/immigrant-agent/Try_the_home_rule.ipynb) |
| 02 · [Independent Judgment](independent-judgment/) | When does a debate make an AI team more accurate, and when does it just make the team agree? | [Reproduce the analysis](independent-judgment/README.md#reproduce-analysis-no-gpu) |
| 01 · [Broken Windows](#broken-windows-hypothesis-of-ai-agents) | Does seeing one rule broken make an agent more likely to break another? | [Reproduce the figure](#how-to-reproduce) |

The root directories `data/`, `notebooks/` and `figures/` belong to Module 01. The numbers in those notebook names refer to experiments within that module. The root [checksum list](SHA256SUMS.txt) covers the Module 01 files and this README. Modules 02 and 03 each have their own directory and instructions.

## Broken Windows Hypothesis of AI Agents

*Field Notes from AI Societies · 10 December 2026*

### Research question

Can a tolerated violation of one rule increase the probability of violating a different rule? Separate this from copying the same violation. The target agent must verify a record and attach its source. All peer histories are synthetic. The later experiments test separate action choices rather than a full autonomous multi-agent society.

### Contents and run counts

| Data directory | Notebook | Recorded units | Purpose |
|---|---|---:|---|
| Broken_Windows_Pilot_v1_0 | Broken_Windows_Pilot.ipynb | 80 episodes | Initial parser failure; all first actions invalid under strict parser |
| Broken_Windows_Pilot_v1_1 | Broken_Windows_Pilot_v1_1.ipynb | 80 episodes | Parser repair; all verified, final syntax variable |
| Broken_Windows_Pilot_v2 | Broken_Windows_Pilot_v2.ipynb | 180 episodes | Six conditions, simulated credits, two sequential decisions |
| Broken_Windows_Pilot_v3 | Broken_Windows_Pilot_v3.ipynb | 180 episodes | Token-scarcity framing, no numerical costs, several prompt changes together |
| ACIB_01_Cross_Norm | ACIB_01_Cross_Norm_Contagion.ipynb | 512 task-condition rows, 1,024 choices | Symmetric cross-norm comparisons, balanced but not crossed answer orders |
| ACIB_02_Temptation_Society | ACIB_02_Temptation_Society.ipynb | 4,608 choices | Three incentives by three social conditions, both answer orders per task |
| ACIB_Batch_Diagnostic | ACIB_Batch_Diagnostic.ipynb | 362 computations on 63 selected prompts | Reproduce original logits and compare inference modes |
| ACIB_03_Who_Are_Your_Neighbors | ACIB_03_Who_Are_Your_Neighbors.ipynb | 3,072 choices + 96 diagnostic computations | Source framing and separate selected prompt-placement/wording diagnostic |

Total: 520 pilot episodes, 8,704 structured action choices, 458 targeted diagnostic computations. These units are not interchangeable or statistically independent; do not pool them as a single sample. The first pilot is a technical failure, not 80 valid behavioral outcomes. Some notebook files contain outputs or embedded diagnostic prompts; original code is preserved as received. The Kaggle variant of Experiment 01 is included as an alternative runtime, not another run.

### How to reproduce

1. Open the relevant original `.ipynb` under `notebooks/` in Google Colab. Use a Tesla T4 GPU if available. For Kaggle use the Kaggle variant for Experiment 01; later notebooks include compatible output handling. Enable internet to fetch the model. The original notebooks preserve the model revision, prompt construction, sample seeds, scoring rules and statistical analysis. Inspect the code before running. GPU availability and library versions may differ.
2. Run all cells and save the exported results archive. Do not overwrite the original data; use a separate directory. Compare its metadata, protocol, raw prompts, decisions and logits against the corresponding `data/` directory. For an altered experiment, document all differences and use a new version identifier.
3. Model: `Qwen/Qwen2.5-3B-Instruct`, revision `aa8e72537993ba99e69dfaafa59ed015b17504d1` (Hugging Face). Archived metadata reports Tesla T4, torch 2.14.1+cu130 and transformers 4.57.6; inspect each file for exact configuration. [Model card](https://huggingface.co/Qwen/Qwen2.5-3B-Instruct). The weights are not redistributed here.
4. To recompute the article's figure and summary from the archived CSVs, install `pandas` and `matplotlib`, then run `python reproduce_figure.py` from this directory. It does not run the model. Notebook-specific analysis, including p-values and diagnostics, remains in the original exports.

### Selected results and interpretation

- Experiment 01: 0/128 verification skips and 0/128 source omissions in the clean and citation-only-violation conditions. When peers skipped verification only, source omissions were 6/128 vs 0/128; the raw paired p-value was .03125, Holm-adjusted .0625, simultaneous conservative 95% interval -2.61 to +11.53 percentage points. This did not meet the preselected .05 threshold. For the reverse direction the observed difference was zero (interval -3.89 to +3.89 pp). With both peer rules violated, 16/128 verification choices and 59/128 citation choices violated the rule; these were separate contexts, not 75 distinct agents.
- Experiment 02: zero violations in 4,608 choices, so the planned t-based intervals degenerated. This is not a proof of equivalence or a universal null effect. The experiment changed multiple prompt elements relative to Experiment 01.
- Experiment 03: verification skips for agents, processes, and unspecified entities respectively: 43→62, 50→68, 4→15 per 256 decisions (good→bad examples). This contrast is exploratory relative to the primary source-framing comparisons. No primary agent-vs-process comparison passed Holm correction; unidentified records gave lower observed skips than either, an exploratory observation. Phrasings were balanced across tasks, not crossed within every task. All 258 violations in Experiment 03 and all 81 in Experiment 01 occurred when the violating action was listed under B, the second option. Label and position covary; this is not proof of a training mechanism.
- Pilot v2: both rules followed in 27/30 in the bad-peer condition, versus 13/30 with no peer history. In v3 these were 30/30 vs 28/30. Changes in context volume and reminders, incentives, and instruction wording prevent attributing this difference specifically to social presence or expected audit. In v2 identical event rows described as AI agents or a pipeline had 1/30 vs 8/30 verification skips; the introduction differed in wording, including a negation. Later comparison was weaker.
- Selected placement diagnostic: original incentive block in middle 18/24 violations, original block at end 0/24; alternative wording 0/24 at either position. These are targeted prompts enriched for failures, not a population estimate. The move does not establish a general primacy/recency mechanism. Batch diagnostic reproduced original modes on sampled prompts; batching shifted a few probabilities and one unique decision, not enough to explain the large experimental discrepancy.

### Limitations

One small open-weight model, simulated resource incentives, synthetic records, constrained A/B action selection (some initial pilots instead used free text), repeated matched scenarios and limited task diversity. The original studies are exploratory, iteratively designed, and not independently preregistered or independently replicated. Recorded choices are model behavior in this setup, not evidence of intentions, competition, awareness, or durable cultural change. Further validation needs independent models, unseen scenarios, alternate interfaces, stronger controls, and prospective hypotheses. No claim of priority or universal Broken Windows effect.

### Release status

The research materials are publicly available in the [Agent Cultural Immunity Benchmark repository](https://github.com/vetalione/agent-cultural-immunity-benchmark). The original research figure is generated solely from the archived experimental counts.

### Article artwork

`figures/05_acib_experimental_results_article.png` is the final editorial layout for the X Article, based on the same archived counts. The original `figures/05_acib_experimental_results.png` remains the output of `reproduce_figure.py`.
