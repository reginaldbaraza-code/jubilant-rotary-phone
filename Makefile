.PHONY: test unit api coverage coverage-html

test:
	pytest

unit:
	pytest -m unit

api:
	pytest -m api

coverage:
	pytest --cov=app --cov-report=term-missing

coverage-html:
	pytest --cov=app --cov-report=html --cov-report=term-missing
	@echo "Open htmlcov/index.html in your browser"
