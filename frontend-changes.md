# Frontend Changes: Dark/Light Theme Toggle

## Summary

Added a theme toggle button that allows users to switch between dark and light themes. The feature includes smooth transitions, persistent theme preference via localStorage, and full accessibility support.

## Files Modified

### 1. `frontend/index.html`

Added a theme toggle button with sun and moon SVG icons positioned in the top-right corner of the page:

```html
<button class="theme-toggle" id="themeToggle" aria-label="Toggle dark/light theme" title="Toggle theme">
    <svg class="sun-icon">...</svg>
    <svg class="moon-icon">...</svg>
</button>
```

**Key features:**
- Accessible with `aria-label` and `title` attributes
- Keyboard navigable
- Uses inline SVG icons for sun (light theme indicator) and moon (dark theme indicator)

### 2. `frontend/style.css`

**New CSS Variables for theming:**
- Added theme-specific variables for source links: `--code-bg`, `--source-bg`, `--source-color`, `--source-border`, `--source-hover-bg`, `--source-hover-color`
- Added light theme variant using `[data-theme="light"]` selector with appropriate colors:
  - Light background: `#f8fafc`
  - Dark text: `#1e293b`
  - Adjusted surface, border, and accent colors for good contrast

**Theme Toggle Button Styling:**
- Fixed position in top-right corner (`top: 1rem; right: 1rem`)
- Circular button (44x44px) with hover and focus states
- Icon switching based on current theme using CSS selectors

**Smooth Transitions:**
- Added `transition` properties to key elements for smooth color changes when toggling themes

### 3. `frontend/script.js`

**New Functions:**
- `initializeTheme()`: Loads saved theme preference from localStorage on page load
- `toggleTheme()`: Switches between dark and light themes, saves preference to localStorage

**Event Listeners:**
- Added click handler for theme toggle button

## How It Works

1. **Default Theme**: Dark theme is the default (no `data-theme` attribute)
2. **Theme Storage**: Theme preference is saved to `localStorage` under the key `'theme'`
3. **Theme Application**: The theme is applied via a `data-theme` attribute on the `<html>` element
4. **Icon Display**: CSS controls which icon is visible based on the current theme
5. **Persistence**: On page load, the saved theme preference is restored

## Accessibility

- Toggle button has proper `aria-label` for screen readers
- Button is keyboard accessible (focusable and activatable via Enter/Space)
- Focus states are visible with a focus ring
- Both themes maintain good color contrast ratios

## Browser Support

- Uses CSS custom properties (variables) - supported in all modern browsers
- Uses `localStorage` for persistence - supported in all modern browsers
- Graceful degradation: defaults to dark theme if localStorage is unavailable

---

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
