# Browser Automation & Visual Verification (`agent-browser` / `browser-use`)

Use this workflow when tasks require interacting with live web applications, testing rendered UI, extracting dynamic page data, or visually verifying frontend builds.

## 1. Choose the Right Mode

- **Visual + Interactive Web Workflows (`browser-use` style):**
  Use when navigating live apps, clicking buttons, filling forms, inspecting layout/styling, handling multi-step UI flows, or verifying rendered state visually via screenshots.
  - In Antigravity, delegate visual/interactive live-site workflows to the built-in `browser` subagent.
- **Deterministic DOM / Scripted Checks (`agent-browser` style):**
  Use when you need repeatable checks against local servers or controlled pages: HTTP status codes, DOM selectors, console error checks, viewport responsiveness, and automated regression sweeps.

## 2. Live UI Verification Checklist

When verifying a web app or page after building or editing it:

1. **Server & Load Check:**
   - Confirm the page and all static assets (CSS, JS, images, fonts) return HTTP `200`.
   - Confirm **zero** uncaught page exceptions or console errors.
2. **Visual & Layout Inspection:**
   - Inspect screenshots at desktop and mobile widths.
   - Check text contrast, alignment, overflow/clipping, broken images, and unintended scrollbars.
3. **Interactive Flow Verification:**
   - Exercise real user paths: form submission, validation states, navigation tabs, toggles, modals, and keyboard shortcuts.
   - Verify visible UI updates match backend or client state changes.
4. **Evidence-Based Reporting:**
   - Only report what was directly observed in DOM checks, console output, or screenshots.

## 3. Safety & Boundary Rules

- Never attempt to bypass, solve, or automate CAPTCHAs, anti-bot gates, or payment checkouts—pause and ask the user to complete those steps directly.
- Do not fabricate or guess contents of pages that failed to load or were blocked.
- Avoid touching external production accounts or submitting destructive forms without explicit user confirmation.
