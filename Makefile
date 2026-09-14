PYTHON ?= python3
LATEXMK ?= latexmk
JOBS ?= 4
MOOSE_ENV := agent_environment/skills/setup-moose-conda/scripts/moose_conda_env.sh

.PHONY: build test reacting mandel plastic figures baseline-figures paper provenance validate reproduce

build:
	$(MOOSE_ENV) run -- $(MAKE) -C moose_app -j$(JOBS)
	$(MOOSE_ENV) run -- $(MAKE) -C moose_app app_alias -j1

test: build
	cd moose_app && ../$(MOOSE_ENV) run -- $(PYTHON) \
		../.agent-runtime/moose/python/run_tests --no-color -j$(JOBS)
	$(PYTHON) scripts/record_moose_test_suite.py

reacting: build
	$(MOOSE_ENV) run -- $(PYTHON) validation/scripts/check_reaction_biot_path.py --report validation/reaction_biot_path_verification.json --csv validation/reaction_biot_path.csv
	$(MOOSE_ENV) run -- $(PYTHON) validation/scripts/check_coupled_constitutive.py --report validation/coupled_constitutive_verification.json
	$(MOOSE_ENV) run -- $(PYTHON) validation/scripts/check_reacting_transport.py --report validation/reacting_transport_verification.json
	$(MOOSE_ENV) run -- $(PYTHON) validation/scripts/check_sealed_reaction.py --report validation/sealed_reaction_verification.json --csv validation/sealed_reaction_history.csv
	$(MOOSE_ENV) run -- $(PYTHON) validation/scripts/check_reacting_mms.py --report validation/reacting_mms_verification.json
	$(MOOSE_ENV) run -- $(PYTHON) validation/scripts/check_reacting_mms.py --jacobian --report validation/reacting_full_jacobian.json
	$(MOOSE_ENV) run -- $(PYTHON) validation/scripts/check_reacting_finite_cases.py --report validation/reacting_finite_deformation_verification.json --csv validation/reacting_finite_deformation_history.csv
	$(MOOSE_ENV) run -- $(PYTHON) validation/scripts/check_virtual_moduli.py --report validation/virtual_moduli_verification.json

mandel: build
	$(MOOSE_ENV) run -- $(PYTHON) scripts/reproduce_mandel.py

# Optional regeneration of the preserved inherited constitutive archive.
plastic: build
	$(MOOSE_ENV) run -- $(PYTHON) validation/scripts/check_implicit_poroplastic.py --curate

figures:
	MPLCONFIGDIR=.agent-runtime/matplotlib $(MOOSE_ENV) run -- $(PYTHON) scripts/plot_reacting_results.py
	MPLCONFIGDIR=.agent-runtime/matplotlib $(MOOSE_ENV) run -- $(PYTHON) validation/scripts/plot_lawal_kim_biot.py

baseline-figures:
	MPLCONFIGDIR=.agent-runtime/matplotlib $(MOOSE_ENV) run -- $(PYTHON) scripts/plot_mandel_extended_results.py
	MPLCONFIGDIR=.agent-runtime/matplotlib $(MOOSE_ENV) run -- $(PYTHON) scripts/plot_implicit_poroplastic.py

paper:
	$(LATEXMK) -lualatex -interaction=nonstopmode -halt-on-error \
		-outdir=paper/build paper/main.tex

provenance:
	$(PYTHON) scripts/update_validation_provenance.py

validate:
	$(MOOSE_ENV) run -- $(PYTHON) scripts/validate_repository.py

reproduce:
	bash scripts/reproduce_all.sh
