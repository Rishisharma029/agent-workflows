# Brainstorming & Systematic Debugging Loops

Combine structured upfront design (**Brainstorming**) with disciplined root-cause diagnosis (**Systematic Debugging**) so implementation stays clean and regressions get solved at the seam rather than masked with workarounds.

---

## Part A: Structured Brainstorming & Decomposition (`brainstorming`)

Use before building a non-trivial feature, workflow, architecture, or skill.

### 1. Clarify & Scope
- Restate the **core objective** in one sentence.
- List hard **constraints** (platform, runtime, backwards compatibility, security, time/complexity limits).
- Define **what "done" looks like** in measurable checks.
- If a critical requirement is ambiguous and cannot be safely inferred, ask concise targeted questions before writing code.

### 2. Decompose the Problem
Break the work into small, independent units:
- **Inputs / Triggers:** What starts the workflow?
- **Core Logic / Modules:** What are the distinct responsibilities (data, state, UI, I/O)?
- **Interfaces / Contracts:** How do pieces communicate (files, APIs, CLI flags, schemas)?
- **Failure Modes:** What can fail (missing deps, permissions, invalid input, network/timeout)?

### 3. Compare Approaches
Sketch 2–3 viable options and score them on:
- Simplicity & maintainability (least moving parts that actually solve the problem)
- Reusability of existing project helpers or standard library tools
- Risk & reversibility

Pick one clear approach, turn it into an ordered checklist of small steps, and execute with verification at each boundary.

---

## Part B: Hypothesis-Driven Debugging (`systematic-debugging`)

Use whenever encountering a bug, test failure, crash, or unexpected behavior. **Never guess-and-patch.**

### Loop: Observe → Hypothesize → Test → Verify

1. **Observe & Reproduce Deterministically**
   - Capture the **exact** error message, stack trace, exit code, HTTP status, or visual symptom.
   - Read the surrounding code and recent changes directly—do not rely on assumptions.
   - Establish the smallest repeatable reproduction command or test case.

2. **Form Ranked, Falsifiable Hypotheses**
   - List 2–3 plausible root causes grounded in observed evidence.
   - Order them from highest likelihood / cheapest check to lowest.
   - For each hypothesis, define *what observation would prove or disprove it*.

3. **Test One Variable at a Time**
   - Inspect state (logs, inputs, environment, types, config) or run a targeted diagnostic check.
   - If a hypothesis is disproven, record why and move to the next one—never stack speculative edits on top of each other.

4. **Fix Root Cause & Verify End-to-End**
   - Apply the minimal fix at the true root cause (not just suppressing the symptom downstream).
   - Re-run the reproduction case plus related tests/checks to confirm the issue is resolved with zero regressions.
   - If practical, leave behind a regression test or validation check covering the failure seam.
