.DEFAULT_GOAL := help
.PHONY: help
help:
	@echo "make discovery-json; see .novorama/discovery.json for local targets"

# Novorama Tooling: isolated local operations; existing deploy targets untouched.
.PHONY: discovery-json test-assets-local
discovery-json test-assets-local: SHELL := /bin/sh
discovery-json:
	@cat .novorama/discovery.json
test-assets-local:
	@python3 .novorama/local.py test-assets-local
