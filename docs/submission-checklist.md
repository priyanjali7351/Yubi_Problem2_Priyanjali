# Submission checklist

Source: provided VIT X Yubi assignment, rendered pages in tmp/pdfs/assignment-1.png
through assignment-4.png. This checklist paraphrases the submission requirements.

## Required repository format

- [x] README.md with structure, current execution flow, and run commands.
- [x] SUBMISSION.md with required metadata and all eight headings.
- [x] Dockerfile and pyproject.toml present.
- [x] src/ and tests/ present.
- [ ] Finish technical implementation and replace all report placeholders.

## Required technical evidence

- [ ] One documented command runs the complete solution on sample evaluation data in under three minutes.
- [ ] Strictly pin all added dependencies and lock their resolved versions.
- [ ] Pin a verified container digest and validate a clean container build/run.
- [ ] Demonstrate core financial and uncertainty invariants with automated tests.
- [ ] Cover edge cases, unseen inputs, stress, and out-of-sample generalization.
- [ ] Record reproducible quantitative metrics, baselines, and environment parameters.
- [ ] Describe architecture trade-offs and bottlenecks/remediation at 10x scale.
- [ ] Keep SUBMISSION.md within 800 words.
- [ ] Audit every AI engine/tool used and document an actual AI error and correction.
- [ ] Prepare to explain and adapt the implementation during the technical defense.

## Submission handoff

- [ ] Fill candidate name, college, and roll number.
- [ ] Provide Problem 2 identifier and exact title.
- [ ] Publish a public or reviewer-accessible GitHub repository.
- [ ] Freeze the exact submitted commit and record its SHA (write-up requests 7–40 characters).
- [ ] Send repository URL and metadata to the assigned campus coordinator by the cutoff.
- [ ] Do not push post-deadline commits to the submitted branch.

The provided document states Sunday, 5:00 PM IST without a calendar date.
Confirm the calendar date with the coordinator; do not infer it from this scaffold.
Put the final full SHA in the handoff message after committing. A commit cannot
contain its own resulting SHA; clarify any in-file target convention before finalization.

## Evaluation weights

| Pillar | Weight |
| --- | ---: |
| Correctness and system invariants | 35% |
| Software engineering rigor and maintainability | 25% |
| Performance optimization and quantitative depth | 20% |
| Technical defense and architectural mastery | 20% |
