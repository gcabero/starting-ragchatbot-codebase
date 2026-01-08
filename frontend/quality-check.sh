#!/bin/bash

# Frontend Code Quality Check Script
# This script runs formatting and linting checks on the frontend code

set -e

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

echo "================================"
echo "Frontend Code Quality Checks"
echo "================================"
echo ""

# Check if node_modules exists
if [ ! -d "node_modules" ]; then
    echo "Installing dependencies..."
    npm install
    echo ""
fi

# Run checks based on argument
case "${1:-check}" in
    check)
        echo "Running format check..."
        npm run format:check
        echo ""
        echo "Running lint check..."
        npm run lint
        echo ""
        echo "All quality checks passed!"
        ;;
    fix)
        echo "Fixing formatting issues..."
        npm run format
        echo ""
        echo "Fixing lint issues..."
        npm run lint:fix
        echo ""
        echo "All fixable issues resolved!"
        ;;
    *)
        echo "Usage: $0 [check|fix]"
        echo "  check - Run quality checks (default)"
        echo "  fix   - Auto-fix formatting and lint issues"
        exit 1
        ;;
esac
