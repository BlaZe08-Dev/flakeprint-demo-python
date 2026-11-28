# Flakeprint demo: Python + pytest

A small billing module (`billing/`: invoices, tax, coupons, receipt e-mails, revenue reports) with
36 pytest tests. 31 of them are solid. **5 are flaky on purpose**, each with one real-world cause,
so [Flakeprint](https://github.com/raunaksahahere/flakeprint) has something to find.

Every run of the `tests` workflow uploads its JUnit report to Flakeprint
(`raunaksahahere/flakeprint@v0`), which keeps the history on the `flakeprint-data` branch of this
repository. A test is called flaky only when it failed **and** passed on the same commit with the
same settings, so re-running a failed job (or dispatching the workflow again) is what produces
the evidence.

## The flaky tests

Each one is marked `# FLAKY (demo): <cause>` in the code, with its fix in the comment. The fixes
are deliberately **not** applied.

| Test | File | Cause | Fails (local / CI) | Correct fix |
|---|---|---|---|---|
| `test_save15_coupon_on_typical_order` | `tests/test_discounts.py` | **Unseeded random data.** `fake.order()` draws prices/quantities from an unseeded RNG; some orders are under SAVE15's $65 minimum, so no discount applies. | ~25% / 20% | Build the order explicitly (or seed the generator) so it is always above the minimum. |
| `test_finalize_stamps_issue_time` | `tests/test_invoice.py` | **Clock boundary.** The test reads `now()` before `finalize()`, which renders for ~300 ms and then stamps `issued_at` at second precision; when a second ticks over meanwhile, they differ (the same bug as a date check running across midnight). | ~28% / 40% | Inject a clock (or freeze time) and compare against that fixed instant. |
| `test_default_currency_is_dollars` | `tests/test_settings.py` | **Shared module-level state / test order.** `test_euro_settings_format_euros` sets the global `config.settings.currency = "EUR"` and never restores it; pytest-randomly shuffles the order each run. | ~25–33% / 35% | Restore settings after each test (autouse fixture calling `config.reset()`, or `monkeypatch`). |
| `test_receipt_is_sent_after_checkout` | `tests/test_notifier.py` | **Background thread vs a fixed sleep.** The receipt goes out on a worker thread with 10–100 ms of mailer latency; the test sleeps a fixed 80 ms. | ~20% / 35% | Wait for the work: `notifier.flush()` instead of `time.sleep()`. |
| `test_saved_invoice_can_be_read_back` | `tests/test_reports.py` | **Fixture "not ready yet" race.** The `quick_db` fixture sleeps 75 ms instead of waiting for the fake database to finish booting (0–100 ms). | ~28% / 5% | Call `database.wait_ready()` in the fixture, as the `db` fixture in `conftest.py` does. |

"Fails" is measured over 40 local runs and the first 20 recorded CI attempts (10 workflow runs on 2 commits; small samples, so the CI numbers are rough). With all five, about 4 in 5 runs of the suite fail somewhere,
and a different test each time.

## Run it locally

Python 3.12:

```bash
python3 -m venv .venv
. .venv/bin/activate
pip install -r requirements-dev.txt
pytest --junitxml=reports/junit.xml        # run a few times: a different test fails each time
pytest --randomly-seed=last                  # replay the previous run's test order (pytest-randomly)
```

`pyproject.toml` sets `junit_family = "xunit1"` so every `<testcase>` in the report carries
`file="tests/…"`. pytest's default (`xunit2`) leaves it out, and Flakeprint needs the file path to
link a test to its source ("Propose fix").

To see Flakeprint classify the tests on your machine, run the suite 10 times as attempts on one
commit with the [Flakeprint CLI](https://github.com/raunaksahahere/flakeprint/releases) (Node 22+):

```bash
gh release download -R raunaksahahere/flakeprint -p flakeprint.mjs
node flakeprint.mjs stress --runtime local --runs 10 --results 'reports/*.xml' -- sh scripts/stress-tests.sh
```

It reports exactly the five tests above as **confirmed flaky** and nothing else.

## How Flakeprint shows them

- **CI** (`.github/workflows/tests.yml`): runs on push, pull request and manual dispatch. When a
  run fails, **Re-run failed jobs**: the second attempt's job summary lists the tests that flipped.
  On pull requests a sticky comment groups findings as regression / new flake / known flake.
- **Dashboard**: open this repository in the Flakeprint dashboard. The overview counts flaky tests;
  the flaky list shows the five tests with flake rates, timelines, fingerprints and links to the
  failed and passed attempts.
- **Explain** (test page): the recorded facts (attempts, fingerprints, error text), with AI
  hypotheses kept separate. The error texts point straight at each cause, e.g.
  `NotReady: connection refused: database is still starting`.
- **Propose fix** (test page, flaky tests): sends the facts and the test file (found through the
  `file` attribute) to the AI and opens a **draft** PR (or an issue) with the proposed edit. The
  fixes in the table above are what a good proposal looks like.
- **Run stress** (Runs page): dispatches `.github/workflows/stress.yml`, which runs the suite N
  times on Linux, Windows and macOS with `TZ=UTC` and `TZ=Asia/Kolkata` via Flakeprint's reusable
  stress workflow; each leg's job summary lists the flaky and environment-dependent tests. You can
  also start it with `gh workflow run stress.yml -f runs=5`.

## Layout

| Path | What it is |
|---|---|
| `billing/` | The package: `invoice.py`, `tax.py`, `discounts.py`, `money.py`, `config.py`, `notifier.py`, `db.py` (fake database), `reports.py`, `fake.py` (test-data generator), `models.py` |
| `tests/` | pytest suite; shared fixtures in `conftest.py` |
| `scripts/stress-tests.sh` | Test command for stress runs (each run gets a fresh copy, so it sets up its own venv) |
| `.github/workflows/tests.yml` | Tests + Flakeprint (records to `flakeprint-data`) |
| `.github/workflows/stress.yml` | Stress runs, `workflow_dispatch` |
