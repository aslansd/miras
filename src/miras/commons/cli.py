"""Command line for miras.commons.

    miras commons pilot                          # regimes at a glance (a minute or two)
    miras commons e1 --cores 8                   # the main experiment (E1)
    miras commons e1 --background tightness=low  # E1b: one background attribute at a time
    miras commons e1 --rho 0.7 --off power_share # E3: a knockout, severe stress only
    miras commons example > groups.json          # a scenario file to edit
    miras commons scenario groups.json           # E2: your own groups (default 2,000 steps)
    miras commons e1 --rho 0.7 --set learning.theta=2   # calibration sensitivity (0.2.2)
    miras commons e1 --rho 0.7 --on ownership_rejection # specification variant D4c (0.2.4)
    miras commons scenario groups.json --on within_group_status --target elite  # D3b (0.2.4)
    miras commons scenario groups.json --on power_imposition                    # D8 (0.2.4)
    miras commons analyze commons_output/e1_summary.csv [more summaries ...]
    miras commons identify [groups.json] --cores 8    # which field data can tell the
                                                      # mechanisms apart (0.2.3-0.2.4)

Long runs checkpoint every two minutes and on Ctrl-C; rerun the same command
to resume (identical results), or add --fresh to start over.
"""
from __future__ import annotations

import argparse
import os
import sys

import numpy as np

from . import experiments as ex


def _common(p, default_steps=500):
    p.add_argument("--reps", type=int, default=50, help="runs per cell")
    p.add_argument("--steps", type=int, default=default_steps,
                   help=f"steps per run (default: {default_steps})")
    p.add_argument("--cores", type=int, default=os.cpu_count())
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--outdir", default="commons_output")
    p.add_argument("--off", default="", help="comma-separated mechanisms to switch off (E3)")
    p.add_argument("--on", default="",
                   help="comma-separated optional variant mechanisms to switch on "
                        "(e.g. ownership_rejection, within_group_status, power_imposition)")
    p.add_argument("--target", default="random", choices=("random", "elite", "peripheral"),
                   help="who the first adopters are (D3b; default: random)")
    p.add_argument("--fresh", action="store_true", help="ignore a checkpoint and start over")
    p.add_argument("--track", action="store_true", help="record the run with daftar")
    p.add_argument("--no-support", action="store_true",
                   help="introduce without the subsidy and outside demonstrators (0.2.2)")
    p.add_argument("--set", action="append", default=[], metavar="SECTION.FIELD=VALUE",
                   help="override a model parameter, e.g. learning.theta=2 or innovation.cost=0.2 "
                        "(sections: learning, innovation, resource); repeatable")


def _csv_names(spec):
    return tuple(x.strip() for x in (spec or "").split(",") if x.strip())


def _off(args):
    return _csv_names(getattr(args, "off", ""))


def _on(args):
    return _csv_names(getattr(args, "on", ""))


def run_tag(label, off=(), sets=None, seed=1, support=True, steps=500, on=(), target="random"):
    """Output file stem: label, then -off-..., -on-..., -target-..., -nosupport,
    -set-..., -steps<n> when not 500, and -seed<k> when the seed is not 1
    (names of 0.2.1-0.2.3 runs are unchanged)."""
    tag = label + (("-off-" + "-".join(off)) if off else "")
    tag += (("-on-" + "-".join(on)) if on else "")
    tag += (f"-target-{target}" if target and target != "random" else "")
    tag += "" if support else "-nosupport"
    s = ex.sets_label(sets or {})
    tag += f"-{s}" if s else ""
    tag += f"-steps{steps}" if steps != 500 else ""
    return tag + (f"-seed{seed}" if seed != 1 else "")


def _run(cells, args, label, config=None, sets=None):
    from ..provenance import tracked
    os.makedirs(args.outdir, exist_ok=True)
    off = _off(args)
    on = _on(args)
    target = getattr(args, "target", "random")
    support = not args.no_support
    base = ex.base_settings(off, args.steps, None if config else sets, support=support,
                            on=on, target=target)
    steps = 500 if label.endswith("-quick") else args.steps
    tag = run_tag(label, off, sets, args.seed, support, steps, on=on, target=target)
    names = ex.outcome_names(config)
    ck = ex.checkpoint_for(os.path.join(args.outdir, f"{tag}_checkpoint.npz"),
                           {"label": tag, "reps": args.reps, "steps": args.steps, "seed": args.seed,
                            "n_cells": len(cells), "sets": sets or {}, "support": support,
                            "on": list(on), "target": target})
    if args.fresh:
        ck.remove()
    extras = [f"mechanisms off: {', '.join(off)}"] if off else []
    extras += [f"mechanisms on: {', '.join(on)}"] if on else []
    extras += [f"target: {target}"] if target != "random" else []
    extras += [f"set: {ex.sets_label(sets)[4:]}"] if sets else []
    extras += ["introduced without subsidy or demonstrators"] if not support else []
    print(f"{len(cells)} cells x {args.reps} runs = {len(cells) * args.reps} runs on {args.cores} cores"
          + "".join(f"; {e}" for e in extras), flush=True)
    params = {"label": tag, "reps": args.reps, "steps": args.steps, "off": ",".join(off),
              "on": ",".join(on), "target": target, "n_cells": len(cells),
              "set": ex.sets_label(sets or {}), "support": support}
    with tracked(f"commons-{tag}", params=params, seed=args.seed, enabled=args.track) as run:
        out = ex.run_cells(cells, args.reps, cores=args.cores, seed=args.seed, steps=args.steps,
                           base=base, config=config, checkpoint=ck)
        rows = ex.summarise(cells, out, names)
        runs_path = os.path.join(args.outdir, f"{tag}_runs.csv")
        sum_path = os.path.join(args.outdir, f"{tag}_summary.csv")
        ex.write_runs(runs_path, cells, out, names)
        ex.write_summary(sum_path, rows)
        report = ex.scenario_report(rows, config) if config else ex.e1_report(rows)
        rep_path = os.path.join(args.outdir, f"{tag}_report.md")
        with open(rep_path, "w") as fh:
            fh.write(report)
        for pth in (runs_path, sum_path, rep_path):
            run.add_output(pth)
    print(f"\nWritten: {runs_path}\n         {sum_path}\n         {rep_path}")
    return rows, report


def cmd_e1(argv):
    p = argparse.ArgumentParser(prog="miras commons e1", description="E1 (and E1b, E3).")
    _common(p, default_steps=500)
    p.add_argument("--background", default="mid",
                   help="background groups: low, mid or high (all five attributes), or "
                        "attribute=level[,attribute=level] for one at a time, e.g. tightness=low")
    p.add_argument("--rho", type=float, nargs="+", help="only these water-stress levels, e.g. 0.7")
    p.add_argument("--contact", type=float, nargs="+", help="only these contact levels")
    p.add_argument("--timing", nargs="+", choices=("plenty", "scarcity"), help="only these timings")
    p.add_argument("--quick", action="store_true", help="a tiny smoke test (2 reps, 100 steps)")
    args = p.parse_args(argv)
    if args.quick:
        args.reps, args.steps = 2, 100
    try:
        levels = ex.parse_background(args.background)
        cells = ex.e1_cells(background=args.background, rho=args.rho, contact=args.contact,
                            timing=args.timing)
        sets = ex.parse_sets(args.set)
        ex.base_settings(_off(args), args.steps, sets, on=_on(args), target=args.target)
    except (ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    bg = ex.background_label(levels)
    label = "e1" if bg == "mid" else f"e1b-{bg}"
    for name, vals in (("rho", args.rho), ("contact", args.contact), ("timing", args.timing)):
        if vals:
            label += f"-{name}" + "_".join(f"{v:g}" if isinstance(v, float) else v for v in vals)
    _run(cells, args, label + ("-quick" if args.quick else ""), sets=sets)
    return 0


def cmd_scenario(argv):
    p = argparse.ArgumentParser(prog="miras commons scenario",
                                description="E2: seed each of your groups in each mode "
                                            "(default 2,000 steps so runs near the threshold settle).")
    p.add_argument("config", help="JSON file with groups (and optionally resource, innovation, learning)")
    _common(p, default_steps=2000)
    args = p.parse_args(argv)
    try:
        config = ex.load_config(args.config)
        sets = ex.parse_sets(args.set)
        config = ex.check_config(ex.apply_sets(config, sets))
        ex.base_settings(_off(args), args.steps, on=_on(args), target=args.target)
    except (ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    name = os.path.splitext(os.path.basename(args.config))[0]
    _, report = _run(ex.scenario_cells(config), args, f"scenario-{name}", config=config, sets=sets)
    print("\n" + report)
    return 0


def cmd_pilot(argv):
    p = argparse.ArgumentParser(prog="miras commons pilot",
                                description="Which regimes occur: references and a mid-level seed group.")
    p.add_argument("--reps", type=int, default=10)
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--off", default="")
    p.add_argument("--on", default="")
    p.add_argument("--target", default="random", choices=("random", "elite", "peripheral"))
    args = p.parse_args(argv)
    base = ex.base_settings(_off(args), on=_on(args), target=args.target)
    mid = {f"seed_{k}": v[1] for k, v in ex.LEVELS.items()}
    print(f"{'rho':>5} {'contact':>7} {'timing':>8} {'mode':>10} | sustained  adoption  shortage  reach")
    for rho in ex.CONDITIONS["rho"]:
        for contact in ex.CONDITIONS["contact"]:
            for timing in ex.CONDITIONS["timing"]:
                for mode in ("none", "all", "originate", "introduce"):
                    cell = dict(rho=rho, contact=contact, timing=timing, background="mid",
                                n_groups=5, size=200, mode=mode, **mid)
                    model, sd = ex.build(cell, base)
                    o = [model.run(500, sd, seed=args.seed + r).outcomes() for r in range(args.reps)]
                    m = lambda k: np.mean([x[k] for x in o])
                    print(f"{rho:>5} {contact:>7} {timing:>8} {mode:>10} | {m('sustained'):>9.0%} "
                          f"{m('mean_adoption_last'):>9.3f} {m('mean_shortage_last'):>9.3f} {m('reach'):>6.1f}",
                          flush=True)
    return 0


def cmd_example(argv):
    """Print an example scenario file: miras commons example > groups.json"""
    sys.stdout.write(ex.example_scenario_json())
    return 0


def cmd_analyze(argv):
    from .analysis import analyze
    p = argparse.ArgumentParser(prog="miras commons analyze",
                                description="Tables from *_summary.csv files; several files are "
                                            "compared side by side (E1b backgrounds, E3 knockouts).")
    p.add_argument("summaries", nargs="+", help="summary CSVs; the first is analysed in detail")
    p.add_argument("--rho", type=float, nargs="+", help="only these water-stress levels")
    p.add_argument("--out", help="also write the report to this file")
    args = p.parse_args(argv)
    missing = [f for f in args.summaries if not os.path.exists(f)]
    if missing:
        print(f"error: not found: {', '.join(missing)}", file=sys.stderr)
        return 2
    report = analyze(args.summaries, rho=args.rho)
    print(report)
    if args.out:
        with open(args.out, "w") as fh:
            fh.write(report)
        print(f"Written: {args.out}")
    return 0


def cmd_identify(argv):
    from . import identify as ci
    p = argparse.ArgumentParser(
        prog="miras commons identify",
        description="Which field designs can recover the conformity exponent, the power "
                    "weighting of water shares and other parameters? One reference table "
                    "serves every design.")
    p.add_argument("config", nargs="?", help="scenario file (default: the example scenario)")
    p.add_argument("--mode", default="introduce", choices=("originate", "introduce", "all"))
    p.add_argument("--seed-group", help="name of the group the practice starts in "
                                        "(default: the first group)")
    p.add_argument("--timing", default="scarcity", choices=("plenty", "scarcity"))
    p.add_argument("--params", default=",".join(ci.DEFAULT_PARAMETERS),
                   help=f"parameters to recover, from {', '.join(ci.PARAMETERS)}")
    p.add_argument("--designs", default=",".join(ci.DESIGNS),
                   help=f"study designs to compare, from {', '.join(ci.DESIGNS)}")
    p.add_argument("--n-reference", type=int, default=12000,
                   help="simulations in the reference table (fewer than about 10,000 make the "
                        "richer designs noisy)")
    p.add_argument("--n-test", type=int, default=100, help="pseudo-observed datasets per design")
    p.add_argument("--accept", type=float, default=0.05, help="ABC acceptance fraction")
    p.add_argument("--respondents", type=int, default=100, help="people surveyed per group")
    p.add_argument("--waves", type=int, default=5, help="survey waves in a panel")
    p.add_argument("--steps", type=int, default=500)
    p.add_argument("--off", default="", help="comma-separated mechanisms to switch off")
    p.add_argument("--on", default="", help="comma-separated variant mechanisms to switch on")
    p.add_argument("--target", default="random", choices=("random", "elite", "peripheral"),
                   help="who the first adopters are (D3b; default: random)")
    p.add_argument("--set", action="append", default=[], metavar="SECTION.FIELD=VALUE",
                   help="override a model parameter that is not being recovered")
    p.add_argument("--cores", type=int, default=os.cpu_count())
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--outdir", default="commons_output")
    p.add_argument("--reuse", action="store_true",
                   help="reuse a saved reference table with the same settings")
    p.add_argument("--track", action="store_true", help="record the run with daftar")
    args = p.parse_args(argv)
    try:
        config = ex.load_config(args.config) if args.config else ci.default_config()
        names = ex.group_names(config)
        if args.seed_group and args.seed_group not in names:
            raise ValueError(f"no group '{args.seed_group}'; groups: {', '.join(names)}")
        seeding = {"mode": args.mode, "timing": args.timing,
                   "seed_index": names.index(args.seed_group) if args.seed_group else 0}
        params = [x.strip() for x in args.params.split(",") if x.strip()]
        designs = [x.strip() for x in args.designs.split(",") if x.strip()]
        bad = [d for d in designs if d not in ci.DESIGNS]
        if bad:
            raise ValueError(f"unknown design(s) {', '.join(bad)}; choose from {', '.join(ci.DESIGNS)}")
        sets = ex.parse_sets(args.set)
        clash = [k for k in sets.get("learning", {}) if k in [ci.PARAMETERS[q][0] for q in params
                                                              if q in ci.PARAMETERS]]
        if clash:
            raise ValueError(f"--set learning.{clash[0]} fixes a parameter that is being recovered")
        sim = ci.CommonsSimulator(config, seeding, params, n_steps=args.steps,
                                  n_respondents=args.respondents, waves=args.waves,
                                  off=_off(args), sets=sets, on=_on(args), target=args.target)
    except (ValueError, KeyError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    cname = os.path.splitext(os.path.basename(args.config))[0] if args.config else "example"
    start = "all" if args.mode == "all" else f"{args.mode}-{names[seeding['seed_index']]}"
    label = f"identify-{cname}-{start}-{args.timing}"
    label += f"-respondents{args.respondents}" if args.respondents != 100 else ""
    label += f"-waves{args.waves}" if args.waves != 5 else ""
    tag = run_tag(label, _off(args), sets, args.seed, steps=args.steps,
                  on=_on(args), target=args.target)
    os.makedirs(args.outdir, exist_ok=True)
    table_path = os.path.join(args.outdir, f"{tag}_table.npz")
    table = None
    if args.reuse and os.path.exists(table_path):
        from ..inference.abc import ReferenceTable
        table = ReferenceTable.load(table_path, sim.priors())
        if list(table.summary_names) != list(sim.summary_names):
            print("error: the saved table has other columns (groups, waves or version); run "
                  "without --reuse", file=sys.stderr)
            return 2
        print(f"reusing {len(table)} simulations from {table_path}")
    else:
        print(f"{args.n_reference} simulations of {len(names)} groups x {args.steps} steps on "
              f"{args.cores} cores; parameters: {', '.join(params)}", flush=True)
    reports, table = ci.identify_designs(sim, designs, n_reference=args.n_reference,
                                         n_test=args.n_test, accept=args.accept, seed=args.seed,
                                         cores=args.cores, table=table, track=args.track)
    table.save(table_path)
    text = ci.designs_report(reports, sim)
    md = os.path.join(args.outdir, f"{tag}_report.md")
    js = os.path.join(args.outdir, f"{tag}_report.json")
    with open(md, "w") as fh:
        fh.write(text)
    import json
    with open(js, "w") as fh:
        json.dump({"simulator": sim.describe(),
                   "designs": {d: r.to_dict() for d, r in reports.items()}}, fh, indent=2,
                  default=float)
    print(text)
    print(f"Written: {md}\n         {js}\n         {table_path}")
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    cmds = {"pilot": cmd_pilot, "e1": cmd_e1, "scenario": cmd_scenario,
            "analyze": cmd_analyze, "example": cmd_example, "identify": cmd_identify}
    if not argv or argv[0] not in cmds:
        print(__doc__)
        return 0 if not argv or argv[0] in ("-h", "--help") else 2
    return cmds[argv[0]](argv[1:])
