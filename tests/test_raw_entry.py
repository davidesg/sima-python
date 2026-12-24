"""The raw-data entry (docs/STUDY-raw-entry.md): load_data and characterize."""
import os

import numpy as np
import pytest

from sima import mcp_server as M
from sima import raw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FLOUR = os.path.join(ROOT, "examples", "flour_prices", "data", "flour_prices.csv")
MM = os.path.join(ROOT, "examples", "jenkins_alavi", "data", "mink_muskrat.csv")


def _fn(tool):
    return getattr(tool, "fn", tool)


# ── the table ────────────────────────────────────────────────────────────────

def test_dates_and_frequency_are_read():
    names, data, dates = raw.read_table(FLOUR)
    assert names == ["Buffalo", "Minneapolis", "KansasCity"] and data.shape == (100, 3)
    assert raw.infer_start(dates, 12) == (1972, 8)
    t = _fn(M.load_data)("r_fl", FLOUR)
    assert "monthly, 1972.08 - 1980.11" in t
    t = _fn(M.load_data)("r_mm", MM)
    assert "annual, 1850 - 1911" in t


def test_a_numeric_csv_without_header_keeps_its_first_row(tmp_path):
    """The old sima's BUG: the first row was dropped as a header."""
    p = tmp_path / "x.csv"
    rng = np.random.default_rng(1)
    x = 10 + rng.random((40, 2))
    np.savetxt(p, x, delimiter=",")
    names, data, dates = raw.read_table(str(p))
    assert dates is None and data.shape == (40, 2) and data[0, 0] == pytest.approx(x[0, 0])
    assert "Say the frequency" in _fn(M.load_data)("r_x", str(p))
    assert "Say the first date" in _fn(M.load_data)("r_x", str(p), freq=4)
    assert "quarterly" in _fn(M.load_data)("r_x", str(p), freq=4, start="2000Q1")


def test_missing_values_are_refused_with_where(tmp_path):
    p = tmp_path / "m.csv"
    rows = ["date,A,B"] + [f"{2000 + i},{1 + i},{2 + i}" for i in range(40)]
    rows[5] = "2004,,6"
    p.write_text("\n".join(rows))
    t = _fn(M.load_data)("r_m", str(p))
    assert "Cannot load" in t and "A row 5" in t


# ── the characterization ─────────────────────────────────────────────────────

def test_flour_characterization():
    _fn(M.load_data)("r_fl2", FLOUR)
    t = _fn(M.characterize)("r_fl2")
    for h in ("## 1 · TABLE", "## 2 · WHAT IT SHOWS", "## 3 · CONCLUSIONS",
              "## 4 · DECISION", "⏸"):
        assert h in t
    ch = M._sess.get_raw("r_fl2").chars
    assert [(c["lam"], c["d"], c["harmonics"]) for c in ch] == [(0.0, 1, False)] * 3
    assert "3 series are differenced" in t and 'canonical_analysis(name="r_fl2")' in t


def test_each_series_keeps_its_own_and_the_analyst_can_change_it():
    """Mink and muskrat: different d (0 and 1), no consensus. The engine
    proposes levels for the mink (opposite signs: the domain decides); the
    analyst sets logs, as Jenkins and Alavi."""
    _fn(M.load_data)("r_mm2", MM)
    t = _fn(M.characterize)("r_mm2")
    ch = {c["name"]: c for c in M._sess.get_raw("r_mm2").chars}
    assert ch["mink"]["d"] == 0 and ch["muskrat"]["d"] == 1 and ch["muskrat"]["lam"] == 0.0
    assert "they differ here" in t
    t = _fn(M.characterize)("r_mm2", set="mink: lam=0")
    assert ch["mink"]["lam"] == 0.0
    assert "Changed by the analyst: mink: lam = 0" in t
    assert "the series are mink, muskrat" in _fn(M.characterize)("r_mm2", set="otter: d=1")
    assert "lambda is 0" in _fn(M.characterize)("r_mm2", set="mink: lam=0.5")
    g = M._sess.get_raw("r_mm2").guion.entries
    assert [e.node for e in g] == ["N0r", "N0c", "N0c"]


def test_canonical_analysis_on_raw_levels_is_the_ladders():
    """The same lambdas as from the .pre files (test_tiao_box), before any
    model; the menu speaks of characterize, not of the .pre."""
    _fn(M.load_data)("r_fl3", FLOUR)
    assert "Characterize the series first" in _fn(M.canonical_analysis)("r_fl3")
    _fn(M.characterize)("r_fl3")
    c = _fn(M.canonical_analysis)("r_fl3")
    assert "1  0.758    0.870" in c and "3  0.943    0.971" in c
    assert 'characterize(name="r_fl3", set="SERIES: d=0")' in c
    assert "it is the analyst's, in characterize" in c


# ── route U ──────────────────────────────────────────────────────────────────

def test_route_u_builds_the_seed_and_opens_the_ladder(tmp_path):
    """Muskrat and mink from the raw table: the models art's engine ranks
    first, with the provenance in every .pre, the gate repeating it, and the
    guion going on from the raw entry."""
    import shutil
    shutil.copy(MM, tmp_path)
    _fn(M.load_data)("u_mm", str(tmp_path / "mink_muskrat.csv"))
    assert "Characterize the series first" in _fn(M.build_univariate)("u_mm")
    _fn(M.characterize)("u_mm", set="mink: lam=0")
    t = _fn(M.build_univariate)("u_mm")
    assert "mink: (0,0)  AR(2)" in t and "muskrat: (1,0)  AR(2)" in t
    assert "not reviewed in art" in t and "run_gate" in t
    pre = tmp_path / "mink_muskrat_sima" / "mink_u.pre"
    assert raw.PROVENANCE in pre.read_text()
    # inside fue's five free lines: the frequency stays on the sixth (BUG-0007)
    lines = pre.read_text().split("\n")
    assert lines[4] == raw.PROVENANCE and lines[5].startswith("** Frequency")
    # the mean starts at the series' mean: not a unit root carrying the level
    s = M._sess.get("u_mm")
    phi, _theta, mu, _f = s.series[0].polynomials()
    assert abs(sum(phi)) < 0.8 and mu == pytest.approx(1079, abs=5)
    g = _fn(M.run_gate)("u_mm")
    assert "GATE: PASSED" in g and "not reviewed in art: mink, muskrat" in g
    assert "the analysts' models" not in g
    assert [e.node for e in s.guion.entries] == ["N0r", "N0c", "N0u", "N0", "N1"]
    assert "exist and are kept" in _fn(M.build_univariate)("u_mm")


def test_route_u_on_the_flour_prices(tmp_path):
    """Buffalo comes out a random walk (no parameters) in a five-way tie; the
    gate passes on it; the other two are the example's MA(1)s."""
    import shutil
    shutil.copy(FLOUR, tmp_path)
    _fn(M.load_data)("u_fl", str(tmp_path / "flour_prices.csv"))
    _fn(M.characterize)("u_fl")
    t = _fn(M.build_univariate)("u_fl")
    assert "Buffalo: (1,0)  WN" in t and "none (a random walk)" in t
    assert "Minneapolis: (1,0)  MA(1)" in t and "-0.2508" in t
    assert "GATE: PASSED" in _fn(M.run_gate)("u_fl")


# ── route V: the gas furnace, as Tiao and Box ────────────────────────────────

GAS = os.path.join(ROOT, "tests", "data", "gas_furnace.csv")


@pytest.fixture(scope="module")
def gas_v(tmp_path_factory):
    """Series J from the raw table, in levels (d = 0, lambda = 1), route V:
    the univariate models first (sima's builder), through the gate."""
    import shutil
    d = tmp_path_factory.mktemp("gas")
    shutil.copy(GAS, d)
    _fn(M.load_data)("v_gf", str(d / "gas_furnace.csv"), freq=1, start="1000")
    _fn(M.characterize)("v_gf", set="InputGasRate: d=0; CO2: lam=1, d=0")
    t = _fn(M.build_univariate)("v_gf", route="V")
    return d, t


def test_route_v_opens_on_the_univariate_models(gas_v):
    d, t = gas_v
    assert "ROUTE V (Tiao and Box): these models go through the gate" in t
    assert raw.PROVENANCE in (d / "gas_furnace_sima" / "CO2_u.pre").read_text()
    s = M._sess.get("v_gf")
    assert s.route == "V" and all(f.endswith("_u.pre") for f in s.files)
    g = _fn(M.run_gate)("v_gf")
    assert "GATE: PASSED" in g and "this gate is the same as route U's" in g
    assert "identify_matrices" in g and "the analysts' models" not in g


def test_write_specs_is_retired_and_says_so(tmp_path):
    import shutil
    shutil.copy(GAS, tmp_path)
    _fn(M.load_data)("v_old", str(tmp_path / "gas_furnace.csv"), freq=1, start="1000")
    _fn(M.characterize)("v_old", set="InputGasRate: d=0; CO2: lam=1, d=0")
    t = _fn(M.write_specs)("v_old")
    assert t.startswith("write_specs is retired (sima 0.2.5)")
    assert M._sess.get("v_old").route == "V"


def test_route_v_identification_is_tiao_and_box(gas_v):
    """M(l) from the raw table is their Table 12(b); method 2 is not read."""
    i = _fn(M.identify_matrices)("v_gf", nlags=11)
    assert "ROUTE V — the vector first" in i
    assert "METHOD 2 — not the reading of route V" in i and "R_k(a):" not in i
    assert "1649.7" in i and "665.1" in i
    assert "(a) Tiao and Box's order: M(l) is significant up to l = 6" in i
    assert "cross AR of order" not in i


def test_route_v_full_var6(gas_v):
    """The full VAR(6) by exact ML: each series' own AR(6) with the cross
    terms; Tiao and Box's (5.6) phi_1 = 1.93, phi_2 = -1.20 for the input; the
    CO2 receives the gas at lag 3 (the delay); no feedback from CO2 to gas. It
    is close to the least-squares VAR(6) of the stepwise table."""
    from drvarma.identification_mv import stepwise_ar
    assert "route V has none" in _fn(M.estimate)("v_gf", 1, 1, cross="residual")
    e = _fn(M.estimate)("v_gf", 6, 0)
    assert "ROUTE V — the full VARMA(6,0)" in e
    s = M._sess.get("v_gf")
    L = s.fits[s.current]
    names = list(L.result.names)
    x = dict(zip(names, L.result.x))
    t = dict(zip(names, np.asarray(L.result.x) / np.asarray(L.result.std_errors)))
    assert x["phi_InputGasRate[B^1]"] == pytest.approx(1.93, abs=0.03)
    assert x["phi_InputGasRate[B^2]"] == pytest.approx(-1.20, abs=0.03)
    assert t["AR3[CO2<-InputGasRate]"] < -2.0
    assert all(abs(t[f"AR{k}[InputGasRate<-CO2]"]) < 2.0 for k in range(1, 7))
    data = np.genfromtxt(GAS, delimiter=",", skip_header=1)
    P = stepwise_ar(data, 6)["Phi_all"][5]          # LS, (l, i, j)
    assert x["phi_InputGasRate[B^1]"] == pytest.approx(P[0, 0, 0], abs=0.05)
    assert x["AR3[CO2<-InputGasRate]"] * 100 == pytest.approx(P[2, 1, 0] * 100, abs=5)


def test_route_v_yardstick_is_the_sessions_univariates(gas_v):
    """The yardstick is the univariate models the session was opened on; the
    VAR(6) forecasts the CO2 better (the input helps), not the gas."""
    ev = _fn(M.evaluate)("v_gf", 6, 0, 200, horizon=3)
    s = M._sess.get("v_gf")
    cand, diag = list(s.evaluations.values())[-1]
    assert cand[("CO2", 3)]["RMSE"] < 0.8 * diag[("CO2", 3)]["RMSE"]
    assert "nothing to give" in _fn(M.evaluate)("v_gf", 6, 0, 200, horizon=3,
                                                yardstick="x.pre")


# ── B and C: structure and simplification (Tiao and Box) ─────────────────────

def test_structure_finds_the_transfer_function(gas_v):
    """VAR(6): CO2 does not enter the gas equation (Tiao and Box: 'phi_12 small
    ... over all lags'), the ordering gas -> CO2 stands, mtram is OFFERED."""
    _fn(M.estimate)("v_gf", 6, 0)
    # wait for the job: under the exact likelihood (drvarma 0.5.0) the two
    # refits take ~28 s here, past structure's default wait of 20 s; the
    # numbers are the truncated ones' to the digit
    t = _fn(M.structure)("v_gf", wait=300)
    assert "CO2 -> InputGasRate                LR = 6.01, df 6, p 0.4223" in t
    assert "InputGasRate -> CO2                LR = 205.13" in t
    assert "A triangular ordering stands: InputGasRate -> CO2" in t
    assert "TRANSFER NETWORK" in t and "mtram" in t and "does not hand back on its own" in t
    assert M._sess.get("v_gf").guion.entries[-1].node == "N4t"


def test_structure_shows_the_spurious_feedback_at_low_order(gas_v):
    """Their Table 14: at AR(2) a feedback appears that is not there."""
    _fn(M.estimate)("v_gf", 2, 0)
    t = _fn(M.structure)("v_gf", wait=300)
    assert "CO2 -> InputGasRate                LR = 32.24, df 2" in t
    assert "No triangular ordering stands" in t and "SPURIOUS feedback" in t


def test_simplify_and_adopt(gas_v):
    """|t| < 1 on the VAR(6): 9 coefficients (own ones too: route V), the LR
    does not object, AIC and BIC fall; adopting it reuses the cached fit."""
    _fn(M.estimate)("v_gf", 6, 0)
    t = _fn(M.simplify)("v_gf")
    assert "to zero (9):" in t and "phi_CO2[B^5]" in t
    assert "LR = 6.21, df 9, p 0.7186" in t and "AIC falls, BIC falls" in t
    call = t[t.index('estimate(name="v_gf"'):].split("`")[0]
    zeros = call.split('zeros="')[1].rstrip('")')
    s = M._sess.get("v_gf")
    n_fits = len(s.fits)
    e = _fn(M.estimate)("v_gf", 6, 0, zeros=zeros)
    # adopting reuses the cached fit (no new fit); the envelope's title names the
    # model adopted, with its zeros
    assert len(s.fits) == n_fits and "9 coefficients at zero" in e.splitlines()[0]
    assert s.current[5] and "phi_CO2[B^5]" in s.current[5]
    assert "phi_CO2[B^5]" not in s.fits[s.current].result.names


# ── the echelon form (Lutkepohl and Poskitt) ────────────────────────────────

def test_the_echelon_form_on_the_gas_furnace(gas_v):
    """identify_echelon: SC picks (2, 2), HQ (3, 2). With equal indices the
    echelon form IS the VARMA(2, 2): the same optimum, -2649.24, from the
    zero start and from the stage-II one; how the search stops there (the
    gradient, the step or no lower point: termcode 1, 2 or 3) depends on the
    start kept and on the numpy and scipy of the Python. On route U the form
    is refused."""
    t = _fn(M.identify_echelon)("v_gf", max_index=6)
    assert "Chosen by SC: InputGasRate 2, CO2 2" in t and "HQ would choose (3, 2)" in t
    # the other criterion's choice, as an option of the envelope with its call
    assert "HQ's choice, if the residuals of (A) show what it leaves out" in t
    assert '`estimate(name="v_gf", indices="3, 2")`' in t
    e = _fn(M.estimate)("v_gf", indices="2, 2")
    s = M._sess.get("v_gf")
    ech = s.fits[s.current].result
    assert ech.logL == pytest.approx(-2649.2382, abs=1e-3) and ech.termcode in (1, 2, 3)
    # two starts, the engine's (zero, drvarma 0.4.0) and stage II: one optimum
    assert 'PATH: two starts ("zero", "echelon") reach the same optimum' in e
    _fn(M.estimate)("v_gf", 2, 2)
    var = s.fits[s.current].result
    assert var.logL == pytest.approx(ech.logL, abs=1e-3) and var.npar == ech.npar
    assert "the files' order (InputGasRate, CO2)" in t


def test_the_echelon_form_on_route_u():
    """Jenkins and Alavi's muskrat and mink (route U, AR(6)/MA(1) and AR(4)):
    the search says (3, 1), and the rows' own AR(n_i)/MA(n_i) replace the
    univariate regular ARMA (drvarma Ladder own="free"); no seasonal factor,
    so no factor check. The residual cross MA is not an echelon form."""
    import json
    ex = os.path.join(ROOT, "examples", "jenkins_alavi", "art")
    _fn(M.load_pre)("u_e", json.dumps([os.path.join(ex, "MUSKRAT_m03.pre"),
                                         os.path.join(ex, "MINK_m02.pre")]))
    _fn(M.run_gate)("u_e")
    t = _fn(M.identify_echelon)("u_e")
    assert "Chosen by SC: MUSKRAT 3, MINK 1" in t
    assert "ROUTE U: each row's own part is a free AR(n_i)/MA(n_i)" in t
    e = _fn(M.estimate)("u_e", indices="1, 1")
    assert "ROUTE U — the ECHELON FORM with Kronecker indices (MUSKRAT 1, MINK 1)" in e
    assert "THE ROW FACTOR'S CHECK" not in e
    s = M._sess.get("u_e")
    L = s.fits[s.current]
    own = [n for n in L.result.names if n.startswith(("phi", "theta"))]
    assert own == ["phi_MUSKRAT[B^1]", "theta_MUSKRAT[B^1]", "phi_MINK[B^1]",
                   "theta_MINK[B^1]"]
    assert "not an echelon form" in _fn(M.estimate)("u_e", indices="1, 1",
                                                    cross="residual")


def test_route_u_never_simplifies_the_univariate_models():
    """On route U the diagonal is art's: simplify proposes cross terms only,
    and an own zero is refused."""
    import json
    ex = os.path.join(ROOT, "examples", "jenkins_alavi", "art")
    _fn(M.load_pre)("u_s", json.dumps([os.path.join(ex, "MUSKRAT_m03.pre"),
                                         os.path.join(ex, "MINK_m02.pre")]))
    _fn(M.run_gate)("u_s")
    e = _fn(M.estimate)("u_s", 0, 0, zeros="phi_MINK[B^1]")
    assert "the diagonal is art's" in e
    _fn(M.estimate)("u_s", 2, 0)
    t = _fn(M.simplify)("u_s", t=2)
    assert "phi_" not in t.split("## 2")[0]
