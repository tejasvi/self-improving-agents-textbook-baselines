# Pilot log (additions to PILOT_PROTOCOL.md, sha256 88f586bf...)
- 2026-12-29 10:13Z first start void: Docker ran out of private networks; containers did not start or were killed. $0.15 of
  model calls, no result used. Folder void1 on the machine. Larger pool set, images pre-pulled, restarted 10:16Z.
- 10:22Z, stage 1 about a fifth done, no arm comparison made: provider safety filters decline
  feal-differential-cryptanalysis for Opus 5.6, Sonnet 5.6, Neon and Helium at the first call, for both agents. Not worked
  around. Rule for both stages: a refused run counts as a failure; refusals (Claude stop reason "refusal"; Gemini calls with
  zero tokens in and out) are reported per agent and model, and a sensitivity analysis drops every task-model pair in which
  any agent was refused at its first call.
- 10:30Z reference solutions: 75 of the first 81 pass; failures build-cython-ext, mcmc-sampling-stan, protein-assembly (package or
  solver drift), qemu-alpine-ssh, qemu-startup, install-windows-3.11 (emulation without /dev/kvm). All 89 tasks are kept: the
  environments start, and agents may solve them by other means. None is in the stage-1 sample.
- 10:46Z 91 of 100 stage-1 runs in: pooled pass rate about 53%, 20 of 48 seed runs ended on an output cut-off. Both conditions hold
  whatever the last 9 runs give, so stage 2 starts now. Global cap $2,440 (stage 1 included). 10 runs at a time per model.
- 11:14Z stage 1 complete (100 runs). The two runs whose grading hit the 900 s limit (L, torch-pipeline-parallelism, Opus and Sonnet) are repeated once as jobs r1_*.
- 11:15Z correction: 99 of 100 stage-1 runs in (one Sonnet L run still going); three grading timeouts, not two (Neon L, same task, also repeated once as r1_gemini-4-neon).
- 11:19Z stage 2, 192 of 2,225 runs in. Fault in the pilot's proxy: a request that Gemini rejects with status 400 was retried
  six times with pauses (about 67 s per request), while Claude's 400 came back at once. It hits an agent that continues after its own last
  turn (so far only "evolved"; all five models reject such a request). Two runs lost about 11 of 15 minutes and timed out. The running proxy is
  not restarted, because it holds the Gemini thought signatures of open conversations. Rule, set before any stage-2 comparison: after
  stage 2 every Gemini run with at least one such retried 400 is repeated once with llm_proxy_tb_v2.py, and the repeat replaces the
  original whatever either one scored. Number of repeats is reported per agent.
- Refusals in stage 2 so far: break-filter-js-from-html, all four new models, all agents.
- 11:52Z torch-pipeline-parallelism cannot be graded on this machine as run: PyTorch starts one thread per host processor (64) inside a
  1-CPU container, and grading of a present solution, the reference solution included, runs into the 900 s limit (oracle_all, and the
  repeats r1_* for Opus and Sonnet). With OMP_NUM_THREADS=1 for the grader only, the reference solution passes in 63 s (job otp_b). It is
  the only task whose reference solution hits the grading limit (82 of 89 reference solutions pass; the other six are listed above).
  Rule: this task is repeated for EVERY agent and model, in both stages, with that setting for the grader only; the repeats replace all
  original runs of the task, whatever they scored. Effect of the fault on the trial: it could only hold back agents that leave a
  solution, so the stage-1 difference L minus seed was, if anything, too small on this task.
- Retried-400 fault: 79 rejected Gemini requests so far. Rule above unchanged.
- 14:48Z CORRECTION: qemu-startup and qemu-alpine-ssh do not fail for lack of /dev/kvm. Their Debian 11 images point at package files that the
  live servers have dropped, so both the git installation for our agents and the graders fail. No model is called. Local copies
  of the two images use the dated snapshot servers (2025-10-20) already listed, commented out, in the images' own sources.list; both
  reference solutions then pass (job oq). Rule: both tasks are repeated for EVERY agent and model with the repaired images; the
  repeats replace all originals. With this and the torch repair, 85 of 89 reference solutions pass.
- Any other stage-2 run that ends in a set-up or grading fault (not an agent time-out) is repeated once.
- 17:43Z stage 2 nearly over. Five more runs have no grade because agent and grader both ran out of time (mcmc-sampling-stan: Sonnet L, redesign, evolved, cap16k; query-optimize: Haiku seed): grading faults, repeated once under the rule above; an ungraded repeat counts as a failure.
- 21:11Z all runs and repeats done; results in RESULT_stage2.txt, final_s2.jsonl. Model spend $740.52. Repeats in stage 2: 22 evolved Gemini
  runs (retried 400; 5 turned from fail to pass), 50 QEMU, 25 torch, 5 ungraded. Without any repeat L minus seed is +17.3 [11.5, 23.1].
- Agent transcripts (chat.md) in pilot_data.tgz can contain the dead proxy tokens (v1.…; signing key deleted 2026-12-29): remove them before any publication.
- 2026-12-31 CORRECTION OF THE ANALYSIS, found by a claims check of the paper: RESULT_stage2.txt scores every run by its grade, but the protocol
  counts runs that reach the budget or the time limit, or crash, as failures. analysis/numbers_tb.py now uses the protocol's rule for the main
  score and reports the graded score next to it. L minus seed: +16.6 [11.0, 22.2] (graded +18.4). Evolved minus L: -22.9 [-28.5, -17.3]
  (graded +2.2 [-1.3, 5.8]). The rules for repeats were set while partial pass rates per agent were visible in progress reports.
