.PHONY: install-reqs test clean

install-reqs: ## Install Python dependencies
	@echo "Installing dependencies..."
	@pip install --upgrade pip
	@if [ -f ../requirements.txt ]; then pip install -r ../requirements.txt; fi
	@echo "Dependencies installed successfully"

test: install-reqs ## Run tests
	@echo "Running tests..."
	@if [ -d tests ]; then \
		pytest tests/ -v; \
	else \
		echo "No tests directory found, skipping tests"; \
	fi

clean: ## Clean build artifacts
	@echo "Cleaning build artifacts..."
	@find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	@find . -type f -name '*.pyc' -delete 2>/dev/null || true
	@find . -type f -name '*.pyo' -delete 2>/dev/null || true
	@rm -rf .pytest_cache 2>/dev/null || true
	@rm -rf ../*.egg-info 2>/dev/null || true
	@rm -rf ../dist ../build 2>/dev/null || true
	@echo "Clean complete"
