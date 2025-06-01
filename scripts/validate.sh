#!/bin/bash
set -e

echo "Running ruff check..."
ruff check .

echo "Running ruff format check..."
ruff format --check .

echo "Running isort check..."
isort --check-only .

echo "Running mypy..."
mypy .

echo "All checks passed!"
