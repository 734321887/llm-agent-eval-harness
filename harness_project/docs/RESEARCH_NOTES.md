# Research Notes

## Background

This harness is built on insights from the rapid evolution of LLM evaluation methodologies (2023-2024), which shifted from **static benchmarks** to **dynamic sandboxes**.

## Key Frameworks Referenced

### 1. EleutherAI Language Model Evaluation Harness
- **Focus:** Static NLP benchmarks (MMLU, GSM8K, etc.)
- **Impact:** Powers the Hugging Face Open LLM Leaderboard
- **Relevance:** Our harness extends this concept from static Q&A to interactive agent evaluation

### 2. WebArena (CMU, 2023)
- **Focus:** Realistic web browsing environment with real websites (e-commerce, forums, CMS)
- **Impact:** Set the standard for browser-based agent evaluation
- **Relevance:** Our `MockWebEnvironment` is a simplified version of this concept. The navigate/click/validate pattern mirrors WebArena's approach.

### 3. AgentBench (Tsinghua, 2023)
- **Focus:** 8 different interactive environments (OS, database, web, etc.)
- **Impact:** Shifted evaluation from "what do you know" to "what can you do"
- **Relevance:** Our multi-environment architecture (web_env, code_env) follows AgentBench's principle of testing across diverse domains.

### 4. SWE-bench (Princeton, 2023/2024)
- **Focus:** Real GitHub issues → agents must browse codebases and write patches
- **Impact:** The primary benchmark for code agents (Devin, etc.)
- **Relevance:** Our `CodeAgent` + `CodeValidator` pattern simulates the write-and-verify cycle

## Design Decisions

### Why abstract base classes?
Allows extending the framework with new agents, environments, and validators without modifying the harness core. Follows the Open/Closed Principle.

### Why sequential multi-agent instead of concurrent?
Sequential phases (coder → reviewer) are simpler to trace and debug. The `MultiAgentEnvironment` wrapper provides per-agent action tracking for audit purposes.

### Why support legacy callable validators?
Backward compatibility with the original harness.py, which used `callable(state) -> (bool, score)`.

### Why TraceEntry and EvaluationResult dataclasses?
Structured data is easier to serialize, analyze, and compare across evaluation runs than raw dicts.

## Open Challenges (from research)

1. **Fidelity vs. Cost** — High-fidelity sandboxes (Docker, real browsers) are expensive to run
2. **LLM-as-Judge bias** — Using LLMs to score open-ended tasks introduces evaluation bias
3. **Agent safety** — Agents may take destructive actions (delete files, send emails) in real environments
4. **Reproducibility** — Non-deterministic LLM outputs make exact reproduction difficult
