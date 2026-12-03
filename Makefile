
# ------------------------------------------------------------------------- VARIABLES

NAME := src
RUN = uv run python -m $(NAME)
MYPY = python3 -m mypy src --warn-return-any --warn-unused-ignores --ignore-missing-imports \
--disallow-untyped-def --check-untyped-defs
FLAKE8 = flake8 src
PY_C = find $(NAME) -type d -name "__pycache__" -exec $(RM) {} +
CLEAN_F = find . -type f -name
CLEAN_D = find . -type d -name
RM = rm -rf
TEST = --functions_definition ./data/input_tests/functions_definition.json --intput ./data/input_tests/function_calling_tests.json \
--output ./data/output/function_calling_results.json

# ------------------------------------------------------------------------- COLOURS

GREEN := \\033[1;32m
GREENSB := \\033[1;92m
ORANGE := \\033[1;2;91m
RED:= \\033[1;31m
WHITE := \\033[1;97m
WHITE_TI :=  \\033[1;3;97m
WHITE_I :=  \\033[3;3;97m
RESET := \033[0m
HELPMENU := \033[1;96m%-15s\033[0;3;97m %s$(RESET)\n
HEAD_MENU := \033[1;94m%21s$(RESET)\n
PINK_TI = \\033[1;3;93m

# ------------------------------------------------------------------------- DEFAULT TARGETS

run: ## Executes program with default arguments. 
	@echo "$(WHITE)To run program with customized paths:$(RESET)"
	@echo "$(WHITE_I)Flags can be used individually.\n$(RESET)"
	@echo "	make run $(ORANGE)'--functions_definition path/to/file --input path/to/file" \
		"--output path/to/file'$(RESET)\n"
	@chmod +x ./header_script.sh
	@./header_script.sh || true

# run_test: ## Executes program with test files
# 	$(RUN) $(TEST) || true


install:  ## Installs all project dependencies specified in 'pyproject.toml'.
	uv sync

lint: ## Executes flake8 and mypy commands.
	@echo "\033[1;97mMypy: $(WHITE)Checking files on type annotations... $(RESET)"
	@$(MYPY) || true
	@echo "\n\033[1;97mFlake8: $(WHITE)Checking files on style guide... $(RESET)"
	@$(FLAKE8)
	@echo "$(GREEN)Success: no issues found in source files$(RESET)"

# ||true -. tells make file to ignore non-zero exit codes

lint-strict: ## Executes flake8 and mypy-strict commands.
	@echo "\033[1;97mMypy: $(WHITE)Checking files on type annotations... $(RESET)"
	@$(MYPY) --strict || true
	@echo "\n\033[1;97mFlake8: $(WHITE)Checking files on style guide... $(RESET)"
	@$(FLAKE8) || true
	@echo "$(GREEN)Success: no issues found in source files$(RESET)"
# ||true -. tells make file to ignore non-zero exit codes

debug: ## Runs main script in debug mode (dbg).
	@echo "$(WHITE)Running 'CallMeMaybe' in debug mode (pdb).$(RESET)\n"
	@echo "$(WHITE)Insert:\n\
	\n$(PINK_TI)'import pdb; pdb.set_trace()' $(WHITE)or $(PINK_TI)'breakpoint()'\n\
	\n$(WHITE)at the location you want to break into the debugger.\n\
	\nEnter $(WHITE_TI)'c' $(WHITE)to continue stepping through the code.\n\
	Enter $(WHITE_TI)'ctrl + D'$(WHITE) to exit the debugger.\n$(RESET)"
	@uv run python -m pdb -m src

clean: ## Removes temporary files or caches.
	@$(CLEAN_F) "*.pyc" -delete
	@echo "$(WHITE_TI)\n'.pyc' $(WHITE)files deleted.$(RESET)"
	@$(PY_C)
	@echo "$(WHITE_TI)'__pycache__' $(WHITE)directories deleted.$(RESET)"
	@$(CLEAN_D) ".mypy_cache" -exec $(RM) {} +
	@echo "$(WHITE_TI)'.mypy_cache' $(WHITE)directores deleted.$(RESET)\n"
# ------------------------------------------------------------------------- ADDITIONAL TARGETS

init: ## Installs uv tool.
	@uv init

ve: ## Creates Virtual Environment (venv).
	@uv venv
	@echo "$(GREEN)Virtual Environment successfully created.$(RESET)"

help: ## Displays target menu.
	@printf "\n$(HEAD_MENU)\n" "Available commands:"
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | sort | awk 'BEGIN {FS = ":.*?## "}; \
	{printf "  $(HELPMENU)", $$1, $$2}'
	@printf "\n"


.PHONY: run install lint lint-strict debug clean init ve help 
# treats these names only as rules and wont work with files with
# same name, IF they exist