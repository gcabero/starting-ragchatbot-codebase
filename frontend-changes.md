# Frontend Code Quality Tools

This document describes the code quality tools added to the frontend development workflow.

## Overview

Added **Prettier** for automatic code formatting and **ESLint** for JavaScript linting to ensure consistent code style and catch potential issues.

## Files Added

### `frontend/package.json`
NPM package configuration with:
- **Prettier** (v3.2.5) - Code formatter for JS, CSS, HTML
- **ESLint** (v8.57.0) - JavaScript linter
- **eslint-config-prettier** (v9.1.0) - Disables ESLint rules that conflict with Prettier

### `frontend/.prettierrc`
Prettier configuration:
- 4-space indentation
- Single quotes for strings
- Semicolons required
- Trailing commas in ES5 contexts
- 100 character line width

### `frontend/.prettierignore`
Files excluded from Prettier formatting (node_modules, dist, build, minified files).

### `frontend/.eslintrc.json`
ESLint configuration:
- Browser environment with ES2021 features
- Extends `eslint:recommended` and `prettier` configs
- Declares `marked` as a global (external markdown library)
- Rules enforced:
  - `prefer-const` and `no-var` for modern variable declarations
  - `eqeqeq` for strict equality
  - `curly` for multi-line blocks
  - No trailing spaces or excessive empty lines

### `frontend/.eslintignore`
Files excluded from ESLint (node_modules, dist, build, minified files).

### `frontend/quality-check.sh`
Convenience script for running quality checks:
```bash
# Run checks (default)
./quality-check.sh check

# Auto-fix issues
./quality-check.sh fix
```

## NPM Scripts

From the `frontend/` directory:

| Command | Description |
|---------|-------------|
| `npm run format` | Format all files with Prettier |
| `npm run format:check` | Check formatting without modifying files |
| `npm run lint` | Run ESLint on all JavaScript files |
| `npm run lint:fix` | Run ESLint and auto-fix issues |
| `npm run quality` | Run both format check and lint |
| `npm run quality:fix` | Fix both formatting and lint issues |

## Getting Started

1. Navigate to the frontend directory:
   ```bash
   cd frontend
   ```

2. Install dependencies:
   ```bash
   npm install
   ```

3. Run quality checks:
   ```bash
   npm run quality
   ```

4. Or use the convenience script:
   ```bash
   ./quality-check.sh
   ```

## Integration Recommendations

- Run `npm run quality` before committing changes
- Consider adding a pre-commit hook to automate quality checks
- IDE plugins for Prettier and ESLint can provide real-time feedback
