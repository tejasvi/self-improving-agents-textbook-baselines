# Generality pilot: Terminal-Bench 2.1, five current models (written 2026-12-29 before any scored run)

Question: does the simple fix from the paper (L: 16,000-token output limit, answer every tool call, one re-prompt after a
cut-off, 40-turn limit) also help on another benchmark and on current models, and does the agent evolved on
LiveCodeBench carry over?

- Tasks: Terminal-Bench 2.1, repository commit 12b7565679ce5006230b820666353673a133db93, 89 tasks, native time limits
  and resources, Harbor 0.32.0 (commit 421c5f123bf34be9ed7f2611e11c5d6d361144d1), Docker.
- Models (Vertex AI, default reasoning settings): claude-opus-5-6, claude-sonnet-5-6, gemini-4-neon, gemini-helium,
  claude-haiku-5-5 (link to the paper). Grok 4.7: blocked by organisation policy on 2026-12-29.
- Agents, code unchanged: seed (DGM initial agent, 4,096-token limit), cap16k (seed with 16,000), L, redesign (opus_r2,
  the best of the five logged Opus redesigns), evolved (loop 3's best agent, g024_0; tuned to LiveCodeBench: its prompt names
  solution.py).
- Budget per run: Opus $2, Sonnet/Neon/Helium $1, Haiku $0.25. Total ceiling $2,450 of model spend.
- Same for all agents: portable Python, git installed if missing, a temporary git repository in the working directory
  when there is none, removed before grading. Thinking blocks are not returned to Claude between turns (as in the paper).
- One tool call per response, as in the paper.

## Stage 1 (trial)
Ten tasks drawn with random.Random(20261229): count-dataset-tokens, extract-moves-from-video, feal-differential-cryptanalysis, fix-code-vulnerability, make-mips-interpreter, polyglot-rust-c, regex-log, torch-pipeline-parallelism, tune-mjcf, winning-avg-corewars.
Agents seed and L, five models, one run each: 100 runs, at most $105.
Continue to stage 2 only if (a) the pooled pass rate of seed and L together lies between 10% and 90%, and (b) at least
3 of the 50 seed runs ended on an output cut-off (last response stopped by max_tokens). Runs lost to infrastructure (setup
failure, proxy or API error) are repeated once and reported. Stage-1 results are not merged into stage 2.

## Stage 2
Five agents x 89 tasks x five models, one run each (2,225 runs).
- Primary: L minus seed, pass rate, pooled over models with equal weight; 95% interval by bootstrap over tasks.
- Secondary: cap16k minus seed; L minus cap16k; evolved minus L; redesign minus L; L minus seed per model (Holm over the
  five models).
- Budget-exhausted, timed-out and crashed-agent runs count as failures; their numbers are reported per agent and model.
- About 13 points is the smallest per-model difference this size detects reliably.
- A full study is proposed only if L minus seed is above 0 with its 95% interval, or evolved minus L is.
