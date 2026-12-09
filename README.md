# selenium-pytest-framework

A test automation framework built with **Selenium 4** and **pytest**.
It tests a small demo shop website that lives in this repo.

This first version has the demo website (`demo_app/`) and its fast unit tests.
The Selenium framework is added in the next steps.

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
python -m demo_app --port 5000   # open http://127.0.0.1:5000  (user: standard_user / secret123)
pytest -m unit
```
