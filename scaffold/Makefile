# Resume Writer Automation Pipeline Makefile

.PHONY: help lint validate render test clean

SHELL := /bin/bash
PYTHON ?= python3

help: ## Show this help message
	@echo "Resume Writer Automation Pipeline"
	@echo "=================================="
	@echo "Available targets:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-18s\033[0m %s\n", $$1, $$2}'

lint: ## Check Markdown formatting on master resume
	@echo "==> Linting master resume..."
	@$(PYTHON) scripts/validate_resume.py --lint-only master-resume/master-resume.md

validate: ## Run scripts/validate_resume.py against all resumes (master & tailored)
	@echo "==> Validating resumes against ATS and evidence requirements..."
	@$(PYTHON) scripts/validate_resume.py --all

render: ## Render target resume in configured format. Usage: make render TARGET=master-resume/master-resume.md
	@if [ -z "$(TARGET)" ]; then \
		echo "ERROR: TARGET is required. Usage: make render TARGET=path/to/resume.md"; \
		exit 1; \
	fi
	@echo "==> Rendering $(TARGET)..."
	@$(PYTHON) scripts/render_resume.py "$(TARGET)"

test: ## Execute test suite in tests/
	@echo "==> Running test suite..."
	@$(PYTHON) -m unittest discover -s tests -p "test_*.py" -v

clean: ## Clean generated Word (.docx) documents
	@echo "==> Cleaning generated .docx files..."
	@rm -f master-resume/*.docx tailored-resumes/*/*.docx
