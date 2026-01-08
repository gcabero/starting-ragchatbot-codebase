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
