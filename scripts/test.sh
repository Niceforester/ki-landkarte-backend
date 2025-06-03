#!/bin/bash
set -e

echo "Running tests..."
python -m pytest
echo "Passed tests."