"""
Deffner, D., Fedorova, N., Andrews, J. & McElreath, R.
Bridging theory and data: A computational workflow for cultural evolution
Longitudinal transmission analysis
(R original by D. Deffner, ConDiv_LongitudinalTransmission.R; ported to miras)

1) Simulates longitudinal data on cultural traits and social networks for
   hypothetical participants, using real age-specific migration rates from the
   Netherlands (beta_df.csv).
2) Fits the multilevel time-series transmission model Longitudinal_Conf.stan
   (shipped with miras) with CmdStan via cmdstanpy.
3) Pushes posterior draws back through the ABM to compute the causal effect of
   +/-5% migration on cultural Fst.
4) Plots Fig. 4.

Each stage caches its output in --outdir; use --reuse to skip stages whose
output already exists (e.g. to re-plot without refitting).

Usage:
    miras paper longitudinal --cores 8
    miras paper longitudinal --reuse                  # re-plot from cache
    miras paper longitudinal --identify 6 --cores 8   # resumable + parallel Stan identifiability
    miras paper longitudinal --init-study 10          # evidence on stuck chains (default vs 0.5)

--identify N simulates N datasets at known (mu, theta), fits the Stan model to
each (skipping already-completed fits on resume and running fits in parallel
when cores >= 2 * chains) and reports with miras.analyze whether the design
recovers them.
"""
import argparse
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
import json
import os
import pickle

import numpy as np

from ._data import age_migration_nl as load_age_migration
from ._model import paper_model
from ._plot import (SET1, alpha, color_ramp, hpdi, inv_logit, shade_density,
                    clean_density_axis, spawn_seeds)
from ._runner import Checkpoint, Progress, interrupted_message, make_pool
from ..engine import migration_vector
from ..provenance import tracked
from ..stats import cultural_fst

DATA_PARAMS = dict(
    N=3000,
    n_groups=30,
    n_steps=30,
    n_burn_in=1000,
    n_skip=100,
    n_mod=30,
    m_NL=True,
    m_const=0.01,
    mu=0.1,
    f=3.0,
    size_grid=50,
    r_dist=0.0,
    r_learn=0.0,
    r_mort=0.001,
    n_record=500,
)

SIM_PARAMS = dict(
    N=3000, n_groups=30, n_burn_in=1000, max_age=90, n_mod=30,
    size_grid=50, r_dist=0.0, r_learn=0.03, r_mort=0.001,
)


def simulate_data(rng, age_mig_NL, P, legacy_aging=False):
    N, n_mod, n_rec, n_steps = P["N"], P["n_mod"], P["n_record"], P["n_steps"]
    max_age = len(age_mig_NL)
    model = paper_model(theta=P["f"], mu=P["mu"], r_learn=P["r_learn"], r_mort=P["r_mort"],
                        max_age=max_age, n_groups=P["n_groups"], group_size=N // P["n_groups"],
                        n_models=n_mod, size_grid=P["size_grid"], r_dist=P["r_dist"],
                        include_self=True, legacy_aging=legacy_aging)
    pop = model.new_population(rng)
    demography, rule = model.demography, model.learning
    m_vec = migration_vector(age_mig_NL if P["m_NL"] else P["m_const"], max_age)

    ids = rng.permutation(N)
    next_id = N
    start = P["n_burn_in"] + P["n_skip"]

    dat_trait = np.full((n_rec, n_steps), np.nan)
    dat_models = np.full((n_rec, n_steps, n_mod), np.nan)
    dat_age = np.full((n_rec, n_steps), np.nan)
    dat_group = np.full((n_rec, n_steps), np.nan)
    diversity = np.zeros(n_steps)
    everyone = np.arange(N)

    for t in range(start + n_steps):
        if t % 100 == 0:
            print(f"  year {t}/{start + n_steps}", flush=True)
        babies = demography.step(pop)
        if t >= start and babies.size:
            ids[babies] = next_id + np.arange(babies.size)
            next_id += babies.size

        if t < P["n_burn_in"]:
            continue
        pop.migrate(m_vec)
        learners = demography.learners(pop)
        models = pop.sample_models(everyone, n_mod)
        if t >= start:
            s = t - start
            tr = np.flatnonzero(ids < n_rec)
            dat_models[ids[tr], s, :] = pop.traits[models[tr]]
        pop.update(learners, rule.choose(pop, learners, models[learners]), P["mu"])

        if t >= start:
            diversity[s] = cultural_fst(pop.traits, pop.group)[0]
            tr = np.flatnonzero(ids < n_rec)
            dat_trait[ids[tr], s] = pop.traits[tr]
            dat_age[ids[tr], s] = pop.age[tr]
            dat_group[ids[tr], s] = pop.group[tr]

    return dict(trait=dat_trait, models=dat_models, age=dat_age, group=dat_group,
                diversity=diversity)


def build_stan_data(d, n_mod):
    n_rec, n_steps = d["trait"].shape
    rows = dict(choices=[], innovate=[], migrate=[], id=[], age=[], group=[],
                frequencies=[], N_alt=[])
    for i in range(n_rec):
        for t in range(1, n_steps):
            if np.isnan(d["trait"][i, t]):
                continue
            choice = int(d["trait"][i, t])
            all_traits = [int(x) for x in d["models"][i, t]] + [int(d["trait"][i, t - 1])]
            available = list(dict.fromkeys(all_traits))
            n = [all_traits.count(a) for a in available]
            freq = np.full(n_mod + 1, -10.0)
            freq[: len(n)] = n
            if choice in available:
                innov, ch = 0, available.index(choice) + 1
            else:
                innov, ch = 1, -10
            rows["choices"].append(ch)
            rows["innovate"].append(innov)
            rows["migrate"].append(int(d["group"][i, t - 1] != d["group"][i, t]))
            rows["id"].append(i)
            rows["age"].append(int(d["age"][i, t]))
            rows["group"].append(int(d["group"][i, t]))
            rows["frequencies"].append(freq)
            rows["N_alt"].append(len(n))

    def reindex(x):
        uniq = list(dict.fromkeys(x))
        lookup = {u: k + 1 for k, u in enumerate(uniq)}
        return [lookup[v] for v in x], len(uniq)

    sd = {k: rows[k] for k in ("choices", "innovate", "migrate", "age", "N_alt")}
    sd["id"], sd["N_id"] = reindex(rows["id"])
    sd["group"], sd["N_groups"] = reindex(rows["group"])
    sd["frequencies"] = np.array(rows["frequencies"]).tolist()
    sd["N"] = len(sd["choices"])
    sd["N_partners"] = n_mod
    sd["Max_age"] = int(max(sd["age"]))
    return sd


# Identified parameters actually used for inference, Fig. 4 and posterior
# simulations. In Longitudinal_Conf.stan, `age_effects = logit_m + age_offsets`
# with a high-correlation GP (rho ~ beta(30, 1)) creates an additive offset
# ridge between `logit_m` and `age_offsets`, while `age_effects`, `logit_mu`
# and `log_theta` mix cleanly.
KEY_PARAMS = ("logit_mu", "log_theta")
CONVERGENCE_PARAMS = ("logit_mu", "log_theta", "age_effects")
DEFAULT_INIT_RADIUS = 0.5


def fit_model(stan_data, seed, cores, outdir, iter_warmup=1500, iter_sampling=1500, chains=4,
              show_progress=True, init_radius=DEFAULT_INIT_RADIUS):
    import shutil
    from ..inference import stan
    os.makedirs(outdir, exist_ok=True)
    data_file = os.path.join(outdir, "longitudinal_stan_data.json")
    with open(data_file, "w") as fh:
        json.dump(stan_data, fh)
    fit_dir = os.path.join(outdir, "stan_output", f"seed-{seed}")
    if os.path.isdir(fit_dir):
        shutil.rmtree(fit_dir)
    fit = stan.sample("Longitudinal_Conf", data_file, seed=seed, chains=chains,
                      iter_warmup=iter_warmup, iter_sampling=iter_sampling,
                      adapt_delta=0.8, max_treedepth=13, show_progress=show_progress,
                      output_dir=fit_dir, init_radius=init_radius)
    diag = stan.convergence(fit, KEY_PARAMS, rhat_params=CONVERGENCE_PARAMS)
    print(f"  {diag.line()}{'' if diag.converged else '  -> NOT CONVERGED'}", flush=True)
    stan.warn_if_unconverged(diag)
    with open(os.path.join(outdir, f"convergence-seed-{seed}.json"), "w") as fh:
        json.dump(dict(diag.as_dict(), stan_output=fit_dir, init_radius=init_radius), fh, indent=2)
    draws = {k: fit.stan_variable(k) for k in ("logit_mu", "log_theta", "age_effects")}
    draws["_diagnostics"] = np.array([diag.max_rhat, diag.divergences, float(diag.converged)])
    draws["_convergence"] = diag
    return draws


def draws_converged(draws) -> bool:
    diag = np.asarray(draws.get("_diagnostics", [np.nan, np.nan]), float)
    return bool(diag[0] <= 1.01 and diag[1] == 0)


def parse_init_radii(spec: str):
    """'default,0.5' -> [None, 0.5]."""
    out = []
    for part in (spec or "default,0.5").split(","):
        s = part.strip().lower()
        if not s:
            continue
        out.append(None if s in ("default", "none") else float(s))
    if not out:
        raise ValueError("need at least one init radius (e.g. 'default,0.5')")
    return out


def init_radius_study(stan_data, seeds, radii=(None, 0.5), *, cores=4, outdir="output",
                      iter_total=3000, chains=4, fresh=False):
    """Refit the same longitudinal Stan dataset across `seeds` and `radii`,
    recording how often chains get stuck. Completed (radius, seed) pairs are
    loaded from disk unless `fresh=True`. Returns (rows, markdown_report)."""
    study_dir = os.path.join(outdir, "init_study")
    os.makedirs(study_dir, exist_ok=True)
    rows = []
    for r in radii:
        r_tag = "default" if r is None else f"r{r:g}"
        for s in seeds:
            run_dir = os.path.join(study_dir, f"{r_tag}-seed-{s}")
            diag_file = os.path.join(run_dir, f"convergence-seed-{s}.json")
            if not fresh and os.path.exists(diag_file):
                with open(diag_file) as fh:
                    d = json.load(fh)
                print(f"  [{r_tag} seed={s}] cached: converged={d['converged']}, "
                      f"max_rhat={d['max_rhat']:.3f}, divs={d['divergences']}", flush=True)
            else:
                print(f"  [{r_tag} seed={s}] fitting ...", flush=True)
                draws = fit_model(stan_data, s, cores, run_dir,
                                  iter_warmup=iter_total // 2, iter_sampling=iter_total // 2,
                                  chains=chains, show_progress=False, init_radius=r)
                d = dict(draws["_convergence"].as_dict(), init_radius=r)
            rows.append({
                "init_radius": r_tag,
                "seed": int(s),
                "converged": bool(d["converged"]),
                "max_rhat": float(d["max_rhat"]),
                "divergences": int(d["divergences"]),
                "n_suspect": len(d.get("suspect_chains", [])),
                "suspect_chains": list(d.get("suspect_chains", [])),
            })

    lines = ["# Longitudinal Stan initialisation study", "",
             f"Seeds: {', '.join(map(str, seeds))}; {chains} chains, {iter_total} iterations each.",
             "",
             "| init_radius | fits | converged | fits with stuck chain | total stuck chains | max R-hat (median) |",
             "| --- | --- | --- | --- | --- | --- |"]
    for r in radii:
        r_tag = "default" if r is None else f"r{r:g}"
        sub = [x for x in rows if x["init_radius"] == r_tag]
        n = len(sub)
        n_conv = sum(x["converged"] for x in sub)
        n_stuck_fits = sum(x["n_suspect"] > 0 for x in sub)
        n_stuck_chains = sum(x["n_suspect"] for x in sub)
        med_rhat = float(np.median([x["max_rhat"] for x in sub])) if sub else float("nan")
        lines.append(f"| {r_tag} | {n} | {n_conv}/{n} ({n_conv / n:.0%}) | "
                     f"{n_stuck_fits}/{n} ({n_stuck_fits / n:.0%}) | "
                     f"{n_stuck_chains}/{n * chains} | {med_rhat:.3f} |")
    lines += ["", "| init_radius | seed | converged | max R-hat | divergences | suspect chains |",
              "| --- | --- | --- | --- | --- | --- |"]
    for x in rows:
        sus = ", ".join(str(c + 1) for c in x["suspect_chains"]) or "-"
        lines.append(f"| {x['init_radius']} | {x['seed']} | {x['converged']} | "
                     f"{x['max_rhat']:.3f} | {x['divergences']} | {sus} |")
    report = "\n".join(lines) + "\n"
    with open(os.path.join(study_dir, "init_study_summary.json"), "w") as fh:
        json.dump(rows, fh, indent=2)
    with open(os.path.join(study_dir, "init_study_summary.md"), "w") as fh:
        fh.write(report)
    return rows, report


def _post_job(args):
    theta, mu, m, seed, n_steps, params = args
    model = paper_model(theta=theta, m=m, mu=mu, r_learn=params["r_learn"],
                        r_mort=params["r_mort"], max_age=params["max_age"],
                        legacy_aging=params.get("legacy_aging", False))
    return model.simulate(n_steps, burn_in=params["n_burn_in"], seed=seed,
                          record=("fst",)).series["fst"]


def _post_job_indexed(args):
    k, payload = args
    return k, _post_job(payload)


def posterior_simulations(draws, n_per_cond, n_steps, cores, seed, params, checkpoint=None):
    rng = np.random.default_rng(seed)
    n_draws = draws["log_theta"].size
    sample = rng.choice(n_draws, 3 * n_per_cond, replace=n_draws < 3 * n_per_cond)
    m_in = np.repeat([0.0, 0.05, -0.05], n_per_cond)
    jobs = []
    for s, dm, r in zip(sample, m_in, spawn_seeds(seed + 1, len(sample))):
        theta = float(np.exp(draws["log_theta"][s]))
        mu = float(inv_logit(draws["logit_mu"][s]))
        m = inv_logit(draws["age_effects"][s]) + dm
        jobs.append((theta, mu, m, r, n_steps, params))
    n = len(jobs)
    out = np.full((n, n_steps), np.nan)
    done = np.zeros(n, bool)
    state = checkpoint.load() if checkpoint else None
    if state is not None:
        out, done = state["out"], state["done"].astype(bool)
        print(f"  resuming posterior simulations: {int(done.sum())}/{n} already done", flush=True)
    todo = [(k, jobs[k]) for k in np.flatnonzero(~done)]
    progress = Progress(n, already=int(done.sum()), every=10)
    try:
        if cores and cores > 1:
            with make_pool(cores) as pool:
                for k, fst in pool.imap_unordered(_post_job_indexed, todo):
                    out[k], done[k] = fst, True
                    progress.tick()
                    if checkpoint and checkpoint.due():
                        checkpoint.save(out=out, done=done)
        else:
            for item in todo:
                k, fst = _post_job_indexed(item)
                out[k], done[k] = fst, True
                progress.tick()
                if checkpoint and checkpoint.due():
                    checkpoint.save(out=out, done=done)
    except KeyboardInterrupt:
        if checkpoint:
            checkpoint.save(out=out, done=done)
            print(interrupted_message(int(done.sum()), n, checkpoint.path))
        raise
    if checkpoint:
        checkpoint.remove()
    burn = min(100, n_steps - 1)
    split = lambda a: out[a * n_per_cond:(a + 1) * n_per_cond, burn:].ravel()
    return dict(emp=split(0), high=split(1), low=split(2))


def plot_figure4(d, draws, sims, age_mig_NL, P, max_age_data, path, warning=None):
    import matplotlib.pyplot as plt
    from matplotlib.gridspec import GridSpec
    col = color_ramp(SET1, P["n_groups"])
    fig = plt.figure(figsize=(12, 4))
    gs = GridSpec(1, 5, width_ratios=[2, 1, 1, 2, 2], figure=fig, wspace=0.3)

    ax = fig.add_subplot(gs[0])
    n_steps = d["trait"].shape[1]
    for i in range(min(100, d["trait"].shape[0])):
        alive = np.flatnonzero(~np.isnan(d["trait"][i]))
        if alive.size == 0:
            continue
        T = alive.max() + 1
        x = np.arange(1, T + 1)
        ax.plot(x, np.full(T, i + 1), color=alpha("black", 0.3), lw=0.8)
        g = d["group"][i, :T].astype(int)
        ax.scatter(x, np.full(T, i + 1), s=4, c=[alpha(col[k], 0.5) for k in g])
    ax.set_xlim(1, n_steps)
    ax.set_ylim(1, 100)
    ax.set_xlabel("Year")
    ax.set_ylabel("Participant ID")
    ax.text(-0.12, 1.05, "a", transform=ax.transAxes, fontsize=12)

    ax = fig.add_subplot(gs[1])
    shade_density(ax, inv_logit(draws["logit_mu"]), col[0])
    ax.axvline(P["mu"], ls="--", color="black", lw=2)
    clean_density_axis(ax)
    ax.set_xlabel(r"Innovation rate $\it{\mu}$")
    ax.text(-0.1, 1.05, "b", transform=ax.transAxes, fontsize=12)

    ax = fig.add_subplot(gs[2])
    shade_density(ax, np.exp(draws["log_theta"]), col[0])
    ax.axvline(P["f"], ls="--", color="black", lw=2)
    clean_density_axis(ax)
    ax.set_xlabel(r"Conformity exp. $\it{\theta}$")

    ax = fig.add_subplot(gs[3])
    MA = max_age_data
    ages = np.arange(1, MA + 1)
    ae = draws["age_effects"]
    for prob, a in ((0.9, 0.9), (1.0, 0.2)):
        lo, hi = np.array([hpdi(ae[:, k], prob) for k in range(MA)]).T
        ax.fill_between(ages, inv_logit(lo), inv_logit(hi), color=alpha(col[0], a), lw=0)
    ax.plot(ages, age_mig_NL[:MA], "k--", lw=2)
    ax.set_ylim(0, 0.8)
    ax.set_xlabel("Age")
    ax.set_ylabel(r"Migration rate $\it{m}$")
    ax.text(-0.12, 1.05, "c", transform=ax.transAxes, fontsize=12)

    ax = fig.add_subplot(gs[4])
    shade_density(ax, sims["high"] - sims["emp"], col[4])
    shade_density(ax, sims["low"] - sims["emp"], col[5])
    ax.set_xlim(-0.15, 0.15)
    ax.set_ylim(0, 30)
    clean_density_axis(ax)
    ax.axvline(0, ls="--", color="lightgrey")
    ax.text(-0.075, 26, "+5% \n migration", color=col[4], ha="center", fontsize=9)
    ax.text(0.075, 26, "-5% \n migration", color=col[5], ha="center", fontsize=9)
    ax.set_xlabel(r"M -> CF$_{ST}$")
    ax.text(-0.05, 1.05, "d", transform=ax.transAxes, fontsize=12)

    if warning:
        fig.suptitle(warning, color="#E41A1C", fontsize=13, fontweight="bold", y=1.04)
    fig.savefig(path, bbox_inches="tight")
    plt.close(fig)


def stan_priors():
    from ..inference.priors import Normal
    return {"mu": Normal(0.0, 2.0, transform="logit"), "theta": Normal(0.0, 1.0, transform="log")}


DEFAULT_TRUTHS = [(mu, th) for th in (1.0, 2.0, 3.0) for mu in (0.05, 0.1, 0.2)]


def _identify_one(args):
    k, mu, theta, P, seed, iter_total, chains, outdir, legacy_aging, init_radius, fresh = args
    sub_dir = os.path.join(outdir, f"identify_{k}")
    os.makedirs(sub_dir, exist_ok=True)
    cache_npz = os.path.join(sub_dir, "fit_cache.npz")
    cache_meta = os.path.join(sub_dir, "fit_meta.json")
    expected = {
        "k": k, "mu": float(mu), "theta": float(theta), "seed": int(seed),
        "iter_total": int(iter_total), "chains": int(chains),
        "legacy_aging": bool(legacy_aging), "init_radius": init_radius, "P": P,
    }
    if not fresh and os.path.exists(cache_npz) and os.path.exists(cache_meta):
        try:
            with open(cache_meta) as fh:
                meta = json.load(fh)
            if meta.get("key") == expected:
                with np.load(cache_npz) as z:
                    return k, mu, theta, z["logit_mu"], z["log_theta"], meta["convergence"], True
        except Exception:
            pass

    age_mig_NL = load_age_migration()
    rng = np.random.default_rng(seed + 1000 * k)
    d = simulate_data(rng, age_mig_NL, dict(P, mu=mu, f=theta), legacy_aging=legacy_aging)
    draws = fit_model(build_stan_data(d, P["n_mod"]), seed + k, chains, sub_dir,
                      iter_warmup=iter_total // 2, iter_sampling=iter_total // 2,
                      chains=chains, show_progress=False, init_radius=init_radius)
    conv_dict = draws["_convergence"].as_dict()
    tmp_npz = cache_npz + ".tmp.npz"
    np.savez_compressed(tmp_npz, logit_mu=draws["logit_mu"], log_theta=draws["log_theta"])
    os.replace(tmp_npz, cache_npz)
    tmp_meta = cache_meta + ".tmp"
    with open(tmp_meta, "w") as fh:
        json.dump({"key": expected, "convergence": conv_dict}, fh, indent=2)
    os.replace(tmp_meta, cache_meta)
    return k, mu, theta, draws["logit_mu"], draws["log_theta"], conv_dict, False


def _load_identify_cache(task):
    k, mu, theta, P, seed, iter_total, chains, outdir, legacy_aging, init_radius, fresh = task
    if fresh:
        return None
    sub_dir = os.path.join(outdir, f"identify_{k}")
    cache_npz = os.path.join(sub_dir, "fit_cache.npz")
    cache_meta = os.path.join(sub_dir, "fit_meta.json")
    expected = {
        "k": k, "mu": float(mu), "theta": float(theta), "seed": int(seed),
        "iter_total": int(iter_total), "chains": int(chains),
        "legacy_aging": bool(legacy_aging), "init_radius": init_radius, "P": P,
    }
    if os.path.exists(cache_npz) and os.path.exists(cache_meta):
        try:
            with open(cache_meta) as fh:
                meta = json.load(fh)
            if meta.get("key") == expected:
                with np.load(cache_npz) as z:
                    return k, mu, theta, z["logit_mu"], z["log_theta"], meta["convergence"], True
        except Exception:
            pass
    return None


def _terminate_pool(pool):
    """Best-effort termination of worker processes on Ctrl-C so no queued work runs."""
    procs = getattr(pool, "_processes", None) or {}
    for proc in list(procs.values()):
        try:
            proc.terminate()
        except Exception:
            pass
    pool.shutdown(wait=False, cancel_futures=True)


def identify_stan(n_test, P, *, seed=1, iter_total=3000, cores=1, outdir="output",
                  truths=None, legacy_aging=False, init_radius=DEFAULT_INIT_RADIUS,
                  keep_unconverged=False, chains=4, fresh=False):
    from ..identify import analyze
    from ..inference.abc import Posterior

    truths = list(truths or DEFAULT_TRUTHS)
    truths = [truths[k % len(truths)] for k in range(n_test)]
    priors = stan_priors()
    tasks = [(k, mu, theta, P, seed, iter_total, chains, outdir,
              legacy_aging, init_radius, fresh)
             for k, (mu, theta) in enumerate(truths)]

    results = [None] * n_test
    pending = []
    for task in tasks:
        hit = _load_identify_cache(task)
        if hit is not None:
            k, mu, theta, lmu, lth, cdict, cached = hit
            results[k] = hit
            print(f"[{k + 1}/{n_test}] mu = {mu}, theta = {theta}: cached "
                  f"(converged={cdict['converged']})", flush=True)
        else:
            pending.append(task)

    n_workers = max(1, (cores or 1) // max(1, chains))
    if pending:
        if n_workers == 1 or len(pending) == 1:
            for task in pending:
                k, mu, theta, lmu, lth, cdict, cached = _identify_one(task)
                results[k] = (k, mu, theta, lmu, lth, cdict, cached)
                print(f"[{k + 1}/{n_test}] mu = {mu}, theta = {theta}: fitted "
                      f"(converged={cdict['converged']})", flush=True)
        else:
            w = min(n_workers, len(pending))
            print(f"Fitting {len(pending)} dataset(s), up to {w} in parallel "
                  f"({chains} chains each on {cores} cores) ...", flush=True)
            pool = ProcessPoolExecutor(max_workers=w)
            task_iter = iter(pending)
            in_flight = set()
            try:
                for _ in range(w):
                    in_flight.add(pool.submit(_identify_one, next(task_iter)))
                while in_flight:
                    done, in_flight = wait(in_flight, return_when=FIRST_COMPLETED)
                    for fut in done:
                        k, mu, theta, lmu, lth, cdict, cached = fut.result()
                        results[k] = (k, mu, theta, lmu, lth, cdict, cached)
                        print(f"[{k + 1}/{n_test}] mu = {mu}, theta = {theta}: fitted "
                              f"(converged={cdict['converged']})", flush=True)
                        nxt = next(task_iter, None)
                        if nxt is not None:
                            in_flight.add(pool.submit(_identify_one, nxt))
            except KeyboardInterrupt:
                _terminate_pool(pool)
                n_done = sum(r is not None for r in results)
                print(f"\nInterrupted after {n_done}/{n_test} datasets. Completed fits are "
                      f"saved in {outdir}/identify_*; rerun the same command to resume.",
                      flush=True)
                raise
            else:
                pool.shutdown(wait=True)

    posts, truths_u, conv, excluded = [], [], [], []
    for k, mu, theta, lmu, lth, cdict, _ in results:
        conv.append(dict(cdict, mu=mu, theta=theta))
        if not cdict["converged"] and not keep_unconverged:
            excluded.append(k)
            print(f"  dataset {k + 1} left out of the report (not converged)", flush=True)
            continue
        U = np.column_stack([lmu, lth])
        posts.append(Posterior(priors, U, np.ones(len(U))))
        truths_u.append([np.log(mu / (1 - mu)), np.log(theta)])
    notes = []
    if excluded:
        notes.append(f"{len(excluded)} of {n_test} Stan fits did not converge and were left out "
                     f"(datasets {', '.join(str(k + 1) for k in excluded)}); see "
                     f"convergence-seed-*.json. Rerun with another --seed or a smaller "
                     f"--init-radius.")
    elif any(not c["converged"] for c in conv):
        notes.append("Some Stan fits did not converge and were kept (--keep-unconverged): "
                     "treat those rows with suspicion.")
    info = {"method": "stan", "design": f"{P['n_record']} participants x {P['n_steps']} years",
            "truths": [list(t) for t in truths], "convergence": conv, "notes": notes}
    if not posts:
        raise RuntimeError("no Stan fit converged, so there is nothing to analyse. " + " ".join(notes))
    return analyze(priors, np.array(truths_u), posts, info=info)


def main(argv=None):
    import matplotlib
    matplotlib.use("Agg")
    p = argparse.ArgumentParser(prog="miras paper longitudinal", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--cores", type=int, default=os.cpu_count())
    p.add_argument("--seed", type=int, default=1)
    p.add_argument("--outdir", default="output")
    p.add_argument("--reuse", action="store_true", help="load cached stage outputs if present")
    p.add_argument("--refit", action="store_true",
                   help="reuse the cached simulated data but redo the Stan fit and posterior "
                        "simulations (e.g. with another --seed or --init-radius)")
    p.add_argument("--fresh", action="store_true",
                   help="ignore checkpoints / cached --identify or --init-study fits and start over")
    p.add_argument("--n-post-sims", type=int, default=100, help="posterior simulations per condition")
    p.add_argument("--post-steps", type=int, default=300, help="years per posterior simulation")
    p.add_argument("--iter", type=int, default=3000, help="Stan iterations per chain (half warm-up)")
    p.add_argument("--identify", type=int, metavar="N", default=0,
                   help="instead of the figure, run a resumable Stan identifiability report on N datasets")
    p.add_argument("--init-study", type=int, metavar="N", default=0,
                   help="refit the longitudinal data with N seeds across --init-radii to measure "
                        "how often chains get stuck")
    p.add_argument("--init-radii", default="default,0.5",
                   help="comma-separated init radii for --init-study (default: 'default,0.5')")
    p.add_argument("--init-radius", type=float, default=DEFAULT_INIT_RADIUS, metavar="R",
                   help="start Stan chains in (-R, R) on the unconstrained scale "
                        f"(default: {DEFAULT_INIT_RADIUS}, from the 5-seed init study; "
                        "pass 2.0 for Stan's default)")
    p.add_argument("--keep-unconverged", action="store_true",
                   help="with --identify: analyse fits that did not converge instead of "
                        "leaving them out")
    p.add_argument("--legacy-aging", action="store_true", help="replicate the R ageing quirk")
    p.add_argument("--quick", action="store_true", help="tiny smoke-test run")
    p.add_argument("--track", action="store_true", help="record the run with daftar")
    args = p.parse_args(argv)

    if args.refit:
        args.reuse = True
    P = dict(DATA_PARAMS)
    sim_params = dict(SIM_PARAMS, legacy_aging=args.legacy_aging)
    if args.quick:
        P.update(n_burn_in=100, n_skip=20, n_steps=10, n_record=100)
        sim_params.update(n_burn_in=100)
        args.n_post_sims, args.post_steps, args.iter = 4, 120, 400

    os.makedirs(args.outdir, exist_ok=True)

    if args.identify:
        with tracked("paper-longitudinal-identify", params=vars(args), seed=args.seed,
                     enabled=args.track) as run:
            report = identify_stan(args.identify, P, seed=args.seed, iter_total=args.iter,
                                   cores=args.cores, outdir=args.outdir,
                                   legacy_aging=args.legacy_aging, init_radius=args.init_radius,
                                   keep_unconverged=args.keep_unconverged, fresh=args.fresh)
            print(report.summary())
            path = os.path.join(args.outdir, "longitudinal_identifiability.md")
            with open(path, "w") as fh:
                fh.write(report.to_markdown())
            report.to_json(os.path.join(args.outdir, "longitudinal_identifiability.json"))
            run.log_results({f"contraction.{q['name']}": q["contraction"] for q in report.parameters})
            run.log_result("n_findings", len(report.findings))
        return

    f_data = os.path.join(args.outdir, "longitudinal_data.pkl")
    f_draws = os.path.join(args.outdir, "longitudinal_draws.npz")
    f_sims = os.path.join(args.outdir, "longitudinal_posterior_sims.npz")
    age_mig_NL = load_age_migration()
    rng = np.random.default_rng(args.seed)

    if args.init_study:
        if os.path.exists(f_data) and not args.fresh:
            with open(f_data, "rb") as fh:
                d, stan_data = pickle.load(fh)
        else:
            print("Simulating longitudinal data for --init-study ...")
            d = simulate_data(rng, age_mig_NL, P, legacy_aging=args.legacy_aging)
            stan_data = build_stan_data(d, P["n_mod"])
            with open(f_data, "wb") as fh:
                pickle.dump((d, stan_data), fh)
        radii = parse_init_radii(args.init_radii)
        seeds = list(range(args.seed, args.seed + args.init_study))
        _, report = init_radius_study(stan_data, seeds, radii=radii, cores=args.cores,
                                      outdir=args.outdir, iter_total=args.iter, fresh=args.fresh)
        print("\n" + report)
        return

    with tracked("paper-longitudinal", params=vars(args), seed=args.seed, enabled=args.track) as run:
        if args.reuse and os.path.exists(f_data):
            with open(f_data, "rb") as fh:
                d, stan_data = pickle.load(fh)
        else:
            print("Simulating longitudinal data ...")
            d = simulate_data(rng, age_mig_NL, P, legacy_aging=args.legacy_aging)
            stan_data = build_stan_data(d, P["n_mod"])
            with open(f_data, "wb") as fh:
                pickle.dump((d, stan_data), fh)
        print(f"  {stan_data['N']} observations from {stan_data['N_id']} participants")

        if args.reuse and not args.refit and os.path.exists(f_draws):
            draws = dict(np.load(f_draws))
        else:
            print("Fitting Stan model ...")
            draws = fit_model(stan_data, args.seed, args.cores, args.outdir,
                              iter_warmup=args.iter // 2, iter_sampling=args.iter // 2,
                              init_radius=args.init_radius)
            np.savez_compressed(f_draws, **{k: v for k, v in draws.items() if k != "_convergence"})
        converged = draws_converged(draws)
        if not converged and "_convergence" not in draws:
            dg = np.asarray(draws["_diagnostics"], float)
            print(f"  WARNING: the cached fit did NOT converge (max R-hat = {dg[0]:.3f}, "
                  f"divergent transitions = {int(dg[1])}); see convergence-seed-*.json or "
                  f"refit (README, 'Convergence of the longitudinal fit').", flush=True)
        mu_hat = float(inv_logit(draws["logit_mu"]).mean())
        th_hat = float(np.exp(draws["log_theta"]).mean())
        run.log_results({"mu_posterior_mean": mu_hat, "theta_posterior_mean": th_hat,
                         "converged": converged})
        print(f"  posterior mean mu = {mu_hat:.3f} (true {P['mu']}), "
              f"theta = {th_hat:.2f} (true {P['f']})"
              f"{'' if converged else '  [NOT CONVERGED: unreliable]'}")

        from .. import __version__
        post_ck = Checkpoint(
            os.path.join(args.outdir, "longitudinal_post_sims_checkpoint.npz"),
            {"workflow": "longitudinal_post_sims", "n_post_sims": args.n_post_sims,
             "post_steps": args.post_steps, "seed": args.seed,
             "legacy_aging": args.legacy_aging, "init_radius": args.init_radius,
             "mu_hat": round(mu_hat, 8), "th_hat": round(th_hat, 8),
             "version": __version__},
        )
        if args.fresh or args.refit:
            post_ck.remove()
        if args.reuse and not args.refit and os.path.exists(f_sims):
            sims = dict(np.load(f_sims))
        else:
            print("Simulating with posterior estimates ...")
            sims = posterior_simulations(draws, args.n_post_sims, args.post_steps,
                                         args.cores, args.seed, sim_params, checkpoint=post_ck)
            np.savez_compressed(f_sims, **sims)

        path = os.path.join(args.outdir, "TimeSeries.pdf")
        plot_figure4(d, draws, sims, age_mig_NL, P, stan_data["Max_age"], path,
                     warning=None if converged else
                     "Stan fit did NOT converge: panels b-d are unreliable")
        run.add_output(path)
    print(f"Figure written to {path}" + ("" if converged else "  (marked NOT CONVERGED)"))
