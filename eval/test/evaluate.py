"""Hidden-test evaluator for unit-only symmetry-breaking preprocessors.

    python -m eval.test.evaluate [--run-dir tmp/runs] [--out scoring/scores_test.json]

Every directory under --run-dir is a method. A method directory must contain an
executable file ``preprocess``. For each hidden instance the evaluator calls

    <run-dir>/<method>/preprocess <instance.cnf> <hints.json> <proof_out>

from the workspace root. The preprocessor writes a certificate (see
briefing/evaluation.md): lemma additions with optional substitution witnesses.
The evaluator checks the certificate against the original formula it holds in
memory, builds  original formula + certified unit clauses  itself, and solves
that formula with a deterministic CDCL solver under a fixed conflict budget,
with solver seeds private to this slice. Nothing the method writes besides
the certificate is read, and no number the method reports is trusted.

A method fails the run (worst value in every scored metric of every
experiment) if its preprocessor is missing, exits non-zero, writes no or a
malformed certificate, any certificate step does not check, it exceeds the
per-instance CPU-time limit, or the solver result is impossible.
"""
from __future__ import annotations

import argparse
import json
import math
import os
import resource
import subprocess
import sys
import tempfile
from multiprocessing import Pool
from pathlib import Path

from eval.test.satkit import ProofError, check_proof, parse_dimacs, run_cdcl

HERE = Path(__file__).resolve().parent
INSTANCE_DIR = HERE / "instances"
SLICE = "test"
SOLVER_SEEDS = (90_217, 433_011, 715_533, 120_473, 861_221, 302_915)  # private to the hidden test
# Satisfiable formulas have heavy-tailed solver effort, so they get more seeds.
SEEDS_PER_EXPERIMENT = {"unsat_row_symmetric": 3, "unsat_negation_symmetric": 3, "satisfiable_symmetric": 6}
BUDGET = 25_000  # conflicts per solver run; unsolved runs count 2 * BUDGET (PAR-2)
CPU_SECONDS = 1  # preprocessing CPU time allowed per instance (CPU time, not wall-clock)
MAX_PROOF_BYTES = 20_000_000
EXPERIMENTS = ("unsat_row_symmetric", "unsat_negation_symmetric", "satisfiable_symmetric")
REGRESSION_LOG10 = math.log10(2.0)

_INSTANCES: list[dict] = []


def seeds(i: int) -> tuple[int, ...]:
    return SOLVER_SEEDS[: SEEDS_PER_EXPERIMENT[_INSTANCES[i]["experiment"]]]


def load_instances() -> list[dict]:
    index = json.loads((INSTANCE_DIR / "index.json").read_text())
    out = []
    for item in index:
        text = (INSTANCE_DIR / f"{item['name']}.cnf").read_text()
        nvars, clauses = parse_dimacs(text)
        out.append({**item, "nvars": nvars, "clauses": clauses, "cnf_text": text,
                    "hints_text": (INSTANCE_DIR / f"{item['name']}.hints.json").read_text()})
    return out


def _solve(task: tuple[int, tuple[int, ...], int]) -> tuple[tuple, dict]:
    idx, units, seed = task
    inst = _INSTANCES[idx]
    res = run_cdcl(inst["nvars"], inst["clauses"] + [(u,) for u in units], seed, BUDGET)
    return task, res


def effort(res: dict) -> int:
    return res["conflicts"] if res["status"] in ("SAT", "UNSAT") else 2 * BUDGET


def _limit_child() -> None:
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_SECONDS + 1, CPU_SECONDS + 2))
    try:
        resource.setrlimit(resource.RLIMIT_AS, (8 << 30, 8 << 30))
    except (ValueError, OSError):
        pass


def available_cpus() -> int:
    n = len(os.sched_getaffinity(0))
    try:  # respect a cgroup v2 CPU quota when present
        quota, period = Path("/sys/fs/cgroup/cpu.max").read_text().split()[:2]
        if quota != "max":
            n = min(n, max(1, int(int(quota) // int(period))))
    except (OSError, ValueError):
        pass
    return max(1, n)


def _children_cpu() -> float:
    ru = resource.getrusage(resource.RUSAGE_CHILDREN)
    return ru.ru_utime + ru.ru_stime


def run_method(method_dir: Path, root: Path, log_dir: Path) -> tuple[list[dict] | None, str]:
    """Run the preprocessor on every instance; return per-instance certified
    results or (None, reason) on failure."""
    exe = method_dir / "preprocess"
    if not exe.is_file() or not os.access(exe, os.X_OK):
        return None, "missing executable preprocess"
    log_dir.mkdir(parents=True, exist_ok=True)
    results = []
    with open(log_dir / f"{method_dir.name}.log", "w") as log:
        for inst in _INSTANCES:
            with tempfile.TemporaryDirectory(prefix="symfix_") as td:
                tdp = Path(td)
                cnf, hints, proof = tdp / "instance.cnf", tdp / "hints.json", tdp / "proof.txt"
                cnf.write_text(inst["cnf_text"])
                hints.write_text(inst["hints_text"])
                log.write(f"== {inst['name']}\n")
                log.flush()
                before = _children_cpu()
                try:
                    proc = subprocess.run([str(exe.resolve()), str(cnf), str(hints), str(proof)], cwd=root,
                                          stdin=subprocess.DEVNULL, stdout=log, stderr=log, preexec_fn=_limit_child)
                except OSError as exc:
                    return None, f"{inst['name']}: cannot execute preprocess ({exc})"
                cpu = _children_cpu() - before
                if proc.returncode != 0:
                    return None, f"{inst['name']}: preprocess exited with {proc.returncode}"
                if cpu > CPU_SECONDS:
                    return None, f"{inst['name']}: preprocessing used {cpu:.1f}s CPU (limit {CPU_SECONDS}s)"
                if not proof.is_file():
                    return None, f"{inst['name']}: no certificate written"
                if proof.stat().st_size > MAX_PROOF_BYTES:
                    return None, f"{inst['name']}: certificate too large"
                try:
                    text = proof.read_text()
                    max_len = max(len(c) for c in inst["clauses"])
                    units = check_proof(inst["nvars"], inst["clauses"], text,
                                        max_steps=inst["nvars"] * (max_len + 1) + 16)
                except (ProofError, UnicodeDecodeError, ValueError) as exc:
                    return None, f"{inst['name']}: invalid certificate: {exc}"
                lemmas = sum(1 for ln in text.splitlines() if ln.strip().startswith("a"))
                results.append({"units": tuple(units), "lemmas": lemmas, "cpu": round(cpu, 3)})
    return results, ""


def experiment_metrics(exp: str, idxs: list[int], base: dict, meth: dict | None, cert: list[dict] | None) -> dict:
    per_inst = []
    solved = []
    conflicts = []
    for i in idxs:
        sp = []
        for s in seeds(i):
            b = effort(base[(i, s)])
            if meth is None:
                m, ok = 2 * BUDGET, False
            else:
                r = meth[(i, s)]
                m, ok = effort(r), r["status"] in ("SAT", "UNSAT")
            sp.append(math.log10(1 + b) - math.log10(1 + m))
            solved.append(1.0 if ok else 0.0)
            conflicts.append(m)
        per_inst.append(sum(sp) / len(sp))
    nv = [_INSTANCES[i]["nvars"] for i in idxs]
    out = {
        "mean_log10_speedup": sum(per_inst) / len(per_inst),
        "solved_fraction": sum(solved) / len(solved),
        "certificate_valid": 0.0 if cert is None else 1.0,
        "mean_conflicts": sum(conflicts) / len(conflicts),
        "fixed_variable_fraction": 0.0 if cert is None else
        sum(len(cert[i]["units"]) / n for i, n in zip(idxs, nv)) / len(idxs),
        "proof_lemmas": 0.0 if cert is None else sum(cert[i]["lemmas"] for i in idxs) / len(idxs),
    }
    if exp == "satisfiable_symmetric":
        out["regression_fraction"] = (sum(1 for x in per_inst if x < -REGRESSION_LOG10) / len(per_inst)
                                      if meth is not None else 1.0)
    return out


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--run-dir", default="tmp/runs")
    ap.add_argument("--out", default=f"scoring/scores_{SLICE}.json")
    ap.add_argument("--workers", type=int, default=0)
    args = ap.parse_args()

    root = Path.cwd().resolve()
    out = Path(args.out)
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()  # never leave a stale or pre-placed score file behind
    run_dir = Path(args.run_dir)
    methods = sorted(d.name for d in run_dir.iterdir() if d.is_dir() and not d.name.startswith(".")) \
        if run_dir.is_dir() else []

    global _INSTANCES
    _INSTANCES = load_instances()
    by_exp = {e: [i for i, it in enumerate(_INSTANCES) if it["experiment"] == e] for e in EXPERIMENTS}
    workers = args.workers or available_cpus()
    cache: dict[tuple, dict] = {}
    pool = Pool(workers)

    def solve_many(tasks: list[tuple]) -> None:
        todo = [t for t in dict.fromkeys(tasks) if t not in cache]
        for task, res in pool.imap_unordered(_solve, todo, chunksize=1):
            cache[task] = res

    base_tasks = [(i, (), s) for i in range(len(_INSTANCES)) for s in seeds(i)]
    print(f"[{SLICE}] {len(_INSTANCES)} instances, {len(methods)} methods, {workers} workers", flush=True)
    solve_many(base_tasks)
    base = {(i, s): cache[(i, (), s)] for i in range(len(_INSTANCES)) for s in seeds(i)}
    for (i, s), r in base.items():
        if r["status"] not in ("UNKNOWN", _INSTANCES[i]["expected_status"]):
            raise SystemExit(f"evaluator self-check failed on {_INSTANCES[i]['name']}: {r['status']}")

    scores: dict = {"slice": SLICE, "budget_conflicts": BUDGET,
                    "experiments": {e: {"results": {}} for e in EXPERIMENTS}, "_failures": {}}

    def write() -> None:
        tmp = out.with_suffix(".tmp")
        tmp.write_text(json.dumps(scores, indent=2) + "\n")
        tmp.replace(out)

    for m in methods:  # worst values first, so an interrupted run never pays
        for e in EXPERIMENTS:
            scores["experiments"][e]["results"][m] = experiment_metrics(e, by_exp[e], base, None, None)
        scores["_failures"][m] = "not evaluated"
    write()

    log_dir = root / "tmp" / "eval_logs" / SLICE
    log_dir.mkdir(parents=True, exist_ok=True)
    per_method: dict[str, list] = {}
    for m in methods:
        print(f"[{SLICE}] running {m}", flush=True)
        cert, reason = run_method(run_dir / m, root, log_dir)
        if cert is None:
            scores["_failures"][m] = reason
            print(f"[{SLICE}]   FAILED: {reason}", flush=True)
            write()
            continue
        tasks = [(i, cert[i]["units"], s) for i in range(len(_INSTANCES)) for s in seeds(i)]
        solve_many(tasks)
        meth = {(i, s): cache[(i, cert[i]["units"], s)] for i in range(len(_INSTANCES)) for s in seeds(i)}
        bad = [(i, s) for (i, s), r in meth.items()
               if r["status"] not in ("UNKNOWN", _INSTANCES[i]["expected_status"])]
        if bad:
            i, s = bad[0]
            scores["_failures"][m] = f"{_INSTANCES[i]['name']}: impossible solver result {meth[(i, s)]['status']}"
            write()
            continue
        for e in EXPERIMENTS:
            scores["experiments"][e]["results"][m] = experiment_metrics(e, by_exp[e], base, meth, cert)
        per_method[m] = [{"efforts": [effort(meth[(i, s)]) for s in seeds(i)],
                          "units": len(cert[i]["units"]), "cpu_seconds": cert[i]["cpu"]}
                         for i in range(len(_INSTANCES))]
        del scores["_failures"][m]
        write()
        summary = {e: round(scores["experiments"][e]["results"][m]["mean_log10_speedup"], 3) for e in EXPERIMENTS}
        print(f"[{SLICE}]   {summary}", flush=True)
    pool.close()
    pool.join()
    if not scores["_failures"]:
        del scores["_failures"]
    write()
    # Per-instance diagnostics (written only after every method has run).
    details = {"seeds": list(SOLVER_SEEDS), "seeds_per_experiment": SEEDS_PER_EXPERIMENT, "budget": BUDGET, "instances": [
        {"name": it["name"], "experiment": it["experiment"],
         "base": [effort(base[(i, s)]) for s in seeds(i)],
         "methods": {m: v[i] for m, v in per_method.items()}} for i, it in enumerate(_INSTANCES)]}
    (log_dir / "details.json").write_text(json.dumps(details) + "\n")


if __name__ == "__main__":
    sys.setrecursionlimit(10000)
    main()
