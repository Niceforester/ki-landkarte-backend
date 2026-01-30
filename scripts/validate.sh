#!/bin/bash
set -e

FIX=false

if [[ "$1" == "--fix" ]]; then
  FIX=true
fi

echo "Running ruff check..."
if [ "$FIX" = true ]; then
  ruff check . --fix
else
  ruff check .
fi

echo "Running ruff format..."
if [ "$FIX" = true ]; then
  ruff format .
else
  ruff format --check .
fi

echo "Running mypy check..."
mypy .

echo "Running vulture check..."
python -m vulture

echo "All checks passed!"
