# Changelog — sima-tseries

## 0.2.7 — 2026-12-24

**The engines of the exact likelihood: drvarma >= 0.5.0 and drvec >= 0.2.0.**
In drvarma and drvec, C and port, the default method was the APPROXIMATE
likelihood: the line that turns the method into AS 311's tolerance was
inverted, so `-m 1` truncated the ξ sequence at 1e-3 (drvarma
docs/ESTUDIO-xitol.md in atsw-gui). drvarma 0.5.0 and drvec 0.2.0 (drvec C
0.14) make the exact likelihood the default again, as designed; a model with
an MA part may move, a pure VAR or VEC does not. The examples' job caches are
keyed on the engines' versions, so they were rebuilt with
`tools/build_example_caches.py` (`docs/PUBLISHING.md`, step 4): in the seven
jobs no number moves (the rank tests' LR already took both sides
untruncated); the engine's files change in their version line and in the
`Estimation` line, which no longer reads "xi sequence truncated at 1e-3".
What moves is on the MA invertibility wall, where the point reached is the
optimizer's path: Lutkepohl and Poskitt's unrestricted (1, 1, 1) gives logL
-658.93 and log|Σ̃| 4.736 after 231 iterations (it was -660.00, 4.760 and
206), the same digits as drvarma C 5.0 on the same files; the ridge of E1's
VEC with q = 1 spans 757.8 to 773.6 (760.5 to 773.1). The tutorials say so;
every other number they quote is unchanged. In the battery, the FEVD band
test leaves the M6 pair, whose VAR(1) now goes to the MA wall (where the
engine rightly refuses a band), for a pure AR pair; and the gas furnace's
`structure` waits for its job, whose two refits take ~28 s (the numbers are
the same to the digit).

**The server announces sima's version (BUG-0023).** `serverInfo.version` in
the `initialize` was the version of the `mcp` library (1.30.0). Found by the
use test of atsw (art-python docs/ESTUDIO-prueba-de-uso.md, finding 1).

## 0.2.6 — 2026-12-19

**sima works on Windows (BUG-0022).** The tools imported drvarma, scipy and
the rest when they were called, and on Windows a DLL loaded while the server
reads stdin from the client's pipe waits forever: `load_pre` and
`load_example` never returned. The server now loads them when it starts,
before it reads stdin (1.8 s), and the child processes it starts get no stdin.
No number changes.

## 0.2.5 — 2026-12-18

**The floors, and the examples' job caches, for the engines of atsw 2.2.0.**
drvarma >= 0.4.0, drvec >= 0.1.3 and fue >= 0.1.23 (the reasons in
`pyproject.toml`). The caches' key holds the versions of fue, drvarma and
drvec, so they were rebuilt with `tools/build_example_caches.py` against those
releases, from PyPI (`docs/PUBLISHING.md`, step 4): the seven `result.json`
are the same bytes, and the engine's files differ only in their first line,
the version of drvec that wrote them; the key changes. `docs/TOOLS.md`
regenerated (`estimate`'s description had moved on).

**The yardstick of a VEC with an MA part was too kind (drvec BUG-68).** For a
VEC, `evaluate` (C8) takes the out-of-sample errors from drvec and those of
the univariate models from drvarma. drvec's rolling evaluation took its
residuals from one pass over the whole sample, so each forecast had seen the
data after its origin; drvarma's cuts the data at each origin. The VEC was
being measured with an advantage. It only bites with q > 0: on the flour
prices (r = 1, window 71) the one-step RMSE of the VEC with q = 1 was 12.00,
11.38 and 9.28 and is 13.49, 12.39 and 9.86 with the fixed engine; with
q = 0, sima's default, nothing moves. Fixed in drvec C (atsw-gui #233) and in
its port (drvec-python #15); sima needs no change, but **a verdict "the VEC
gains" reached with q > 0 on an earlier drvec has to be run again**. The
requirement on drvec rises with its next release.

**The iteration in one answer (package B).** `estimate` answers as art's
iteration: the specification, the estimated model, the diagnosis and the
reformulation, always stated (an intervention in art for a large residual, a
model for the residuals, simplify, a restart; or none: to the yardstick). In
the guided lane the diagnosis' figures come with it; in the autonomous lane
they are written to disk only. A fit that is not an optimum is not diagnosed.
- The residual diagnosis no longer reads one portmanteau cell at 5 % as
  structure (observation t of the trial run): the correlations beyond the
  band must exceed chance (binomial), or a cell must stand beyond Bonferroni;
  each cell's degrees of freedom discount the system's p + q.
- `structure`'s refits run in parallel, one process each (`sima.parallel`,
  `SIMA_WORKERS`, default cores - 1), and fits already made are reused
  (observation i).

**The packages: the univariate base and the hand-over.** sima was unbalanced
against art's lanes in how it packs the information (`sima.package`).
- `run_gate` answers with the univariate base as one package: each series'
  model as its file carries it (Box-Jenkins notation, interventions dated),
  where it comes from (art's guion beside the file: the version, the lane,
  why art kept it, its diagnosis, and whether the file was edited since),
  the gate, and the order, purpose and route the system is built on.
- It ends in the CHECKPOINT, in both lanes: the autonomous lane stops there
  too, for the analyst to see the models before the system. A load with
  `checkpoint=False` skips it (an unattended run), and the hand-over says
  nobody saw the base.
- `hand_over` is one package, the models first: the univariates and the
  system adopted (its cross coefficients), the yardstick, what the model says
  (the responses and the decomposition as read, kept in the guion), the
  decisions with their reasons, the caveats, what was set aside, the figures.
  The HTML guion opens with it.
- The hand-over no longer says characterize's outliers are modelled nowhere
  when the models come from art, which decided them; it lists art's own
  caveats instead (a model delivered with a failed Q or JB, not the adopted
  version, edited since). N0a is in the guion's nodes.

**The autonomous trial run (25-nov-2026), what it found.** The US monetary VAR
from raw data, the univariate models built in art's autonomous lane with
`art_brief`.
- In the autonomous lane the figures are written to disk and linked from the
  guion, but not returned as images nor opened in the viewer: they cost the
  agent tokens and the windows get in the way. `SIMA_FIGURES=1` shows them in
  any lane, `SIMA_FIGURES=0` hides them in any lane.
- `record_decision` records the raw entry's nodes (N0c, N1b, N0a) before
  `load_pre`; they go on in the session `load_pre` opens.
- The menus of `characterize` and `canonical_analysis` offer `art_brief` and
  sima's builder on either route (`build_univariate(route="V")`), not the
  retired `write_specs`.
- `art_brief` says how interventions are specified: ask art for the form
  first (`suggest_intervention_form`), in levels (a spike in the differences
  is a step in the level), depart from it only with a written reason (art's
  BUG-0264); and name the files with the series' name.
- A tool called with an argument it does not take refuses it, naming it (it
  was ignored in silence: `levels=True` sent to a server one version behind
  returned the responses of the differences).

**The guided trial run (25-nov-2026), what it found.** The US monetary VAR
(IPI, IPC, WTI, FF; 1990-2007), walked from `load_pre` to `hand_over` in the
guided lane on the compiled engines.
- `hand_over` listed "None recorded" as caveats when the responses and the
  decomposition had been read off a VAR that was not adopted (the univariates
  were, by rule 1). It now lists what was read off a fit other than the
  adopted model, and the Cholesky order those responses rest on; and
  `record_decision(caveat=...)` records what a decision leaves open, which
  `hand_over` lists.
- `impulse_response` and `plot_impulse_response` take `levels`: the impulse
  response of each series' LEVEL to the same single shock, its own
  differences undone (summed for d = 1; a series with d = 0 left as it is),
  its band from the same draws, and the PERMANENT EFFECT Psi(1) P where the
  level converges (d = 1; dotted in the figure). The text says what it is: an
  impulse response, numerically the step response of the differences but to
  one shock; the responses of the differences die out, those of the level
  converge. And `scale` ("FF=25": the shock rescaled so its own response at
  h = 0 is 25 in the table's units). The table says the units of each series.
- The IRF panels are fitted each to its own largest value, band included, as
  the acf and pacf are, with finer steps: one scale per row let a series' own
  shock flatten every cross response in its row. The same in the VEC's level
  responses; the variance decomposition keeps 0-100.
- The P of a residual pair discounts the system's orders, p + q, as
  GraphMaker did for a VARMA(p, q); it discounted the univariate operators as
  expanded (an AR(3) x AR(1)12 is an AR(15)), which left 8 d.f. over 17 lags
  and rejected every pair of a clean fit.
- The session has its own folder, `sima_<name>/` in the folder that holds
  its files: the guion (`<name>.sima.json`, `.html`) and `figs/`. They went
  into the first series' folder.
- Under the MCP server, each figure is also opened in the desktop's viewer,
  as art does (`SIMA_NO_VIEWER` turns it off; `SIMA_VIEWER` turns it on in a
  script, or under the server on Windows).
- `simplify` prints the coefficients in each series' units, as `estimate`.
- The UNITS line of `load_pre` names what differs: different lambdas with a
  common factor need nothing in the files.
- A tool call that fails leaves no step in the guion; the guion counts the
  dates with large residuals, as the report does.
- After an adoption, `structure` offers `hand_over`, not `evaluate`; its
  docstring states its cost (a refit per test: ~12 minutes with 4 series).

**N0a, `art_brief`: the univariate models built in art.** From raw data,
instead of sima's light builder, the agent can build each series' model in
art, the analyst's tool, one series after another (art's rule), and load the
adopted `.pre` files with `load_pre(..., route=...)`. `art_brief` gives the
brief: the cost (2-4 minutes and 105,000-144,000 tokens per series, measured
in art's autonomous lane), the rules for every series once (art's protocol,
the lane, `objetivo="multivariante"`, a pure AR unless the MA is very clear,
the stop rule) and, per series, its folder, its `load_data` call and sima's
characterization as evidence. sima does not call art. `load_pre` goes on
with the raw entry's guion when the session has the same name.

**The first route V is retired.** It wrote specifications with no univariate
model (`write_specs`), built a yardstick aside and went round the gate.
Route V now goes through the gate on both entries: `load_pre(..., route="V")`
with the analyst's models, or `build_univariate(..., route="V")` from raw
data, sima's builder first. `write_specs` calls the latter and says it is
retired; `evaluate(yardstick=...)` has nothing to take (the yardstick is the
session's univariate models on both routes). The per-order specification
files, the yardstick built aside and their texts are gone.
- The worked examples `tiao_box` and `lutkepohl_poskitt` run on the new
  route. Tiao and Box's numbers are the same both ways (the VAR(6), the
  VAR(2) and their restricted AR(6) give the same likelihoods). Lütkepohl and
  Poskitt's unrestricted (1, 1, 1) moves from −659.17 to −660.00: the
  univariate models now give the means, and drvarma no longer flips an own
  MA in its cast. The C engine gives the same number on the same files.
- The identification of route V reads the whole matrices (Tiao and Box), as
  before; its text no longer says there are no univariate models.

**An own MA factor outside the circle, said.** With a drvarma that reports
`own_ma_outside` (the engine's warning: an own MA factor, read alone, ended
outside the unit circle, which fue never estimates), `estimate` says it in
the table and in the conclusions, and does not call that stop a convergence.

**No fold with drvarma 0.4.0.** The engine no longer casts each series with
fue's flip (its BUG-0030: the C's ladder builds the polynomial from the
parameters as they are and refuses a non-invertible MA operator; the port now
does the same). The "fold of an own MA(1)" that sima read (BUG-0008) was a
property of that flip: with this engine there is none, and
`evidence.folded_own_ma` returns nothing. The flour prices' echelon form
(1, 1, 1), which stopped at the fold on glibc and on the wall on macOS, now
ends on the MA invertibility wall on every platform, and sima says so. Where
on the wall is the platform's (there is no maximum there, and the path
follows the last digit of each platform's arithmetic): −658.9552 on Linux,
the C's number digit for digit; −659.2055 on Windows; −659.7980 on macOS. The reading of the fold stays for an older
drvarma.

**Route V through the gate (the engine's route V, drvarma 0.4.0).**
- **`load_pre(route="V")`.** The univariate models go through the gate as on
  route U; past it `estimate(p, q)` replaces each series' regular ARMA by a
  free AR(p)/MA(q), the whole VARMA(p, q) matrix free (the C's `-route v`).
  The univariates give the mean, the deterministic terms, the interventions
  and the yardstick: no file per order, no yardstick built aside. The report
  carries the engine's warnings when p or q is below a univariate's order,
  and the row factor's check. Own lags can be held at zero (`zeros`), and the
  echelon form runs on it. Route U stays the default.
- The first route V (`write_specs`, from raw data) is untouched; it is to be
  replaced by this one (`ARCHITECTURE.md` §3.1).

**With drvarma 0.4.0 (the engine re-homologated against the C).**
- **No `preliminary` start by sima's choice.** drvarma 0.4.0 deprecates it (it
  is not in the C engine). The second start of a VARMA with an MA is now
  `zero` beside `ols`; `forecast`'s refit on a shorter window starts at `ols`.
  Asked for by name, `preliminary` is passed on and the engine says so.
- **The echelon form from two starts.** The engine now starts it at zero, as
  the C. sima also runs the stage-II start and keeps the higher, saying
  whether they agree.
- **m6's cross identification moves**: the gate re-estimates the deterministic
  terms of a series whose window is trimmed, so the residuals and their CCFs
  are those of the common window (6 pairs show something, not 5).

**From the evaluation of 20-nov (point 2).**
- **Route V's caveats in `hand_over`.** It names the route and what it leaves
  open: no validated univariate base until N5, nothing reusable as a `.pre`.
  It also says where the yardstick came from: the analyst's models, or the
  builder's, not reviewed in art. It no longer says a route V specification's
  "univariate model was not validated in art"; a specification has none.
- **characterize's outliers in the caveats**, series by series with their
  dates. They are modelled nowhere. On route V they stay in the system's
  dynamics, and art's guided lane is where they are decided.
- **Two starts for a VARMA with MA.** With q > 0 and no start asked for,
  `estimate` also fits from a second start (preliminary, or zero) and keeps
  the higher logL. The report says whether the two agree. Jenkins and Alavi's
  VARMA(2,1) has two maxima, −545.00 from ols and −547.94 from preliminary,
  which the guard did not see.

**The "ols" start, when drvarma has it** (drvarma > 0.3.4; the C's
`-start ols`, homologated). It is the original drvarma's `init_varma` in the
ladder: least squares of the VAR(p) seeds the parameters of the relation.
- Route U: the cross AR terms and Q's covariances; the own models stay the
  `.pre`'s.
- Route V: the same. The own models are never seeded on either route (the
  ladder's principle, from art and mtram); on route V the diagonal fit
  estimates them first.

With such a drvarma it is sima's default start for a VARMA (not the echelon
form) and the start the BUG-0019 guard retries from. With drvarma 0.3.4,
nothing changes: the default stays zero, and the guard retries from
"preliminary". A fit asked as ols and fallen back to zero (not admissible) is
reused by the start asked for. On the US monetary VAR the zero start leaves
two VAR(2)s 50 points below their VAR(1); from ols, none.

**From the trial run** (the US monetary VAR, 19-nov):
- **BUG-0019.** `estimate`'s cache ignored `start`, so the second path never
  ran, and a VAR(2) that drvarma left 50 points below its VAR(1) (drvarma
  BUG-0027) was read as an optimum. The cache now keeps the best optimum
  known per specification:
  - the same start reuses it and says so;
  - another start optimises again and keeps the higher logL;
  - a fit below a model it nests, or one that stalled, is retried once from
    the preliminary start (from "ols" when drvarma has it, see above), and
    the report says so.
- **`lag_order(name, pmax)`.** The order of the VAR by LR on the fitted models,
  VAR(0) → … → VAR(pmax), in Tiao and Box's sequential reading. It shows their
  least-squares M(l) beside the LR, with AIC and BIC as information. LR only.
- **The language.** The instructions say to keep answering in the user's
  language however much English the tools send back. The trial run drifted
  into English after a few calls.
- **The purpose.** For a VARMA, leave it empty rather than forcing
  "forecast" or "long run".

**Local, opt-in telemetry** (`sima.telemetry`). It is OFF unless
`SIMA_TELEMETRY` names a folder. Then every tool call leaves one JSON line,
and its whole answer goes in `answers/<seq>-<tool>.md`. Nothing leaves the
machine.

Each line holds:
- the session, the tool, its arguments and how long it took;
- the lane, and how the answer ended (the pause, the autonomous call, or
  neither);
- the guion steps the call added, and the decisions it opened and closed;
- the adoption;
- any exception, with its traceback (the call still raises).

The file's first line records the versions of sima and its engines. It is for
trial runs and for teaching: the conversation records what was said, this
records what the server did. It never changes a tool's answer.

**BUG-0018: the canonical analysis reads the levels without the deterministic
terms.** In route U it read each `.pre`'s levels with its harmonics and
interventions inside. That inflated lam and the order by M(l), which
`prepare_vec` proposes as p. On the US monetary VAR (the repro) the order was
14; without the terms it is 4.

Now (`sima.levels`, no new engine):
- the seasonality is always removed;
- the interventions are removed by default (`interventions="keep"` leaves them
  in), and the answer gives the other reading too;
- mu and a trend are never removed;
- the table says what was removed, series by series.

**P3: the map, and where an analysis stands.**
- `docs/DECISION_NODES.md` (served as `sima://doc/DECISION_NODES`), in the
  style of mtram's. For each node it gives what leaves it undetermined, the
  evidence, the guided lane, and the autonomous lane's DECLARED default. It
  separates the stops (the gate, a rank with no finished bootstrap, a
  conditional or triangular system that is mtram's, the MA wall) and what
  is not a node.
- `where(name)` gives the path walked, the decisions still open with their
  options, what was adopted or set aside, and the protocol's next node. It
  informs and records nothing (art's BUG-0180).

**P7: the close.** `hand_over(name)`, recorded at N7, in both lanes. It gives:
- the adopted model, or the univariates, as a finding;
- the yardstick numbers that decided it;
- the caveats that stay open: a file not validated in art, the MA wall, the
  Cholesky order (and whether another was compared), a rank on theory, and
  open decisions;
- what was set aside, and the `export_guion` call.

It says so when an adopted VARMA does not win most cells (rule 1).

**P4: the decisions as data.**
- A tool that ends in a decision leaves its guion entry PENDING, with its
  options' calls. The call that takes one closes it and notes which: the
  letter, or "<tool>, other arguments". `record_decision` on the same node
  closes it too. The guided lane is recorded without asking for more (art's
  BUG-0207). The guion lists the decisions still open.
- `adopt(name, model, why)` keeps a model (VARMA or VEC, or "univariates")
  and makes it current. `abandon(name, model, why)` sets a candidate aside.
  `evaluate`'s options now call them.
- The final-stage tools (forecast, the IRF and FEVD, their plots,
  `irf_bands`) warn when they act on a model that is not the adopted one, or
  when the univariates were adopted. They warn; they do not refuse.
- `record_decision` says when a node is not one of sima's.
- Guion entries carry `status`, `proposal`, `chosen` and `closed_by`. The
  guion loads keys it does not know, so a newer guion still opens (it used to
  fail on `Entry(**e)`).
- The bookkeeping never costs a tool its answer.

**P5: the first question leads to a path.** With the lane, the first exchange
can take the model's PURPOSE (`purpose="forecast"` or `"long run"` in
`load_pre`, `load_data`, `load_example`): N0 records it, and N1c
(`prepare_vec`) inherits it instead of asking again; without it, N1c asks as
before. The ORDER of the series is N0's too: `load_pre` says what it fixes
(the Cholesky order, a VEC's normalisation, the frame of the echelon form's
A0) and the guion records it. The instructions add both, and route U or V
for raw data, to the first question.

**P6: one order in N2.** identify_cross (route U) → identify_matrices →
identify_echelon when an MA is in sight; route V starts at the matrices.
`canonical_analysis` now points to the first identification of its route
(it sent route U to the matrices, while `run_gate` sent it to the CCFs), and
`identify_matrices` offers the echelon form whenever one of its orders has
q > 0.

**P2: the lane lives in the session.** "guided" or "autonomous" is declared
once, with `lane=` in `load_pre`, `load_data` or `load_example`; a later load of
the same session keeps it, and N0 (N0r) records it in the guion. One filter on
every tool's answer (`sima.lane`, applied where the tools are registered)
reads it, so the tools that build the envelopes need not:
- guided: the answer as it is, ending in the pause;
- guided and not declared: the same, with one line above the pause saying
  so (a silent default cannot be discussed);
- autonomous: no pause. In its place the `record_decision` call for that
  node, filled with the node and the evidence of the step just recorded and
  `decided_by="LLM"`; the decision and the reason are left to write (it
  informs, it does not decide: art's BUG-0180). A decision's figures go by
  their path, not inside the answer.
In art the lane is per call, which is what let the pause into the autonomous
lane (art's BUG-0181).

**The CCFs are drawn by pyfug** (`pyfug.graphics.ccf`, pyfug >= 2.1.0), the
suite's one CCF drawing. sima borrowed it from drvarma through a private
function (`drvarma.plots._draw_ccf_panel`); the panel is identical (checked
at monthly, quarterly and annual frequency, with the lag-varying band). The
residual CCF (`check_residuals` and `plot_residual_ccf`, VARMA and VEC) is
also written in SVG and PDF, the high definition the C draws in EPS; the
answer names the three paths, and the guion keeps the vectors next to the
PNG.

**P1 — the VARMA core gets the envelope of a node** (`sima.envelope`), as art's
guided lane (art BUG-0094) and as sima's own manual asked (§2.4). The tools
that stop at a decision wrote four sections and a stop mark by hand, fifteen
copies of it; the core — `identify_cross`, `identify_matrices`,
`identify_echelon`, `estimate`, `study_estimation`, `evaluate` — wrote neither,
and its menus were prose with no call. Now every node of the core ends with
TABLE · WHAT IT SHOWS · CONCLUSIONS · DECISION and the stop, and every option
carries its exact call on the session.

- `estimate` no longer says «Next: evaluate»: its first option is N4,
  `check_residuals` — each series' diagnosis and the CCF of every pair, with
  their figures — then N4s `simplify` and N4t `structure`, and N5 last. The
  guided lane used to go from the estimate to the yardstick without ever
  showing the residuals of the estimated model.
- `evaluate` (N5, the node that decides) closes with its four decisions, keep
  the VARMA, stay with the univariates, another candidate, V(l), each with its
  call; it says on which series the VARMA gains.
- The conclusions are READINGS of the facts the tool computes (the optimiser's
  stop, the LR, the weak cross coefficients, the residuals' Q, where it
  gains), never a recommendation. A search that did not start (BUG-0011) still
  gets no LR.
- `tests/test_envelope.py` fixes the contract on Jenkins and Alavi's example:
  the four sections in order, the stop, every option with a call to a tool
  that exists, N4 before N5. The VEC's yardstick keeps its plain text for now
  (`evidence.evaluation_plain`).

The examples' job caches, as the tools and the suite handle them; nothing a
user sees changes.

- **BUG-0016:** `tools/build_example_caches.py` waits for every job to end
  and requires it done before cleaning its folder; `sanitize` refuses a job
  that has not ended done. It had cleaned a running job, which then failed.
- **BUG-0017:** the cache tests cancel, when they end, the jobs still running
  under their `SIMA_JOBS_HOME`: a failed test used to leave its bootstrap
  running, detached, for hours.
- BUG-0015 (a fue or drvarma release invalidates the caches) is by design:
  drvec's port computes the observed LR even with the C engine, on drvarma's
  optimizer and fue's reader, so their versions stay in the key.
  `docs/PUBLISHING.md` step 4 now says a fue, drvarma or drvec release asks
  for the caches rebuilt and a sima release.

## 0.2.4 — 2026-11-17

**BUG-0014: alpha in each series' units, its restriction too.** BUG-0012 took
beta's restrictions and theta to each series' units when the files do not
share a rescaling factor; alpha stayed in the engine's. With Y at
`refactor = 100` and X at 1, `estimate_vec` printed alpha_Y = 30.73 (it is
0.307), and `test_restriction(alpha=...)` imposed `alpha = A psi` in the
engine's units: a restriction that holds exactly with a common factor
(LR = 0) was rejected with p = 0.0072. `alpha_reading` now prints alpha in
each series' units (the t do not change), and the `alpha` matrix is taken in
them (row i of A divided by its display factor). Weak exogeneity, a zero row,
is the same in both. With a common factor nothing changes.

**The examples' job caches, for drvarma 0.3.4.** Their key holds the versions
of fue, drvarma and drvec, so with drvarma 0.3.4 the tutorials ran their
bootstraps instead of serving them. Rebuilt with
`tools/build_example_caches.py` against fue 0.1.22, drvarma 0.3.4 and drvec
0.1.2 (`docs/PUBLISHING.md`, step 4): the seven results are the same; the key
changes.

## 0.2.3 — 2026-11-16

**The scale of the files in a system** (fue >= 0.1.22, drvarma >= 0.3.3,
drvec >= 0.1.2). From the scale study and the audit of the whole ladder
(atsw-gui, `docs/ESTUDIO-escala.md`). No estimate changes.

- **BUG-0011: a search that did not start is not reported as an estimate.**
  With two series about 10 000 and lambda = −1 at `refactor = 100`, the
  optimiser stopped at its first step and sima printed the cross terms at 0
  and "LR = 0.000, p = 1.0000". It now says the search did not start, gives no
  table and no LR, and names the scale of the files as the usual cause.
- **BUG-0012: files that do not share a rescaling factor.** Everything between
  two series was presented, and imposed, in the engine's units: with Y at 100
  and X at 1, `test_restriction(fixb2="-1")` rejected a true beta = −1 with
  p = 0.0000. `load_pre` now says when the files do not share a factor or a
  lambda (and when a series is outside the optimiser's band); the cross terms
  of the VARMA table and theta go in each series' units; and `fixb2` /
  `fixb2row` are taken in those units. drvec's `.out` stays as the C's.
- **BUG-0013: the header names the Hessian the table carries.** It said "the
  finite-difference Hessian" when drvec's had not come out and the standard
  errors were BFGS's.
- `forecast`'s table follows drvarma 0.3.3: a percentage only with logs.

## 0.2.2 — 2026-11-14

**An own MA(1) that stops on the fold is no longer reported as converged,
and the route U `.pre` files go back to fue.** Plus the examples' job caches,
rebuilt for fue 0.1.20, drvarma 0.3.2 and drvec 0.1.1 (the releases with the
macOS 11 wheels).

- **BUG-0008: the fold of an own MA(1).** In an echelon form an own MA(1)
  can stop at exactly θ = −1, the fold of the cast, with the optimiser
  saying "converged" and significant t's (the flour prices, route V,
  indices (1, 1, 1)). `estimate` now says "STOPPED AT THE FOLD OF AN OWN
  MA(1)", drops those coefficients' asterisk (`<- fold`) and points to
  `study_estimation` instead of `evaluate`, as with the joint MA wall;
  `study_estimation` offers to re-estimate with those θ at zero. drvarma is
  not touched: sima reads its result (`evidence.folded_own_ma`). Fits that
  do not stop on the fold do not change.
- **BUG-0007: the route U `.pre` files did not load in fue.** The
  provenance line was inserted as a fifth header line, which moved the
  frequency to line 7. It now goes in the fifth line, which fue leaves free.
  The four `.pre` of `johansen_juselius` are regenerated (identical but for
  the blank line, and their `.out` byte for byte).
- **BUG-0009: the exact tier looks at the libc.** `platform_tier()` says
  "exact" only on Linux x86_64 with a glibc in the measured interval,
  2.35–2.41 (`EXACT_GLIBC`); on other glibcs and on musl it says
  "tolerance", so an example's cache is not served where its bytes do not
  reproduce.
- **BUG-0010:** `test_never_a_partial_result` waits for the job's first
  progress instead of a fixed 0.6 s, which failed on a loaded machine.
- `test_fold` does not pin how the optimiser stops, which depends on the
  platform (on macOS the fit can end on the joint MA wall instead of the
  fold).
- **The job caches**, `examples/*/art/sima_jobs/`, rebuilt with
  `tools/build_example_caches.py` (fue 0.1.20, drvarma 0.3.2, drvec 0.1.1
  with its bundled C 0.13, Linux x86_64): the key holds the engines'
  versions, so the caches of 0.2.1 stopped matching. The numbers do not
  change: every `.out`, `.boot`, `.irfboot` and `result.json` equals 0.2.1's
  but for drvec's version in the header and the versions and key in
  `result.json`; each `example.json` lists the new ids. `fue>=0.1.20`,
  `drvarma>=0.3.2`, `drvec>=0.1.1`, so that the shipped caches match what is
  installed.

## 0.2.1 — 2026-10-31

**The worked examples' job caches, rebuilt for fue 0.1.19 and drvarma 0.3.1.**
A cache's key holds the versions of drvec, drvarma and fue (`jobs.make_key`),
so with the patch releases that add the Python 3.14 wheels the seven caches
of 0.2.0 stopped matching. The tutorials' bootstraps then ran as jobs, minutes
each, instead of returning at once. Found on 2026-10-30, in a clean install on
Arch Linux with Python 3.14 and the new wheels (the preflight's E1 rank, and
`tests/test_example_caches.py`). The numbers do not change: the two releases
change only the packaging.

- `examples/*/art/sima_jobs/` rebuilt with `tools/build_example_caches.py`
  (fue 0.1.19, drvarma 0.3.1, drvec 0.1.0 with its bundled C 0.13, Linux
  x86_64). Every `.out`, `.boot`, `.irfboot` and `result.json` is
  byte-identical to 0.2.0's; only the keys move, and each `example.json`
  lists the new ids (the script does not update them).
- `fue>=0.1.19` and `drvarma>=0.3.1`, so that the shipped caches match what
  is installed.
- Python 3.14 in the classifiers.

## 0.2.0 — 2026-10-28

**Cointegrated systems: sima takes in drvec** (docs/STUDY-vec.md, the study;
docs/PLAN-vec.md, the plan and the user's decisions of 2026-10-17/18). One
session and one guion hold the VARMA and the VEC: each fit carries a kind
tag, VARMA or VEC, and the final-stage tools dispatch on the current one.

- **N1c, the cointegration question** (`prepare_vec`): offered after
  `canonical_analysis` whenever two or more series have d = 1, whatever the
  canonical count (the count sets the menu's emphasis). It records the model's
  PURPOSE, "forecast" or "long run", and runs the checks before the rank (d >= 2,
  D > 0, drvec's refusals, a moved file, the window). The mixed I(0)/I(1) case
  is an option (`mixed=True`), never the default. `canonical_analysis`'s menu
  calls it instead of "drvec (outside sima)"; `run_gate` and `load_pre` name it.
  Its default p from Tiao and Box's M(l) on the levels is the contiguous
  order: it stops at the first run of two non-significant M(l), and a lag
  significant alone beyond it is reported and offered, not taken (shakedown,
  Martín Manjón and Treadway 1985-1995: (R0T, R0) proposed 15, now 4; the gas
  furnace's single gap at 5 keeps its 6). `canonical_analysis` names the
  isolated lags.
- **C1 at small n: the rank is conditional on p.** When n / (M p) is below 15,
  `rank_test`'s report says the verdict can flip with the order (shakedown,
  Martín Manjón and Treadway: 2016-2020 and 2022-2026 reject r = 0 at p = 2
  and not at p = 3 or 4) and offers first `sweep(name, p="p-1,p,p+1", B=...)`.
  `sweep` now runs before any VEC: over prepare_vec's specification it reads
  the RANK only, one cached rank job per order, with each comparison's LR,
  95 % value and p per cell (also in the VEC's sweep).
- **No feedback in the short run, by LR** (`test_restriction(gamma="R30,R3 <-
  R0T")`, drvec's `-gzero`): Gamma_k[equation][regressor] = 0 at every lag.
  With weakex/alpha on the same series it is the conditional model's joint
  test (weak exogeneity and no feedback, Johansen 1992); when it holds, the
  report names the output and the inputs and offers mtram with the same
  files. In two series weakex + gamma is `add_exogenous(series=...)` (-xsys):
  the same model, checked. Shakedown, Martín Manjón and Treadway 1985-2008:
  R0T | (R30, R3), LR 7.83, 8 df, p .45. Needs drvec-python with `-gzero`.
- **The rank by parametric bootstrap** (`rank_test`, C1), the only way to a
  rank: drvec's sequential exact LR, the bootstrap's critical values, the
  Monte Carlo error, a proposed r-hat that the analyst adopts or not; the
  asymptotic table shown as orientation only. `estimate_vec` (C2) refuses
  without a finished rank test for the same specification, unless the rank
  is adopted on theory (`theory=`, written in the guion as such).
  A comparison whose fitted model under H0 is not I(1, r) is said as such
  (BUG-0006): drvec checks it before simulating (Cavaliere, Rahbek and
  Taylor 2012, Algorithm 1 step ii; drvec C 800a540) and draws no sample, and
  the report names the failing condition (an AR root on the unit circle, or a
  common trend lost) instead of "fewer than 10 replications", proposes no
  rank and offers the integration orders, another specification or the rank
  on theory. The shipped caches' `result.json` carry the new field.
- **The C nodes**: `estimate_vec` (the roles asked for: `normalise_on`; drvec's
  .out blocks verbatim; the canonical weights beside beta; a fit on a ridge
  declared, never an optimum), `test_restriction` (LR with its df and p,
  against the best free fit known as well as drvec's), `add_exogenous`
  (-xsys or -xpre/-xlink by the input's order), `long_run` (theta, the
  textbook and the model's half-lives, Gonzalo and Ng, computed in sima),
  `irf_bands` (the bootstrap's bands), `sweep` (robustness, one cached job a
  cell), `plot_rank_bootstrap`.
- **Extended, by the kind tag**: `forecast` (the VEC in levels through
  drvarma's forecaster, `drvec.to_levels_varma`: one forecaster),
  `impulse_response`, `variance_decomposition` and their plots (the levels;
  bands only from the bootstrap), `evaluate` (the yardstick for the VEC on
  drvec's origins: a veto when the purpose is to forecast, a caveat for a
  long-run claim), `plot_forecast`, `plot_residual_ccf`; `reorder` refuses on
  a VEC (another order is another fit); the VARMA-only tools say so.
- **Jobs** (`sima.jobs`): detached processes (`python -m sima.jobs run
  <folder>`) that survive the server and the client; at most cores - 1 slots,
  counted with drvec's workers; one folder per run (`sima_jobs/<id>/` next
  to the first file); a cache keyed by content (the files' bytes, the
  arguments, the engines' versions, the backend, the bootstrap engine, the
  platform tier, the seed); progress as "replication k of B, comparison
  r -> r + 1"; cancellation of the whole process tree; never a partial result
  as final; a ~20 s inline wait. Tools: `job_status`, `job_result`,
  `job_cancel`, `jobs`. The bootstraps run on drvec C when its binary is there
  (drvec's engine="auto"), with the engine in the result's provenance.
- **Provenance on every result**: each guion entry carries the versions of
  sima, drvarma, fue and drvec, the numerical backend, the platform tier and,
  for a job, its engine, seed, cache key and run folder; the HTML guion
  shows it.
- **The examples**: `flour_prices` continues into the rank (the bootstrap
  does not reject r = 0; the VEC's nodes follow on theory, written as such);
  `jenkins_alavi` gains the mixed case (B = 499); `lutkepohl_e1` is new
  (Lütkepohl's E1: r = 1, who corrects, two half-lives, the VARMA-VEC(2,1)'s
  ridge declared); `johansen_juselius` is new (the Danish money demand,
  public data via urca: the bootstrap does not reject r = 0 at n = 55 where
  the asymptotic trace test found one relation; on their theory the relation
  is theirs, LRM = 1.12 LRY - 5.16 IBO + 4.26 IDE); `martin_manjon_treadway`
  is new (U.S. interest rates, FRED, 1985-2008: Martín Manjón and Treadway
  (1997) taken further than the paper, with the rank by bootstrap on the whole
  homogeneous regime, who corrects by LR, the joint test of the conditional
  model and a control with the 10-year rate; MANUAL-vec §3.1). Each ships its job cache (`load_example` copies it), and on
  Linux x86_64 a rerun reproduces its files byte for byte
  (tests/test_example_caches.py; tools/build_example_caches.py builds them).
  The caches were rebuilt on drvec C 800a540 (#14: BUG-64's last-resort
  start, the I(1, r) check and the bootstrap block's new text): replications
  that failed to fit now converge, so a few p-values move in the third
  decimal (flour_prices r = 1: 0.784 to 0.786; lutkepohl_e1 r = 1: 0.345 to
  0.346, 499 usable of 499) and no verdict changes.
- **Dependencies**: `drvec>=0.1.0` (hard), `drvarma>=0.3.0`, `fue>=0.1.18`.
- The protocol and the rules in the server's instructions: N1c and the C
  nodes; no cointegration claim without a finished bootstrap; the yardstick's
  role by purpose; LR, not Wald; the order of a VEC is its normalisation.
- **The C engine's progress moves at every replication.** drvec C wrote the
  rank bootstrap's `.boot` through a 4 KB buffer, so a job's count jumped by
  ~160 replications and `job_status` added a note saying so; atsw-gui BUG-63
  flushes it line by line, and drvec-python bundles that C (csrc/ from
  atsw-gui abe6602). The note is gone.

## 0.1.1 — 2026-10-16

**The PyPI page and the install.** The Homepage pointed at
`github.com/davidesg/sima`, which does not exist; it is `sima-python`, with
Repository, Issues and Changelog beside it. The README's links were relative
and broke on PyPI; they are absolute now. Its protocol table was 0.1's first
one: it now has the raw entry (routes U and V), the canonical analysis, the
three identifications, the checking, the simplification, the structure,
`study_estimation` and the examples.

**The raw entry names its extra.** `pip install sima-tseries` does not bring
art, and `characterize` said "pip install art-tseries"; now it, an Excel table
without pandas, and `load_example` of an example that starts from the data
(lutkepohl_poskitt, tiao_box) say `pip install "sima-tseries[raw]"`, which the
README's Install section now shows (tests/test_raw_extra.py).

## 0.1.0 — 2026-10-15

### The worked examples of Tiao and Box and of the echelon form

Each of the three forms now has a worked example on its authors' own data,
as Jenkins and Alavi's had:
- `tiao_box`: Box and Jenkins' gas furnace, route V from the raw table. It
  reproduces the M(l) of their Table 12, the absence of feedback at AR(6)
  and the spurious feedback at AR(2) (Table 14), and their restricted AR(6)
  (5.7), with transfer weights close to their Table 13.
- `lutkepohl_poskitt`: the flour prices as rates of change, route V. SC and
  HQ choose (0, 0, 0), as their Table 1 does. Their restricted VAR(1) and
  MA(1) with five coefficients come out with their estimates and standard
  errors (Table 2).
- `load_example` loads a raw table too: the manifest's `raw` key gives the
  file, the frequency and the start, and the analysis goes on from
  `characterize`.
- `tools/sync_material.py` leaves out route V's specifications (`<data>_sima/`).
- `MANUAL-echelon.md`: Part 3 is now Lütkepohl and Poskitt's example. It
  corrects a sentence that gave (1, 1, 1) in log levels as "their own
  result": they work on the differences of the logs.

Tests: `tests/test_examples_route_v.py`.

### The echelon form on route U: the row factor

drvarma's echelon stage 4 (`docs/ECHELON_PLAN.md` §4) takes route U's models
into the echelon form:
- the seasonal and fixed-frequency factors of each `.pre` multiply its whole
  row (the row FACTOR);
- its regular ARMA is replaced by the row's free AR(n_i)/MA(n_i)
  (`Ladder(own="free")`).

What changes in sima:
- `identify_echelon` runs on route U. It searches each row filtered by its
  factor, in passes (drvarma `search_row_factors`): first with the
  univariate factors, then with those of the joint fit of each choice.
- `estimate(indices=)` fits the form on route U. When a row carries a
  factor, it reports THE ROW FACTOR'S CHECK: the LR against the same rows
  with the factor's restriction dropped (`Ladder.factor_test`), recorded in
  the guion.
- `cross="residual"` is refused with indices on either route.

On the examples:
- the flour prices (route U) give (1, 0, 0), which converges with white
  residuals;
- muskrat and mink give (3, 1);
- in the IPC the factor holds (p 0.16).

Tests: route U's echelon form on muskrat and mink (`tests/test_raw_entry.py`)
and on the IPC with its annual factors (`tests/test_echelon.py`).

### The third form: the echelon VARMA, `identify_echelon` and `estimate(indices=)`

Lütkepohl and Poskitt's (1996) echelon form on route V. Needs drvarma's
`Ladder(echelon=)` and `drvarma.echelon` (its stages 3a-3b).
- `identify_echelon(max_index=3, criterion="SC")` searches the Kronecker
  indices on the stationary vector: a long VAR, then least squares per
  candidate. It prints the criterion table and a menu, says that the order
  of the series is part of the form, and records the decision in the guion.
- `estimate(name, indices="2, 2")` writes each series' spec with its own
  AR(n_i)/MA(n_i) and fits the echelon form. It starts at the least-squares
  estimates. `structure`, `simplify`, `check_residuals`, `evaluate(indices=)`,
  `forecast` and `study_estimation` know the form: a fit key now carries the
  indices.
- Route U refused it then: its diagonal is the univariate model. The row
  factor (above) lifts that.
- `estimate`'s `start` defaults to the Ladder's own: zero for the VARMA, as
  before, and the least-squares estimates for the echelon form.

Tests: `tests/test_echelon.py` (a simulated (1, 0) system) and the gas
furnace in `tests/test_raw_entry.py`, where SC picks (2, 2), i.e. the
VARMA(2, 2), which from this start converges where from zero it stops on
the step size. Manual: `docs/MANUAL-echelon.md`.


**Hosking's Q on residuals subtracts the ARMA coefficients** (drvarma
BUG-0015). The estimation report (N3) uses `df = m²·s − k`, with k each
series' own ARMA coefficients plus the free cross ones. The pair's Q in the
cross identification (N2) uses `4·K − (k_i + k_j)`. It used `m²·s` and almost
never rejected. Needs drvarma with `Ladder.n_arma()`. The residual-ccf figure
keeps GraphMaker's `4(K − (p + q))`.

**`sima --help` and `--version` answer and exit** (drvarma BUG-0014). They
used to start the stdio server, so the command seemed to hang. Test:
`tests/test_cli_help.py`.

### The forecast figure is fuf's, drawn by pyfug

- `forecast_figure` draws each series with `pyfug.plot_forecast` (fufplot.c),
  from `forecast_data`. The grid of «all» puts those figures side by side.
  It used to be drawn here with pieces of `fue.plots` and
  `fue.report_forecast`.
- fuf's rule for what is drawn: λ ≥ 0 gives the annual change (a rate in %
  under a log, the series' units otherwise); λ < 0 gives the level. sima
  used to draw the level for every λ ≠ 0.
- pyfug is a dependency.

### Tiao and Box's structure and simplification: `structure`, `simplify`

- `estimate(..., zeros=)` holds coefficients at zero, by their printed names:
  - cross terms (`AR3[CO2<-GAS]`) on either route;
  - a series' own (`phi_CO2[B^5]`) on route V only, written into its spec as a
    fixed coefficient.

  Route U's diagonal is art's, and is refused. A fit already made with the
  same arguments is reused. `evaluate` takes `zeros` too.
- `simplify` (N4s): the coefficients with |t| < 1 (or `t=`) at zero, the model
  refitted, the LR against the full fit, AIC and BIC, and what fell below the
  threshold in the refit (another round). Tiao and Box (1981, §4).
- `structure` (N4t): for each ordered pair, the LR test that series j does not
  enter series i's equation. With up to 4 series it also tests every
  triangular ordering. When one stands, the system is a transfer network and
  sima OFFERS mtram with the same `.pre` files; it never hands back on its own.
  It warns that a low-order fit can show a spurious feedback.
- **Gas furnace:**
  - VAR(6): CO₂ → gas LR 6.0 with 6 d.f. (p 0.42), so gas → CO₂ stands;
  - VAR(2): the spurious feedback of their Table 14 (LR 32.2, p < 0.0001);
  - `simplify` drops 9 coefficients (LR 6.2, 9 d.f., p 0.72; AIC and BIC fall).
- **Muskrat–mink:** feedback both ways, a simultaneous system.

### Route V from raw data: `write_specs` — the vector first

- `write_specs` (N0v) writes each series' fue `.inp` with only its
  characterization (λ, d, D or harmonics, the mean when d = D = 0) and opens
  the session in route V (Tiao and Box).
- In route V:
  - `identify_matrices` reads the vector: method 1, the whole matrices and
    M(l). It does not pretend a method 2 (there are no univariate models), and
    proposes M(l)'s full VAR(p);
  - `estimate(p, q)` writes each series' spec with a free AR(p)/MA(q) of its
    own (`<SERIES>_v_p{p}q{q}.inp`), so the ladder is the full VARMA(p, q);
  - `evaluate` compares it with univariate models built by route U's builder,
    for the yardstick only.
- No `.pre` is written for the system. Its estimates are rows of the system.
- **Gas furnace** (Series J), from the raw table in levels:
  - M(l) is Tiao and Box's Table 12(b);
  - the exact VAR(6) has φ₁ 1.92 and φ₂ −1.19 for the input (their 1.93,
    −1.20), CO₂ receiving the gas at lag 3, and no feedback;
  - out of sample, the VAR(6) improves CO₂'s forecasts by 17–46 % at h ≥ 2
    but worsens the input's: the unrestricted model needs simplifying.

### Route U from raw data: `build_univariate`

- `build_univariate` (N0u) builds each series' model on its characterization:
  - the orders art's engine ranks first, with ties shown;
  - the mean when d = D = 0, starting at the series' mean (from 0, the mink's
    AR went to a unit root to carry the level), or a drift only if |t| ≥ 2;
  - a fue fit and a Ljung-Box check;
  - `<SERIES>_u.inp/.pre/.out`, every `.pre` marked "not reviewed in art".

  It then opens the ladder session on those files, the guion going on from the
  raw entry. The gate repeats the provenance, and the menu offers art for any
  series with a tie or a residual problem.

### The raw-data entry: `load_data` and `characterize`

- `load_data` (N0r): an Excel or CSV table of raw series in original levels,
  with an optional date column. Frequency and start are inferred from the
  dates or given. Missing values are refused, saying where. A numeric
  header-less CSV keeps its first row (the old sima dropped it).
- `characterize` (N0c): each series' λ, d (art's policy), seasonality and a
  preliminary outlier scan, with art's engine and in art's order. Each series
  keeps its own transformation: there is no joint consensus. `set=` records the
  analyst's changes ("mink: lam=0").
- `canonical_analysis` also reads the characterization's levels, before any
  model.
- The two routes, U (univariates first) and V (the vector first), are next
  (`docs/STUDY-raw-entry.md`). The `raw` extra declares art-tseries, pandas and
  openpyxl.

### Tiao and Box's tools: the stepwise M(l) and the canonical analysis

- `identify_matrices`, method 1: Tiao and Box's (1981) stepwise autoregression
  beside Jenkins and Alavi's S_k. It shows the indicator symbols of each
  partial autoregression matrix, M(l) with its chi-squared p-value, and the
  residual variances. The reading compares the last significant M(l) with S_k's
  cut-off, and option (d) offers M(l)'s order as the cross order when they
  differ.
- `canonical_analysis` (node N1b): Box and Tiao's (1977) canonical analysis of
  the transformed LEVELS. It gives the components from least to most
  predictable, their combinations and, for a VAR(1), the variance components.
  When two or more series are differenced and fewer components are near 1
  (√λ ≥ 0.90, on the scale of a root), it says the joint model may not need
  every difference and names drvec. It never changes a d. `run_gate` proposes
  it when two or more series are differenced.
- `examples/flour_prices` (`load_example("flour_prices")`): the flour prices of
  Tiao and Tsay (1989), from three univariate models to the yardstick, with the
  tutorial. Design and decisions: `docs/STUDY-tiao-box.md`.

### Worked examples in real time: `examples`, `load_example`

- `load_example("jenkins_alavi")` copies the example's files to
  `~/sima-examples/<name>/` (keeping any already there) and loads its
  univariate models; the analysis goes on node by node with the usual pauses.
  `examples()` lists them. The assistant follows the tutorial,
  `sima://example/<name>` (`examples/<name>/TUTORIAL.md`): what to look at at
  each step and what the original analysis found, added after each report.
  The tools do not change in a tutorial. `sima://examples` is the index; the
  first question offers an example to a new user.
- The examples travel with the package (`tools/sync_material.py` copies them to
  `src/sima/material/examples/`; `pyproject.toml` ships them).

### The manual chapter and the example: Jenkins and Alavi

- `docs/MANUAL-jenkins-alavi.md` (served as `sima://doc/MANUAL-jenkins-alavi`): the method of
  Jenkins and Alavi (1981), how sima implements it tool by tool, and their
  muskrat-mink example with the paper's numbers alongside.
- `examples/jenkins_alavi/`: the two univariate models built in art (`.pre`
  and `.out`), the data, and `run.py`, the walkthrough node by node with
  sima's tools, recording the decisions; tested by
  `tests/test_example_jenkins_alavi.py`.
- `forecast_uncertainty(estwin=)`: the model and the univariate models
  refitted on the first observations, as their §6.3 (Table VIII on 48).
- The guion keeps one line for `plot_identification`, not its whole report.

### `evaluate`: two defects of the report

- The RMSE columns of series in hundreds of thousands (muskrat skins) ran
  into each other ("249170.1660227388.1493"); decimals now follow magnitude.
- Annual data showed only h = 1 and 2 (the seasonal rule of horizons); it now
  shows every year up to 5.

### `check_residuals` is art's diagnosis

- The report in art's four sections (the checking table as a block, what it
  shows, the conclusions, the alternatives with their calls), then the
  figures drvus drew in its diagnosis (and Jenkins and Alavi's figure 7):
  fue's panel for each residual series (pyfug `plot_combined`, the call of
  art's `figura_residuos`: residuals with +-2 bands, acf with its Q, pacf) and
  the residual ccf of each pair in GraphMaker's panel. Several images in one
  answer; the PNGs go to the case's `figs/`.
- The residual ccf's P has GraphMaker's degrees of freedom, 4(K - (p + q)),
  p + q the largest AR plus the largest MA order of the fitted model; when
  none are left the label says so instead of a number.
- The portmanteaus keep at least 2 lags beyond the parameters
  (`figures.q_lags`): the legacy lags (fug's for the acf's Q, GraphMaker's for
  the ccf's P) move up when a long model in annual data would leave none —
  Q with at least 2 d.f., a pair's P with at least 8.

### `plot_identification` reports as art does

- The answer is art's report around the figure: 1 · TABLE (a block to show as
  it is: per pair, lag by lag, ccf and pccf with * beyond the band, the band
  itself when it follows the lag, Haugh's S*), 2 · WHAT IT SHOWS (per side:
  the bars beyond the band, who leads, the cut-off, the isolated ones; S* by
  side), 3 · CONCLUSIONS (the method's reading), 4 · DECISION (the
  alternatives with their calls, and the pause); then the figure. The
  instructions tell the assistant to present it in that order and to give
  its preference as a suggestion, with the argument against.

### The CCFs are GraphMaker's

- `plot_residual_ccf` and `plot_identification` draw drvarma's CCF panel,
  now GraphMaker's (Treadway's, the one drtran's GUI draws): titled "A - B"
  with A leading at k > 0, Hosking's P (not Q) with its degrees of freedom,
  dotted bands, a dashed vertical at lag 0.
- Terse, as the originals: `plot_identification` says the method in one line,
  the pair once above with "ccf" centred under it, "pccf" over the partial, and between the panels
  only "S* ( d.f. ) = value" (method 2; nothing under the others). What they
  mean, the sides of Haugh's test and the conditioning of the partials go in
  the tool's text.

### Jenkins and Alavi's identification as a figure (`plot_identification`)

- One row per pair of series, in drvus' CCF panel (the one drtran reads): the
  correlation function R_k above the partial S_k, both two-sided, on the same
  lag axis and scale — the CCF over its partial as art's ACF over PACF, which
  scales with m where the m x m grid does not. `method=2`: the univariate residuals,
  band 2/sqrt(n), and between the panels Haugh's S* (1976) — the
  independence test of two prewhitened series, in total and by side — where
  fue puts its Q. `method=1`: the stationary series, with
  Bartlett's band (3.13) lag by lag — at 2/sqrt(n) the common ten-year cycle
  of muskrat and mink would read as cross terms. With three or more series
  the partial of a pair is given the others (the VAR of all), and `pairs`
  draws only those chosen; the partial stops at the order the sample
  supports. Recorded at N2.

### The residual-model form, and Jenkins and Alavi's Table VIII

- `estimate(cross="residual")` (and `evaluate`, `study_estimation`): the
  cross MA as a model for the univariate residuals (3.22), multiplied by each
  series' univariate MA; method 2 of `identify_matrices` proposes it. The
  session keeps the two forms as different candidates.
- `forecast_uncertainty`: V(l) of the model against the univariate models by
  lead time, per cent for series in logs (their Table VIII); in sample —
  `evaluate` is the test.
- Validated on their own data, muskrat and mink (1850–1911): fue's univariate
  models reproduce theirs (ARIMA(6,1,1) and AR(4)); the prewhitened r(0) is
  0.38 (theirs 0.42), the lag-1 cross correlations have their signs (more
  muskrat, more mink next year; more mink, fewer muskrat), method 2 reads an
  MA(1) residual model and method 1 a cross AR of order 2, as they found; the
  fitted cross terms carry the predator–prey signs of their (5.10).

### `estimate(start="preliminary")`

- The cross terms can start at Jenkins and Alavi's preliminary estimates
  (drvarma's `Ladder(start=)`): usually the same optimum in fewer iterations,
  and a second path to compare on an ill-defined estimation. The report and
  the guion say which start was used.

### Jenkins and Alavi's checking (`check_residuals`)

- [§5.2] The large residuals judged on the UNCORRELATED transformed residuals
  a* = Q'a (the a_it correlate at lag 0, so one by one they cannot be judged),
  with their dates, the entry to interventions; the residual correlation
  matrices R_k(a); the portmanteau matrix Q_ij, as a summary. A shock of
  opposite sign in two correlated series, ordinary in each, stands out (their
  butter price and purchases).

### Jenkins and Alavi's identification (`identify_matrices`)

- Their two methods [§3.3–3.4], from the ladder: method 2 on the residuals of
  the diagonal system (the univariate models' residuals, prewhitened): the
  correlation matrices R_k, which suggest an MA residual model and its links;
  method 1 on the stationary series of the same files: R_k with Bartlett's
  standard errors, S_k (multivariate Yule-Walker) and Alavi's S_k(q), with the
  determinants for three or more series. The whole-matrix reading (theirs)
  and the off-diagonal one (the cross terms the ladder adds). Then the
  comparison as a menu, with their warning (3.26) when a cross AR shows.
- A cut-off is the end of the initial run of significant lags; isolated lags
  beyond the band are listed apart (one in twenty is chance).
- Phase 1 (B) of `docs/DESIGN-jenkins-alavi.md`; engine:
  `drvarma.identification_mv`.

### MCP resources: what the model can ask for

- `sima://protocol`, the instructions, to reread them mid-analysis.
- `sima://defects`: sima's register and the ENGINE's (drvarma), where the
  defects of the ladder live; one report whole with `sima://defects/{id}` or
  `sima://engine-defects/{id}` (the registers number independently).
- `sima://docs`, `sima://doc/{name}`.
- Read with `fue.bugs`. The material ships inside the package
  (`tools/sync_material.py`, run by the CI before building), so an
  installation serves it; checked on a built wheel.

### The guion as HTML

- `export_guion` writes, besides `<first>.sima.json`, `<first>.sima.html`: a
  self-contained page in art's style — the steps in a table, one section per
  node with the evidence, the decisions highlighted (who decided, what was set
  aside) and the figures at their node (the residual CCFs in N4; the IRF, the
  FEVD and the forecasts in N6). `html=False` skips it.
- The figures are saved in `figs/` next to the first file (no longer in the
  temporary directory) and recorded in the guion, so the page, its figures
  and the JSON travel with the data.

### Figures, in the school's design

- `plot_impulse_response`: the orthogonalised IRF drawn as what it is, a
  function of the lag like an ACF — one panel per (response, shock), thick
  impulses at h = 0..H, the seasonal grid, only the left axis, and the 95 %
  Monte-Carlo band dashed, following h.
- `plot_variance_decomposition`: the same layout and impulses on a fixed
  0-100 % axis with the horizontal axis at 0, its band per horizon shaded
  between the dashed lines; a row reads as in the IRF.
- `plot_residual_ccf`: drvus' two-sided CCF of every residual pair, reusing
  drvarma's panel (the suite's reference), with the Hosking Q.
- `plot_forecast`: the format of FUF (atsw-gui `fufplot.c`) and art
  (`fue.report_forecast`): the annual rate of change (%) of the last H
  observations and the H forecasts with +-1 sigma (the LEVEL with +-2 sigma
  when the series is not in logs), and the ERR panel of the residuals under
  their dates. One figure PER SERIES by default, so the forecast report can go
  series by series; `series` picks one, "all" gives the grid.
- As art and mtram, the image comes inside the answer and is also written as
  a PNG. The numbers are those of the matching text tools. Each figure was
  approved one by one (2026-09-29).

### Restricted cross terms: `links`

- `identify_cross` lists the directed pairs that showed a lead at a short lag
  and offers them as option (d), with the exact `links` string. On m6: 5 of 30
  pairs.
- `estimate` and `evaluate` take `links` ("A<-B, C<-A": B enters the equation
  of A); the report lists them and the LR counts only them. The session keys a
  fit by (p, q, diagcov, links). Engine: drvarma's `Ladder(links=)`, the same
  as the C's `-links`.

### The covariance parameters carry no t-ratio (drvarma BUG-0008)

- `estimate` lists the innovation covariance parameters (`log(Q[b]/Q[a])`,
  `Q[b,a]`) apart, with no s.e., t or star: they are concentrated out and
  parametrised free of scale, so a t on them tests nothing. The correlations
  are what to read.

### The MA wall: one tolerance for both sides

- `roots_text` marks, and `wall_frequencies` lists, an MA root within 5e-5 of
  the unit circle, as the engines now report it (drvarma `MA_WALL_TOL`).

### `reorder`: the impulse responses under another Cholesky order

- **Nothing is re-estimated.** The reduced form does not depend on the
  order; only the orthogonalisation does.
- **What it shows:** every response in the files' order and in the new one,
  side by side, with the largest change and the sign changes per shock, and
  the innovation correlations that make the order matter.
- With a diagonal covariance it says the order changes nothing.

### IRF and FEVD with bands

`impulse_response` and `variance_decomposition` show 95% Monte-Carlo bands by
default. The bands come from drvarma's `Ladder.irf_fevd_bands`, and each
output says how many draws were rejected. A response whose band covers zero is
not a finding. `bands=False` gives the point estimates only.

### The autonomous lane, in writing

- **The instructions spell it out, as art's do:** the nodes one at a time,
  what to decide at each, "never decide nodes in batch", and what to hand
  over at the end.
- **`record_decision` keeps the whole decision:** `reason`, `evidence`,
  `alternatives` and `decided_by`. A decision without its reason is not
  documented.

### Studying an ill-defined estimation — `study_estimation` (N4b)

- **When.** drvarma reports a fit that stops on the MA invertibility wall as
  a fact (`Fit.ma_boundary`). `estimate` now says so and points to the new
  tool.
- **What the tool shows,** as evidence:
  - the AR and MA inverse roots of the joint model, with modulus and
    period;
  - the pairs that nearly cancel;
  - a **second path**: the same model optimised with Shea's exact
    likelihood;
  - **restarts**: from the stop, a step back towards the start, then
    `Ladder.refit`, repeated while ℓ rises.
- **The menu.** It ends with a menu and no verdict: remove the common
  factor or lower p and q; keep the boundary model knowing it is one; report
  the highest point reached. When the wall root is at frequency 0 or at a
  seasonal frequency, it adds over-differencing as an option, since that is
  the univariate model's decision (art).
- **The motivating case** is drvarma C's bench case c2, where the ridge
  climbs along the wall from ℓ 66.21 to 71.22.
- **Needs drvarma's ladder branch:** `lik`, `refit`, `x_start` and
  `ma_boundary`.

The first version of sima as its own package. Until now sima lived inside
drvarma (`drvarma.mcp_server`) and worked on raw series. From here:

- **The assistant leaves the engine.** The rule is that everything the model
  reads belongs to the assistant, and the engine ships numbers and never
  argues (`art-python/docs/ASSISTANT_LAYER_PROPOSAL.md`). drvarma's old
  server stays there, deprecated, as `sima-legacy`.
- **The entry is the ladder, never raw data.** `load_pre` takes one fue file
  per series (a `.pre` optimum or an `.inp` specification), read by fue's
  parser, and each series keeps its univariate model on the diagonal of the
  VARMA (`drvarma.ladder`). It is also where mtram sends a system whose
  network has a cycle.
- **The protocol, N0–N6:**
  - load;
  - the diagonal gate, which stops the analysis if it fails;
  - cross identification from the residual CCFs of the diagonal system;
  - estimation with the LR against the univariates;
  - the out-of-sample yardstick against the univariates;
  - forecast, IRF and FEVD.
- **Evidence and a menu, not a verdict.** Each decision node returns the
  options with their arguments for and against.
- **The guion** records every node, its evidence and the decision, next to
  the data (`<first>.sima.json`).
- Instructions for the guided and autonomous lanes, and tests of **what it
  says** as well as of the numbers:
  - the pinned LR is the C's (205.982 for the CPI VAR(1));
  - the yardstick is fue's forecasts;
  - a failed gate stops the analysis;
  - the Cholesky order is named an assumption.
