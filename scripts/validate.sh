#!/bin/bash
set -e

echo "Running ruff check..."
ruff check .

echo "Running ruff format check..."
ruff format --check .

echo "Running mypy check..."
mypy .

echo "Running vulture check ..."
python -m vulture

echo "All checks passed!"
