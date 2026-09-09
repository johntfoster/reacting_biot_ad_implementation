PYTHON ?= python3
LATEXMK ?= latexmk
MOOSE_ENV := agent_environment/skills/setup-moose-conda/scripts/moose_conda_env.sh

.PHONY: build baseline-test baseline-mandel baseline-poroplastic figures paper provenance validate reproduce-baseline

build:
	$(MOOSE_ENV) run -- $(MAKE) -C moose_app -j1

baseline-test: build
	cd moose_app && ../$(MOOSE_ENV) run -- $(PYTHON) \
		../.agent-runtime/moose/python/run_tests --no-color -j1

baseline-mandel: baseline-test
	$(MOOSE_ENV) run -- $(PYTHON) validation/scripts/check_mandel_implicit_biot.py

baseline-poroplastic:
	$(MOOSE_ENV) run -- $(PYTHON) validation/scripts/check_implicit_poroplastic.py --curate

figures:
	MPLCONFIGDIR=.agent-runtime/matplotlib $(MOOSE_ENV) run -- $(PYTHON) scripts/plot_mandel_extended_results.py
	MPLCONFIGDIR=.agent-runtime/matplotlib $(MOOSE_ENV) run -- $(PYTHON) scripts/plot_implicit_poroplastic.py

paper:
	$(LATEXMK) -lualatex -interaction=nonstopmode -halt-on-error \
		-outdir=paper/build paper/main.tex

provenance:
	$(PYTHON) scripts/update_validation_provenance.py

validate:
	$(PYTHON) scripts/validate_repository.py

reproduce-baseline: baseline-test baseline-mandel baseline-poroplastic figures paper provenance validate
