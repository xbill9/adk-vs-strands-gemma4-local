# ADK against Strands Agents on Gemma 4, served on a local GPU by llama.cpp

M ?= e2b
MATCH ?= 1
DIR := $(if $(filter 0,$(MATCH)),strands-own-request,strands-adk-request)
EVAL = GEMMA_MODEL=gemma-4-$(M) GEMMA_MATCH_ADK=$(MATCH) python3 eval/run_eval.py

.PHONY: help eval-strands capture report weather summary lint test

help:
	@echo "make eval-strands [M=e4b] [MATCH=0]  the Strands agent at 3 settings into results/strands-adk-request (MATCH=0: strands-own-request)"
	@echo "make capture PORT=8099               log the request bodies an SDK sends (point GEMMA_API at http://127.0.0.1:8099/v1)"
	@echo "make report                          results/RESULTS.md: both Strands variants beside ADK"
	@echo "make weather                         how often E4B calls get_weather, per request shape"
	@echo "make test                            offline tests of the Strands rig (no model, no server)"
	@echo "make summary                         pass counts and failure kinds for every results/*/*.jsonl"
	@echo "The server is the one in either rig (make serve [M=e4b]); ADK results come from adk-hello-world-gemma4-local (make eval-all there)."

eval-strands:
	mkdir -p results/$(DIR) logs/$(DIR)
	GEMMA_RETRY_EMPTY=0 GEMMA_DIFF_TOOL=0 $(EVAL) results/$(DIR)/$(M).jsonl 20 | tee logs/$(DIR)/eval-$(M).out
	GEMMA_RETRY_EMPTY=1 GEMMA_DIFF_TOOL=0 $(EVAL) results/$(DIR)/$(M)-retry.jsonl 20 | tee logs/$(DIR)/eval-$(M)-retry.out
	GEMMA_RETRY_EMPTY=1 GEMMA_DIFF_TOOL=1 $(EVAL) results/$(DIR)/$(M)-retry-difftool.jsonl 20 | tee logs/$(DIR)/eval-$(M)-retry-difftool.out

PORT ?= 8099
capture:
	python3 eval/capture.py logs/cap-$(PORT).jsonl $(PORT)

report:
	cd eval && python3 report.py

weather:
	cd eval && python3 weather.py

summary:
	python3 eval/summary.py

lint:
	ruff check eval strands_rig tests

test:
	python3 -m unittest discover -s tests -v
