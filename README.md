# selenium-pytest-framework

[![CI](https://github.com/sagarkhalasi-tech/selenium-pytest-framework/actions/workflows/ci.yml/badge.svg)](https://github.com/sagarkhalasi-tech/selenium-pytest-framework/actions/workflows/ci.yml)

A complete test automation framework built with **Selenium 4** and **pytest**.

It tests a small **demo shop website that lives inside this repo**, so you do not need internet or any outside site.
The tests start the website by themselves, run in a browser, and then stop it.

**What you get**

- Selenium 4 with Selenium Manager (no manual driver download)
- Chrome and Firefox, headless by default (`--browser chrome|firefox`)
- Page Object Model + reusable component objects (navbar, data table)
- Explicit waits only (no `time.sleep`)
- pytest fixtures for the app server, browser, test data and logged-in user
- Markers: `smoke`, `regression`, `api`, `ui`, `unit`
- Data-driven tests from JSON and CSV files
- Parallel runs (`pytest-xdist`), retries for flaky tests (`pytest-rerunfailures`)
- Screenshot on every failure, attached to the reports
- Allure and pytest-html reports, uploaded as CI artifacts
- API tests with `requests`
- Settings by environment (`local`, `ci`, `grid`) and `TEST_*` variables
- Optional Selenium Grid with Docker
- GitHub Actions: lint (ruff), type check (mypy), unit, API, and UI tests on Chrome and Firefox

**Test count:** 134 tests = 23 unit + 33 API + 78 UI.

---

## Quickstart

You need Python 3.10+ and Chrome (or Firefox).

```bash
git clone https://github.com/sagarkhalasi-tech/selenium-pytest-framework.git
cd selenium-pytest-framework
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt

pytest -m smoke -n 4               # fast check, 4 browsers at the same time
pytest                             # everything
```

More commands:

| What you want                        | Command                                                        |
| ------------------------------------ | -------------------------------------------------------------- |
| Only API tests (no browser)          | `pytest -m api`                                                |
| Only UI tests on Firefox             | `pytest -m ui --browser firefox`                               |
| Watch the browser                    | `pytest -m smoke --headed`                                     |
| Run in parallel                      | `pytest -n 4`                                                  |
| Retry failed tests once              | `pytest --reruns 1`                                            |
| Make Allure + HTML reports           | `pytest --alluredir=reports/allure-results --html=reports/report.html --self-contained-html` |
| Open the Allure report               | `allure serve reports/allure-results`                          |
| One environment                      | `pytest --env ci`  or  `TEST_ENV=ci pytest`                    |
| Test an already running site         | `pytest --base-url http://localhost:8000`                      |
| Look at the demo site yourself       | `python -m demo_app --port 5000`                               |

Demo users: `standard_user / secret123`, `admin / admin123`, `locked_user / secret123` (locked).

---

## The demo website

| Page / API          | What it is for                                                         |
| ------------------- | ---------------------------------------------------------------------- |
| `/login`            | Login form with error messages                                         |
| `/dashboard`        | Welcome text and stats                                                 |
| `/products`         | Table with sorting, category filter and search                         |
| `/cart`             | Change quantity, remove items, totals with tax                         |
| `/checkout`         | Form validation, select box, order confirmation                        |
| `/upload`           | File upload (.txt, .csv, .json only)                                   |
| `/alerts`           | JavaScript alert, confirm and prompt                                   |
| `/frames`           | An iframe with its own input and button                                |
| `/dynamic`          | Element that appears after a delay (explicit waits)                    |
| `/windows`          | Link that opens a new browser tab                                      |
| `/api/...`          | JSON API: health, products, login, me, orders                          |

---

## Diagram 1: Framework architecture

Tests only talk to page objects. Page objects use the wait helpers. Nothing in a test calls Selenium directly.

```mermaid
flowchart TD
    T["Tests<br/>tests/ui, tests/api, tests/unit"] --> F["Fixtures<br/>tests/conftest.py"]
    T --> P["Page Objects<br/>framework/pages"]
    P --> C["Components<br/>navbar, data table"]
    P --> W["Wait helpers<br/>framework/waits.py"]
    C --> W
    W --> S["Selenium 4 WebDriver"]
    F --> DF["Driver factory<br/>Chrome / Firefox / Grid"]
    DF --> S
    F --> CFG["Config<br/>config/environments.json + TEST_* variables"]
    F --> SRV["App server<br/>framework/server.py"]
    F --> D["Test data<br/>tests/data/*.json, *.csv"]
    S --> B["Browser"]
    B --> APP["Demo shop<br/>demo_app (Flask)"]
    SRV --> APP
    T --> API["requests client"]
    API --> APP
```

## Diagram 2: Fixture and test flow

What happens when you run `pytest`. The app server starts once. Every test gets a new browser.

```mermaid
sequenceDiagram
    participant PT as pytest
    participant S as settings (session)
    participant A as app_server (session)
    participant D as driver (per test)
    participant L as dashboard (per test)
    participant T as Test
    PT->>S: read options and config
    PT->>A: start demo app on a free port
    loop every test
        PT->>A: reset app state (orders, tokens)
        PT->>D: open a new browser
        D->>L: log in as standard_user
        L->>T: give the logged-in page
        T-->>PT: pass or fail
        alt test failed
            PT->>PT: save screenshot, attach to Allure and HTML
        end
        PT->>D: close the browser
    end
    PT->>A: stop the app
```

With `pytest-xdist` (`-n 4`) every worker has its own app server and its own port, so tests never share data.

## Diagram 3: CI flow

```mermaid
flowchart LR
    PR["Push or Pull Request"] --> L["lint-and-unit<br/>ruff, mypy, unit tests"]
    L --> API["api-tests<br/>no browser"]
    L --> UC["ui-tests: Chrome<br/>2 workers, 1 rerun"]
    L --> UF["ui-tests: Firefox<br/>2 workers, 1 rerun"]
    API --> R1["Artifacts:<br/>HTML + Allure results"]
    UC --> R2["Artifacts:<br/>HTML, Allure report,<br/>screenshots"]
    UF --> R3["Artifacts:<br/>HTML, Allure report,<br/>screenshots"]
```

---

## Folder structure

```text
selenium-pytest-framework/
├── demo_app/                 # the website we test (Flask)
│   ├── app.py                #   pages and JSON API
│   ├── data.py               #   users and products
│   └── templates/, static/
├── framework/                # the reusable framework code
│   ├── config.py             #   settings by environment
│   ├── driver_factory.py     #   Chrome / Firefox / Grid
│   ├── waits.py              #   explicit wait helpers
│   ├── server.py             #   starts the demo app for tests
│   ├── data_loader.py        #   JSON / CSV -> pytest params
│   ├── components/           #   navbar, data table
│   └── pages/                #   one page object per page
├── tests/
│   ├── conftest.py           #   fixtures, options, screenshot hook
│   ├── ui/                   #   browser tests
│   ├── api/                  #   requests tests
│   ├── unit/                 #   fast tests (no browser)
│   └── data/                 #   test data (JSON, CSV)
├── config/environments.json  # local, ci, grid
├── docker-compose.grid.yml   # optional Selenium Grid
├── .github/workflows/ci.yml  # pipeline
├── Makefile                  # short commands
├── pyproject.toml            # pytest, ruff, mypy settings
└── requirements*.txt
```

---

## How it works (simple)

**Page Object Model.** Each page has one class. It holds the locators and the actions. The test only says *what* to do:

```python
def test_valid_login_opens_dashboard(login_page, standard_user):
    dashboard = login_page.login_as(standard_user["username"], standard_user["password"])
    assert dashboard.welcome_text == "Welcome, Standard User"
```

**Explicit waits.** `framework/waits.py` has helpers like `wait_for_visible`, `wait_for_alert` and `wait_until`.
`expect_page_reload` waits until the old page is really gone after a click, which stops many flaky tests.

**Data-driven tests.** Put cases in `tests/data/*.json` or `*.csv` and load them with `json_params(...)` or `csv_params(...)`.
Each row becomes one test with a clear name, for example `test_invalid_login_shows_error[wrong_password]`.

**Markers.**

- `smoke`: the main flows, fast
- `regression`: full coverage
- `api` / `ui` / `unit`: added by folder automatically

**Screenshot on failure.** When a UI test fails, a `.png` is saved in `reports/screenshots/` and attached to Allure and the HTML report.

**Config.** Order of priority (last wins): `config/environments.json` → `TEST_*` variables → pytest options such as `--browser`.

| Variable            | Meaning                                  |
| ------------------- | ---------------------------------------- |
| `TEST_ENV`          | `local`, `ci` or `grid`                  |
| `TEST_BROWSER`      | `chrome` or `firefox`                    |
| `TEST_HEADLESS`     | `true` or `false`                        |
| `TEST_TIMEOUT`      | seconds for explicit waits               |
| `TEST_BASE_URL`     | test an existing site                    |
| `TEST_GRID_URL`     | run on a Selenium Grid                   |

## Optional: Selenium Grid with Docker

```bash
docker compose -f docker-compose.grid.yml up -d
TEST_ENV=grid pytest -m ui -n 4 --browser chrome     # or firefox
docker compose -f docker-compose.grid.yml down
```

The tests start the demo app on your computer. The browsers in Docker reach it with the name `host.docker.internal`.

## Quality checks

```bash
ruff check . && ruff format --check .      # lint
mypy demo_app framework tests              # types (light settings)
```

## Add a new test in 3 steps

1. Add a page object in `framework/pages/` (locators + actions).
2. Add a fixture for it in `tests/conftest.py`.
3. Write the test in `tests/ui/` and add a marker (`smoke` or `regression`).
