"""Tests for 0.2.4 paper workflow additions: stuck-chain init study,
resumable + parallel --identify, and checkpoints for posterior simulations
and ABC predictions."""
import json
import numpy as np
import pytest

from miras.inference.stan import Convergence
from miras.paper import abc as paper_abc
from miras.paper import longitudinal as paper_long
from miras.runner import Checkpoint, make_pool


def _fake_conv(converged=True, suspect=()):
    return Convergence(
        max_rhat=1.002 if converged else 1.55,
        divergences=0 if converged else 1200,
        per_chain_divergences=[0, 0, 0, 0] if converged else [0, 0, 1200, 0],
        per_chain_means={"logit_mu": [-2.2] * 4, "log_theta": [1.1] * 4},
        suspect_chains=list(suspect),
        n_draws_per_chain=1500,
        converged=converged,
    )


def test_init_radius_study_runs_and_resumes(tmp_path, monkeypatch):
    calls = []

    def fake_fit(stan_data, seed, cores, outdir, iter_warmup=100, iter_sampling=100,
                 chains=4, show_progress=False, init_radius=None):
        calls.append((init_radius, seed))
        ok = (init_radius == 0.5) or (seed != 2)
        diag = _fake_conv(converged=ok, suspect=[] if ok else [2])
        import os
        os.makedirs(outdir, exist_ok=True)
        with open(os.path.join(outdir, f"convergence-seed-{seed}.json"), "w") as fh:
            json.dump(dict(diag.as_dict(), init_radius=init_radius), fh)
        return {"logit_mu": np.zeros(20), "log_theta": np.zeros(20),
                "age_effects": np.zeros((20, 5)), "_convergence": diag}

    monkeypatch.setattr(paper_long, "fit_model", fake_fit)
    assert paper_long.parse_init_radii("default,0.5") == [None, 0.5]
    rows, md = paper_long.init_radius_study({"N": 10}, seeds=[1, 2], radii=(None, 0.5),
                                            outdir=str(tmp_path), iter_total=200)
    assert len(calls) == 4 and len(rows) == 4
    assert "| default | 2 | 1/2 (50%) |" in md
    assert "| r0.5 | 2 | 2/2 (100%) |" in md
    assert (tmp_path / "init_study" / "init_study_summary.json").exists()

    # Second run loads everything from cache without calling fit_model again
    calls.clear()
    rows2, _ = paper_long.init_radius_study({"N": 10}, seeds=[1, 2], radii=(None, 0.5),
                                            outdir=str(tmp_path), iter_total=200)
    assert calls == [] and rows2 == rows


def test_identify_stan_resumes_cached_fits(tmp_path, monkeypatch):
    fitted = []

    def fake_sim(rng, age_mig, P, legacy_aging=False):
        return {"trait": np.zeros((2, 2))}

    def fake_build(d, n_mod):
        return {"N": 10}

    def fake_fit(stan_data, seed, cores, outdir, iter_warmup=100, iter_sampling=100,
                 chains=4, show_progress=False, init_radius=None):
        fitted.append(seed)
        rng = np.random.default_rng(seed)
        diag = _fake_conv(converged=True)
        return {"logit_mu": rng.normal(-2.2, 0.05, 80),
                "log_theta": rng.normal(0.7, 0.05, 80),
                "age_effects": np.zeros((80, 5)),
                "_convergence": diag}

    monkeypatch.setattr(paper_long, "simulate_data", fake_sim)
    monkeypatch.setattr(paper_long, "build_stan_data", fake_build)
    monkeypatch.setattr(paper_long, "fit_model", fake_fit)
    P = dict(paper_long.DATA_PARAMS, n_burn_in=10, n_skip=5, n_steps=5, n_record=10)

    # First run fits 2 datasets and writes fit_cache.npz + fit_meta.json
    rep1 = paper_long.identify_stan(2, P, seed=1, iter_total=200, cores=1, outdir=str(tmp_path))
    assert fitted == [1, 2]
    assert (tmp_path / "identify_0" / "fit_cache.npz").exists()
    assert (tmp_path / "identify_1" / "fit_meta.json").exists()

    # Extending to 3 datasets skips datasets 0 and 1 and only fits dataset 2
    fitted.clear()
    rep2 = paper_long.identify_stan(3, P, seed=1, iter_total=200, cores=1, outdir=str(tmp_path))
    assert fitted == [3] and len(rep2.parameters) == 2

    # fresh=True refits all datasets
    fitted.clear()
    paper_long.identify_stan(2, P, seed=1, iter_total=200, cores=1, outdir=str(tmp_path), fresh=True)
    assert fitted == [1, 2]


def test_longitudinal_posterior_simulations_checkpoint_resumes(tmp_path):
    draws = {
        "log_theta": np.full(10, np.log(2.0)),
        "logit_mu": np.full(10, -2.2),
        "age_effects": np.full((10, 90), -2.5),
    }
    params = dict(paper_long.SIM_PARAMS, N=300, n_groups=6, n_burn_in=10, n_mod=5)
    full = paper_long.posterior_simulations(draws, n_per_cond=2, n_steps=12, cores=1,
                                            seed=7, params=params)
    # Simulate an interrupted run with half the 6 jobs already completed
    ck_path = tmp_path / "post_ckpt.npz"
    ck = Checkpoint(ck_path, {"t": 1})
    # Reconstruct full 6 x 12 matrix via a one-pass run with checkpoint saved mid-way
    # by pre-populating jobs 0, 2, 4 from a deterministic check
    rng = np.random.default_rng(7)
    sample = rng.choice(10, 6, replace=False)
    from miras.paper._plot import spawn_seeds, inv_logit
    m_in = np.repeat([0.0, 0.05, -0.05], 2)
    out = np.full((6, 12), np.nan)
    done = np.zeros(6, bool)
    for k in (0, 2, 4):
        s = sample[k]
        job = (float(np.exp(draws["log_theta"][s])), float(inv_logit(draws["logit_mu"][s])),
               inv_logit(draws["age_effects"][s]) + m_in[k],
               spawn_seeds(8, 6)[k], 12, params)
        out[k] = paper_long._post_job(job)
        done[k] = True
    ck.save(out=out, done=done)
    resumed = paper_long.posterior_simulations(draws, n_per_cond=2, n_steps=12, cores=1,
                                               seed=7, params=params, checkpoint=ck)
    for k in ("emp", "high", "low"):
        np.testing.assert_array_equal(resumed[k], full[k])
    assert not ck_path.exists()


def test_abc_predict_checkpoint_resumes(tmp_path):
    rng = np.random.default_rng(3)
    df = paper_abc.make_jobs(rng, 4, n_steps=10, n_burn_in=10)
    df["N"] = 300
    df["n_groups"] = 6
    df["n_mod"] = 5
    with make_pool(1) as pool:
        full = paper_abc.predict(pool, df, seed=9, legacy=False)
        ck = Checkpoint(tmp_path / "pred.npz", {"k": 1})
        partial = np.full(4, np.nan)
        partial[:2] = full[:2]
        ck.save(preds=partial, n_done=np.array(2))
        resumed = paper_abc.predict(pool, df, seed=9, legacy=False, checkpoint=ck)
    np.testing.assert_array_equal(resumed, full)


def test_convergence_rhat_params_ignores_unidentified_offset_ridge():
    import pandas as pd
    from miras.inference import stan

    rng = np.random.default_rng(0)
    n, C = 200, 4
    cols = ["divergent__", "logit_mu", "log_theta", "logit_m",
            "age_effects[1]", "age_effects[2]", "age_offsets[1]"]
    raw = np.zeros((n, C, len(cols)))
    raw[:, :, 1] = rng.normal(-2.17, 0.01, (n, C))
    raw[:, :, 2] = rng.normal(1.11, 0.01, (n, C))
    raw[:, :, 3] = rng.normal(-1.5, 0.1, (n, C))
    raw[:, :, 4] = rng.normal(-2.0, 0.02, (n, C))
    raw[:, :, 5] = rng.normal(-1.8, 0.02, (n, C))
    raw[:, :, 6] = rng.normal(0.0, 0.1, (n, C))
    summ = pd.DataFrame(
        {"R_hat": [1.0004, 1.0012, 1.0246, 1.0033, 1.0021, 1.0252]},
        index=["logit_mu", "log_theta", "logit_m",
               "age_effects[1]", "age_effects[2]", "age_offsets[1]"],
    )

    class FakeFit:
        column_names = cols
        def summary(self): return summ
        def draws(self): return raw

    # Full summary check still sees the logit_m / age_offsets ridge
    c_all = stan.convergence(FakeFit(), ("logit_mu", "log_theta"))
    assert not c_all.converged and c_all.max_rhat == pytest.approx(1.0252)

    # Restricted to identified longitudinal parameters: converged, while recording max_rhat_all
    c_id = stan.convergence(FakeFit(), paper_long.KEY_PARAMS,
                            rhat_params=paper_long.CONVERGENCE_PARAMS)
    assert c_id.converged and c_id.max_rhat == pytest.approx(1.0033)
    assert c_id.max_rhat_all == pytest.approx(1.0252)
    assert c_id.as_dict()["max_rhat_all"] == pytest.approx(1.0252)

    # A real R-hat issue on age_effects still fails convergence
    summ.loc["age_effects[2]", "R_hat"] = 1.08
    c_bad = stan.convergence(FakeFit(), paper_long.KEY_PARAMS,
                             rhat_params=paper_long.CONVERGENCE_PARAMS)
    assert not c_bad.converged and c_bad.max_rhat == pytest.approx(1.08)
