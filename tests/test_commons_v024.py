"""miras.commons 0.2.4: learning-event recording, network identifiability
designs, scenario default horizon, and specification variants (D4c, D3b, D8)."""
import json

import numpy as np
import pytest

from miras.commons import (CommonsModel, Group, Learning, LearningEvents, Mechanisms, Resource,
                           Seeding)
from miras.commons import experiments as ex
from miras.commons import identify as ci
from miras.commons.cli import main as commons_main, run_tag

SMALL = {
    "groups": [{"name": "A", "size": 60, "tightness": 0.1, "parochialism": 0.8, "power": 2.0},
               {"name": "B", "size": 40, "tightness": 0.9, "parochialism": 0.8, "power": 0.5}],
    "resource": {"rho": 0.7},
    "timings": ["scarcity"],
}


def test_events_recorded_with_accounting_identities():
    m = CommonsModel([Group("A", 80, tightness=0.2, contact=0.3),
                      Group("B", 80, tightness=0.8, contact=0.3)],
                     resource=Resource(rho=0.7))
    res = m.run(120, Seeding(mode="all", timing="scarcity"), seed=5)
    ev = res.events
    assert isinstance(ev, LearningEvents)
    assert ev.conf_events.shape == (120, 2)
    assert np.array_equal(ev.social_switches, ev.conf_switches + ev.payoff_switches)
    assert np.all(ev.adopt_ingroup <= ev.adopt_social)
    assert np.all(ev.adopt_social <= ev.social_switches)
    assert np.all(ev.switch_to_majority <= ev.switch_maj_eligible)
    assert np.all(ev.switch_maj_eligible <= ev.social_switches)
    # Tight group B has far more conformist events than loose group A
    assert ev.conf_events[:, 1].sum() > ev.conf_events[:, 0].sum()
    # Turning conformity off produces zero conformist events and switches
    m_nc = CommonsModel([Group("A", 80, tightness=0.8), Group("B", 80, tightness=0.8)],
                        resource=Resource(rho=0.7),
                        mechanisms=Mechanisms().without("tight_conformity"))
    r_nc = m_nc.run(80, Seeding(mode="all", timing="scarcity"), seed=5)
    assert r_nc.events.conf_events.sum() == 0 and r_nc.events.conf_switches.sum() == 0


def test_network_designs_and_shared_table():
    sim = ci.CommonsSimulator(SMALL, {"mode": "all"}, n_steps=100, waves=2,
                              parameters=("theta", "gamma_share"))
    assert sim.design_columns("network") == [
        "adoption_w2_A", "adoption_w2_B",
        "ingroup_src_w2_A", "ingroup_src_w2_B",
        "maj_switch_w2_A", "maj_switch_w2_B",
    ]
    assert len(sim.design_columns("panel+network")) == 12
    assert len(sim.design_columns("panel+water+network")) == 16
    row = sim({"theta": 2.0, "gamma_share": 1.0}, seed=3)
    assert row.shape == (len(sim.summary_names),)
    assert np.all(np.isfinite(row)) and np.all((row >= 0.0) & (row <= 1.0))

    reports, table = ci.identify_designs(sim, ("survey", "network", "panel+network"),
                                         n_reference=160, n_test=20, accept=0.2, seed=2)
    assert set(reports) == {"survey", "network", "panel+network"} and len(table) == 160
    md = ci.designs_report(reports, sim)
    assert "| network |" in md and "| panel+network |" in md


def test_on_flag_and_run_tag():
    m = Mechanisms().with_enabled("ownership_rejection", "power_imposition")
    assert m.ownership_rejection and m.power_imposition
    with pytest.raises(KeyError):
        Mechanisms().with_enabled("no_such_mech")
    with pytest.raises(ValueError, match="both --on and --off"):
        ex.base_settings(off=("power_share",), on=("power_share",))
    assert run_tag("e1-rho0.7", on=("ownership_rejection",)) == "e1-rho0.7-on-ownership_rejection"
    assert run_tag("scenario-x", on=("within_group_status",), target="elite", steps=2000) ==         "scenario-x-on-within_group_status-target-elite-steps2000"
    assert run_tag("e1-rho0.7") == "e1-rho0.7"   # 0.2.1-0.2.3 names unchanged


def test_d4c_ownership_rejection_reduces_outgroup_adoption():
    groups = [Group("seed", 150, tightness=0.1, altruism=0.9, parochialism=0.1, contact=0.3),
              Group("other", 150, tightness=0.1, altruism=0.5, parochialism=0.9, contact=0.3)]
    m_base = CommonsModel(groups, resource=Resource(rho=0.7))
    m_rej = CommonsModel(groups, resource=Resource(rho=0.7),
                         mechanisms=Mechanisms().with_enabled("ownership_rejection"))
    a_base = np.mean([m_base.run(200, Seeding(mode="originate", group=0, timing="scarcity"),
                                 seed=s).adoption[-1, 1] for s in range(6)])
    a_rej = np.mean([m_rej.run(200, Seeding(mode="originate", group=0, timing="scarcity"),
                               seed=s).adoption[-1, 1] for s in range(6)])
    assert a_rej <= a_base


def test_d3b_targeted_first_adopters_and_within_group_status():
    groups = [Group("G", 100, tightness=0.0, altruism=0.8, parochialism=0.0)]
    m_off = CommonsModel(groups, resource=Resource(rho=0.7))
    m_on = CommonsModel(groups, resource=Resource(rho=0.7),
                        learning=Learning(status_sigma=1.5, beta_status=2.0),
                        mechanisms=Mechanisms().with_enabled("within_group_status"))
    r_elite = m_on.run(120, Seeding(mode="originate", group=0, timing="scarcity", target="elite"), seed=4)
    r_periph = m_on.run(120, Seeding(mode="originate", group=0, timing="scarcity", target="peripheral"), seed=4)
    assert r_elite.adoption.shape == (120, 1) and r_periph.adoption.shape == (120, 1)
    assert r_elite.adoption[20, 0] >= r_periph.adoption[20, 0] - 0.15
    # Default random target + status off matches base model exactly
    r_default = m_off.run(50, Seeding(mode="originate", group=0, timing="scarcity"), seed=9)
    r_explicit = m_off.run(50, Seeding(mode="originate", group=0, timing="scarcity", target="random"), seed=9)
    np.testing.assert_array_equal(r_default.adoption, r_explicit.adoption)
    with pytest.raises(ValueError, match="target"):
        Seeding(target="unknown")


def test_d8_power_imposition_lifts_weak_group():
    groups = [Group("Strong", 200, tightness=0.1, altruism=0.9, parochialism=0.1, power=3.0, contact=0.0),
              Group("Weak", 200, tightness=0.9, altruism=0.1, parochialism=1.0, power=0.5, contact=0.0)]
    m_no = CommonsModel(groups, resource=Resource(rho=0.7), learning=Learning(mu=0.0))
    m_imp = CommonsModel(groups, resource=Resource(rho=0.7),
                         learning=Learning(mu=0.0, imposition_rate=0.2, imposition_threshold=0.5),
                         mechanisms=Mechanisms().with_enabled("power_imposition"))
    sd = Seeding(mode="originate", group=0, timing="scarcity", fraction=0.8)
    r_no = m_no.run(120, sd, seed=3)
    r_imp = m_imp.run(120, sd, seed=3)
    assert r_no.adoption[-1, 1] == 0.0
    assert r_imp.adoption[-1, 1] > 0.5


def test_scenario_cli_default_steps_and_variants(tmp_path):
    cfg = tmp_path / "small.json"
    cfg.write_text(json.dumps(SMALL))
    # Explicit --steps 60 with --on ownership_rejection and --target elite
    assert commons_main(["scenario", str(cfg), "--reps", "2", "--steps", "60", "--cores", "1",
                         "--on", "ownership_rejection,within_group_status", "--target", "elite",
                         "--outdir", str(tmp_path)]) == 0
    assert (tmp_path / "scenario-small-on-ownership_rejection-within_group_status-target-elite-steps60_summary.csv").exists()
    # Error on --on and --off overlap
    assert commons_main(["scenario", str(cfg), "--on", "power_share", "--off", "power_share"]) == 2
