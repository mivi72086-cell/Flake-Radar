# 🛰️ Flake-Radar: AI-Driven Test Failure Classifier & Intelligent CI Healing Pipeline

## 🔴 The Unsolved Industry Pain Point
In enterprise software development, Continuous Integration (CI) pipelines frequently fail due to **"Flaky Tests"**—tests that fail randomly due to infrastructure hiccups, network blips, or timing issues rather than genuine code defects. 
* **The Cost:** Engineering hours are wasted manually re-running whole pipelines, slowing down deployment velocity and creating a "boy who cried wolf" syndrome where developers stop trusting test assertions.

## 🟢 The Solution: Flake-Radar
`Flake-Radar` is a modular, zero-dependency engineering tool that acts as an intelligent proxy between a test suite (PyTest) and the CI runner environment. It records the lifecycle profile of every unique test run into a central relational system to algorithmically determine if a fresh build failure is a true code bug or a historical ghost failure.

### Core Architectural Features:
1. **Machine-Readable Log Telemetry Engine:** Parses stdout and runtime diagnostics directly into a central, lightweight FastAPI tracking brain.
2. **Deterministic Historical Analytics:** Dynamically calculates failure rates across historical git commits to establish runtime stability metrics.
3. **Smart Autonomous Healing:** If a failure matches a historical "Flaky" profile, the engine intercepts the exit code, isolates the specific culprit, and executes focused retries to dynamically heal the pipeline check to green—saving human engineering triage time.

---

## 🛠️ System Architecture Diagram

```text
[ Developer Push ] ──> [ GitHub Actions Runner ]
                              │
             ┌────────────────┴────────────────┐
             ▼                                 ▼
    [ Run Test Suite ]                [ Fast API Server ]
     (pytest + plugin)                 (uvicorn backend)
             │                                 │
             ▼                                 ▼
   [ Output report.json ]             [ SQLite Database ]
             │                          (test_history.db)
             └───────> [ runner.py ] ──────────┘
                    (Intercepts failure,
                    calculates flake %,
                    triggers auto-healing)
