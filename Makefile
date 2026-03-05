PYTHON ?= python3
PYTHONPATH := src

.PHONY: setup demo test lint clean

setup:
	@$(PYTHON) -c "import sys; assert sys.version_info >= (3, 11), sys.version"
	@mkdir -p artifacts

demo: setup
	@PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m portfolio_proof report --examples examples --out artifacts/report.md
	@printf "\nWrote artifacts/report.md\n"

test: setup
	@PYTHONPATH=$(PYTHONPATH) $(PYTHON) -m unittest -v

lint:
	@$(PYTHON) -m compileall -q src tests scripts
	@$(PYTHON) scripts/lint.py

clean:
	@rm -rf artifacts
	@find . -type d -name "__pycache__" -prune -exec rm -rf {} +

