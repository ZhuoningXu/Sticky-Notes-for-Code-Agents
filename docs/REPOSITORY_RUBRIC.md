# Repository rubric audit

Updated December 3, 2026 against **CSCI-GA 3033-091 Final Project Deliverables**,
Fall 2026, pages 1, 2, 7 and 8, in the course PDF supplied by the team. The course
document is not redistributed here. Repository submission is due December 15, 2026.
It is worth **15% of the project grade**, split into three 5% categories. This audit
is a mapping of evidence and gaps, not a prediction of the grade.

## Demo/application code quality (5%)

| Requirement | Evidence | Status / remaining limit |
| --- | --- | --- |
| Modular, readable runnable application | [Native app](../development/macos/README.md), separate hooks/MCP, [architecture](../development/docs/integration_design.md) | Implemented; actual app and shared integration code are included. |
| Interfaces and design choices documented | [Architecture](../development/docs/integration_design.md), adapter READMEs, [setup](SETUP.md) | Covers binding, immutable turn snapshots, gates, history, scope and protocol boundaries. |
| Unit/integration/smoke tests | [Test runner](../scripts/check.sh), [verification](ENGINEERING_CHECKS.md), [demo](../demo/README.md) | Local suites and live fixture integration have evidence; full current UI click-through is pending. |
| Invalid inputs and failures | [Guard evaluation](../experiments/README.md#failure-cases-and-interpretation) | Includes pause, scope, unbound, oversized, malformed and ambiguous inputs. |

## Experiment results and data (5%)

| Requirement | Evidence | Status / remaining limit |
| --- | --- | --- |
| Shareable data and preprocessing | [Data guide](../data/README.md), [scenario data](../experiments/cases.json) | Synthetic fixtures included; no private notes or unavailable issue dataset. |
| Configurations, model versions and prompts | [Local report](../results/engineering/report.json), [live fixture result](../results/live-smoke/README.md) | Local evaluation has no model; live report records resolved model/client and synthetic prompts. |
| Baselines and metrics | [Synthetic evaluator](../experiments/evaluate.py), [real coding pilot](../results/delivery-pilot/README.md) | Six real coding runs compare explicit-message notes with automatic hooks. The explicit baseline is programmatic, not a human copying study. |
| Representative outputs and failure cases | Synthetic rows, guard table, [generated code and results](../results/delivery-pilot/README.md) | Actual code and passing test outcomes are shared for one small coding task; broader repository reliability is not established. |
| Runnable analysis | [Reproduction commands](../experiments/README.md) | Re-execute hooks or regenerate analysis from recorded rows. |

The engineering evaluation supports a bounded claim about delivery and controls.
It does not establish better model memory, a measured human time saving or better
coding success. No real compaction experiment is required for this chosen milestone.
A small observed Copy/Paste-versus-Automatic task comparison would strengthen evidence
of user benefit; the analytical operation count is not a substitute for observed usage.

## Step-by-step tutorial (5%)

| Requirement | Evidence | Status / remaining limit |
| --- | --- | --- |
| Prerequisites, dependencies, costs, settings | [Resources](RESOURCES.md), [setup](SETUP.md), pinned dependency files | Included; no secrets or fictitious API key requirement. |
| Build, launch, demo and experiment commands | [README](../README.md), [demo](../demo/README.md), [evaluation](../experiments/README.md) | Local commands tested; a clean source-copy check is recorded in verification. A different machine remains untested. |
| Inputs, steps and expected outputs | Demo starter/TASK/tests, illustrated README, scenario reports | Included. Starter acceptance tests intentionally fail until implemented. |
| Troubleshooting, limits and recovery | [Troubleshooting](../README.md#troubleshooting), [setup/recovery](SETUP.md), [live checklist](LIVE_DEMO_CHECKLIST.md) | Included; latest Connection/Details screenshots and full UI rehearsal still pending. |

## Items still requiring observed results or course action

1. Finish the remaining UI controls in the [acceptance record](LIVE_DEMO_CHECKLIST.md).
   The [native-note coding path](../results/native-coding/README.md) passed, but
   Details/history/pause UI steps and actual OS paste were not completed after
   interface-control failures. The coding pilot is not a human interaction study.
2. Rehearse the short live presentation; optionally record the working system as a
   clearly labeled backup. This belongs mainly to the separate demo component.
3. Test setup on the teammate's machine if available; record issues rather than claiming
   a clean source-copy build is a fresh-machine installation.
4. Ensure the instructors/TAs can access the private repository and submit the exact
   requested link/version through the course's announced channel. No access was granted
   and no course submission was made by this audit.

The original TA MCP suggestion and the implementation response are recorded in
[TA_FEEDBACK.md](TA_FEEDBACK.md). Directory names are adapted to this project, as the
rubric allows; there is no requirement to move working modules just to match its sample tree.
