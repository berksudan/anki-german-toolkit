set shell := ["bash", "-euo", "pipefail", "-c"]
set positional-arguments

PYTHON_VERSION := "3.14"
VENV_DIR := justfile_directory() / ".venv"

[doc("List all recipes")]
default:
    @just --list

[doc("Create the virtual environment and install the Git hooks")]
setup-repo:
    #!/usr/bin/env bash
    set -euo pipefail
    rm -rf "{{ VENV_DIR }}"
    uv venv "{{ VENV_DIR }}" --python "{{ PYTHON_VERSION }}"
    echo "export PYTHONPATH={{ justfile_directory() }}/" >> "{{ VENV_DIR }}/bin/activate"
    uv sync --locked
    "{{ VENV_DIR }}/bin/prek" install
    echo "Activate the virtual environment: source {{ VENV_DIR }}/bin/activate"

[doc("Show a German word's Duden entry")]
duden word *options:
    @uv run python -m scripts.duden_cli "$@"

[doc("Show English translations of German words (Azure)")]
translate +german_words:
    @uv run --env-file .env python -m scripts.translate_cli "$@"

[doc("Prepare new cards: show-formats, check-drafts")]
cards *arguments:
    @uv run python -m scripts.cards_cli "$@"

[doc("Control the Anki app and work on its deck, see `just anki --help`")]
anki *arguments:
    @uv run --env-file .env python -m scripts.anki_cli "$@"
