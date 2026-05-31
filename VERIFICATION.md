# Verification Report

## Initial Assessment

The workspace entered final verification at `secondary_claims`. That milestone is justified: the method code implements the paper's SAT symmetry unit-fixing rules on compact generated CNF families, produces reusable artifacts, and the evaluator scores those artifacts without importing `method/`. Prior CPU-container runs and local validation had already passed after structural metric aggregation was corrected.

## Issues Found

- **Minor:** `scoring/reference.json` used scaled, hardware-independent benchmark targets but did not explicitly note how those targets relate to the paper's full wall-clock result tables.
- **Minor:** Tracked generated artifacts remained under `jobs/` and `trajectory/`, even though both paths are already ignored as runtime/system output.
- **Operational caveat:** `README.md`, `manifest.json`, `protocol.md`, and `trajectory/` are externally mounted in this verification session. The mounts make `README.md` and `manifest.json` appear dirty and prevent restoring them from git locally; this is a session artifact, not a source-code dependency of the gym.

## Fixes Applied

- Added per-experiment notes in `scoring/reference.json` documenting the deliberate use of compact generated CNFs and deterministic DPLL decision counts instead of wall-clock runtime targets.
- Staged deletion of legacy tracked `jobs/` logs and `trajectory/` traces so generated artifacts do not ship as source.
- Re-ran `python validate.py --compare`; validation passed with the existing reproduced scores.

## Final Judgment

The workspace is ready to serve as a research gym. Improve-mode agents can run the reproduced method and baselines through the standard scripts, while from-scratch agents can use the method-agnostic problem definition, data, and evaluator without reading `method/`. The scoring covers both benefit metrics and structural constraints, including the unit-only requirement and non-unit clause overhead.

- Milestone: secondary_claims
- Ready for gym use: yes
- Confidence: high
- Key limitation: compact generated CNF benchmark rather than full-scale SAT Competition suites
