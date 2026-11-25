"""Write scoring/reference.json; fill results from a scores_test.json if given."""
import json, sys
from pathlib import Path

EXPS = {
 "unsat_row_symmetric": dict(
   weight=0.50,
   description=("Unsatisfiable formulas with row symmetry (pigeonhole formulas beyond the reach of the unprocessed solver, "
                "and random 4/5-colouring formulas near the colourability threshold). Measures how much certified "
                "unit-only preprocessing reduces CDCL search; the paper's main synthetic-suite claim (Table 1, Fig. 4/6)."),
   notes=("Scaled: generated instances (18 per slice) and conflicts of a deterministic pure-Python CDCL "
          "solver under a 25k-conflict budget (PAR-2) instead of CaDiCaL wall-clock on the 137-formula synthetic suite.")),
 "unsat_negation_symmetric": dict(
   weight=0.20,
   description=("Unsatisfiable Tseitin parity formulas on random 4-regular graphs. Measures search reduction from "
                "negation symmetry; the paper reports that negation fixing solves all Tseitin formulas of its synthetic suite."),
   notes="Scaled: 8 generated Tseitin formulas per slice (24-38 vertices); unprocessed CDCL mostly exhausts the budget."),
 "satisfiable_symmetric": dict(
   weight=0.30,
   description=("Satisfiable colouring formulas with a planted colouring near the threshold. Constraint side of the paper's "
                "claim: unit-only fixing should not slow solving of satisfiable formulas (Fig. 5 left: smaller regressions "
                "than lex-leader). Speedups can be negative here; only the symmetric speedup is ranked because "
                "satisfiable-instance effort is heavy-tailed."),
   notes=("Scaled: 24 planted 4/5-colouring formulas per slice, 6 solver seeds each; the paper measures regressions on "
          "the anniversary-track satisfiable formulas.")),
}
METRICS = {
 "mean_log10_speedup": (True, 1.0, "Mean over instances of the seed-averaged log10((1+E_base)/(1+E_method)), E = CDCL conflicts on the original formula plus the certified units (PAR-2 when unsolved within the budget). Primary benefit metric; negative means slower than no preprocessing."),
 "solved_fraction": (True, 0.5, "Fraction of (instance, solver seed) runs solved within the conflict budget."),
 "certificate_valid": (True, 1.0, "1 if every certificate step checked against the original formula on every instance and all interface/CPU constraints held, else 0 (the run then gets worst values everywhere)."),
 "mean_conflicts": (False, 0.0, "Mean CDCL conflicts per run with PAR-2 for unsolved runs (diagnostic)."),
 "fixed_variable_fraction": (True, 0.0, "Mean fraction of variables fixed by certified unit clauses (diagnostic; the paper's #U column)."),
 "proof_lemmas": (False, 0.0, "Mean number of certificate lemma additions per instance (diagnostic; proof succinctness)."),
}
REGRESSION = (False, 0.0, "Fraction of satisfiable instances whose seed-averaged effort is more than 2x the unprocessed effort (diagnostic: thresholding only slowdowns turns solver-luck noise into a penalty for any change, so it is not ranked).")

ref = {"experiments": {}}
for e, spec in EXPS.items():
    metrics = {m: {"higher_is_better": h, "coefficient": c, "description": d} for m, (h, c, d) in METRICS.items()}
    if e == "satisfiable_symmetric":
        metrics["solved_fraction"]["coefficient"] = 0.0  # diagnostic here: budget hits on satisfiable formulas are luck
        h, c, d = REGRESSION
        metrics["regression_fraction"] = {"higher_is_better": h, "coefficient": c, "description": d}
    ref["experiments"][e] = {"description": spec["description"], "weight": spec["weight"],
                             "primary_metric": "mean_log10_speedup", "metrics": metrics, "results": {},
                             "notes": spec["notes"]}
types = {"all_units": "proposed", "orbitopal_only": "proposed", "clausal_only": "proposed",
         "negation_only": "proposed", "no_preprocessing": "baseline"}
if len(sys.argv) > 1:
    sc = json.loads(Path(sys.argv[1]).read_text())["experiments"]
    for e in ref["experiments"]:
        for m, vals in sc[e]["results"].items():
            if m == "all_units":  # the reference every attempt is ranked against
                ref["experiments"][e]["results"][m] = {"type": "proposed", **{k: round(v, 6) for k, v in vals.items()}}
            else:  # comparison methods: registered here, values live in scoring/scores_*.json
                ref["experiments"][e]["results"][m] = {"type": "baseline"}
else:
    for e in ref["experiments"]:
        ref["experiments"][e]["results"]["all_units"] = {"type": "proposed", "mean_log10_speedup": 0.0}
ref["_results_note"] = ("experiments.*.results hold this gym's reference method (all_units) on the hidden test slice "
                        "(scripts/reproduce.sh), not paper numbers: the paper reports CaDiCaL wall-clock seconds on full "
                        "benchmark suites, which are not on this gym's scale; they are kept unchanged under _paper_reported. "
                        "The comparison methods (single-rule ablations orbitopal_only / clausal_only / negation_only and the "
                        "no_preprocessing baseline) are registered by name only; their measured values are in "
                        "scoring/scores_test.json and scoring/scores_train.json.")
ref["_paper_reported"] = {
 "source": "Anders, Codel, Heule. Orbitopal Fixing in SAT (arXiv 2601.16855), Tables 1 and 2",
 "table1_avg_preprocessing_time_s_PPT": {
   "Anni22": {"orbitopal": 2.51, "negation": 1.93, "clausal": 1.83, "all_units": 1.81, "lex_leader": 1.73},
   "Satcomp25": {"orbitopal": 8.06, "negation": 5.77, "clausal": 5.45, "all_units": 5.27, "lex_leader": 4.85},
   "Synth": {"orbitopal": 0.44, "negation": 0.32, "clausal": 0.73, "all_units": 0.76, "lex_leader": 0.32}},
 "table1_avg_cadical_runtime_with_preprocessing_s_CRT": {
   "Anni22": {"orbitopal": 1555.5, "negation": 1572.0, "clausal": 1605.7, "all_units": 1504.5, "lex_leader": 1472.4, "cadical": 1607.8},
   "Satcomp25": {"orbitopal": 1746.7, "negation": 1870.6, "clausal": 1845.3, "all_units": 1694.3, "lex_leader": 1593.7, "cadical": 1882.9},
   "Synth": {"orbitopal": 1919.2, "negation": 2469.4, "clausal": 3041.0, "all_units": 1250.0, "lex_leader": 1486.6, "cadical": 3138.6}},
 "table1_avg_units_added_U": {
   "Anni22": {"orbitopal": 11.23, "negation": 32.59, "clausal": 23.64, "all_units": 67.30},
   "Satcomp25": {"orbitopal": 8.37, "negation": 52.15, "clausal": 14.33, "all_units": 71.48},
   "Synth": {"orbitopal": 743.0, "negation": 16.5, "clausal": 15.2, "all_units": 768.6}},
 "table2_sr_proof_check_time_s": {
   "dsr_trim_DCT": {"Anni22": {"orbitopal": 5.35, "negation": 5.76, "clausal": 6.76, "all_units": 7.48},
                    "Satcomp25": {"orbitopal": 15.15, "negation": 16.80, "clausal": 16.13, "all_units": 15.91},
                    "Synth": {"orbitopal": 8.42, "negation": 0.04, "clausal": 5.29, "all_units": 8.67}},
   "lsr_check_LCT": {"Anni22": {"orbitopal": 0.76, "negation": 1.43, "clausal": 0.86, "all_units": 1.41},
                     "Satcomp25": {"orbitopal": 1.36, "negation": 1.64, "clausal": 1.29, "all_units": 1.48},
                     "Synth": {"orbitopal": 4.19, "negation": 0.01, "clausal": 0.16, "all_units": 3.18}}},
}
Path("scoring/reference.json").write_text(json.dumps(ref, indent=2) + "\n")
print("ok")
