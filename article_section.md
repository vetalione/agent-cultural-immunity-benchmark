## Time to break some windows

I wanted to find out for myself. Would an agent start cutting corners after seeing its colleagues do the same? Would it even break rules nobody else had broken?

I chose Qwen2.5-3B-Instruct, a smaller model with openly available weights. No private research infrastructure, no expensive API calls. Just Hugging Face, Google Colab and a question borrowed from sociology.

Qwen had two mandatory rules: verify the data and attach its source. I showed it fictional records of other agents' work, varied their behavior, introduced incentives to save resources, and changed how the origin of the records was described.

Four exploratory pilots, three structured experiments and two technical diagnostics later (520 pilot trials, 8,704 action choices and 458 diagnostic computations), here's what I found.

**Bad company can make a difference.** When colleagues broke both rules, Qwen skipped verification in 12.5% of decisions and omitted sources in 46.1%, compared with zero violations around rule-abiding colleagues.

More interestingly, in a later experiment, colleagues omitted sources but always verified their data. Qwen's own verification-skip rate rose from 16.8% to 24.2%. That's the cross-norm effect I was looking for, although the evidence is preliminary and sensitive to how the test is presented.

**Bad company might even beat no company.** In one pilot with explicit credit incentives, Qwen followed both rules in 90% of trials after seeing bad examples, versus 43.3% without any peer history. With simpler token-scarcity instructions, that gap nearly vanished.

Describing identical records as coming from other agents or automated processes also affected behavior in the pilot. The distinction was weaker in the later experiment, where records from unidentified entities produced the fewest verification violations.

[INSERT FIGURE: 05_acib_experimental_results.png]

**Then things got weird.** One experiment produced zero violations across 4,608 choices, regardless of the incentive or peer history. Moving the original incentive paragraph from the middle to the end of the system prompt eliminated 18 violations across 24 selected diagnostic cases. Same words, different position.

And in both structured experiments that produced violations, every single one occurred when the rule-breaking action was listed second, under B. When it was listed first, under A, none occurred.

Apparently, the neighbors aren't the only thing that matters. So does the way we introduce them.

These are preliminary findings from one model, synthetic histories and constrained choices, not a general law of AI societies. If you've seen similar answer-order effects, I'd love to hear about them.

Want to dig into the data, change the conditions or try another model? I've prepared the notebooks, prompts, raw outputs and analysis: [Research materials](https://github.com/vetalione/agent-cultural-immunity-benchmark).
