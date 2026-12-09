.PHONY: install lint type unit api ui smoke test report grid-up grid-down

PYTEST ?= pytest

install:
	pip install -r requirements-dev.txt

lint:
	ruff check . && ruff format --check .

type:
	mypy demo_app framework tests

unit:
	$(PYTEST) -m unit

api:
	$(PYTEST) -m api

ui:
	$(PYTEST) -m ui -n 4

smoke:
	$(PYTEST) -m smoke -n 4

test:
	$(PYTEST) -n 4 --reruns 1 --alluredir=reports/allure-results --html=reports/report.html --self-contained-html

report:
	allure serve reports/allure-results

grid-up:
	docker compose -f docker-compose.grid.yml up -d

grid-down:
	docker compose -f docker-compose.grid.yml down
