# I-ITSM minimalist UI refresh

The website's appearance has been refreshed in `frontend/css/style.css` **only**. No HTML, JavaScript, backend, integrations, API routes, forms, or business logic were changed.

## What's new

- **Less clutter:** white navigation instead of role-specific saturated bars, quieter neutral cards, soft borders instead of heavy outlines, and restrained priority/SLA badges.
- **More whitespace:** 1120px aligned page grid, 52px page top margin, 24–30px card padding, more separation between actions, notes, and forms.
- **Two-font hierarchy:** DM Sans for headings and navigation wordmark; Inter for body and controls, with local system fallbacks when offline.
- **One accent:** indigo-blue (#4c5de5) for interactive elements and focus rings; whites, warm grays and slate for everything else. Priority levels remain distinguishable through text and tone.
- **Responsive layouts:** navigation wraps cleanly, 5-filter search collapses to 3/2/1 columns, admin strategy cards stack, and login adapts to narrow screens.
- **Accessibility:** visible keyboard focus, high-contrast primary buttons, substantial touch targets, and reduced-motion support.

## How to run

From `OOP-Project-main` run:

```shell
python -m pip install -r backend/requirements.txt
python run_website.py
```

Visit http://localhost:8000/ and log in as normal. The website behavior is identical to the original project. Google Fonts are optional; if they're blocked or offline, Segoe UI/Arial are used automatically.

## Testing

Run `cd backend && python -m pytest -q`. Also check each portal in a browser, especially login, employee report, technician queue, admin search and admin strategy controls.

## Change boundary

Modified: `frontend/css/style.css` only. New file: `UI_REFRESH_NOTES.md`. All original HTML and application files are untouched.
