"""Launch the existing frontend and FastAPI backend as one website.

Usage:
    python run_website.py
    python run_website.py --host 0.0.0.0 --port 8000

No changes are made to the existing frontend or backend source files.
"""

from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
BACKEND = ROOT / "backend"
FRONTEND = ROOT / "frontend"

# The existing backend imports itsm as a top-level package.
sys.path.insert(0, str(BACKEND))
# A predictable database location, regardless of the launching directory.
os.environ.setdefault("ITSM_DB", str(ROOT / "data" / "itsm.db"))

from fastapi.responses import RedirectResponse  # noqa: E402
from fastapi.staticfiles import StaticFiles  # noqa: E402
from api.main import app  # noqa: E402

# Replace only the backend's JSON health route at '/' with the login page.
# Every existing /api/... endpoint remains unchanged.
app.router.routes[:] = [
    route for route in app.router.routes
    if not (getattr(route, "path", None) == "/" and "GET" in getattr(route, "methods", set()))
]


@app.get("/", include_in_schema=False)
def website_home():
    return RedirectResponse(url="/index.html")


# Mount LAST, so existing API routes take precedence over static files.
app.mount("/", StaticFiles(directory=str(FRONTEND), html=True), name="frontend")


def main() -> None:
    parser = argparse.ArgumentParser(description="Run the combined I-ITSM website")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8000)
    args = parser.parse_args()

    import uvicorn

    print(f"\nI-ITSM website: http://localhost:{args.port}/")
    print(f"API documentation: http://localhost:{args.port}/docs")
    print("Sample login: ravi@corp.in / Passw0rd!\n")
    uvicorn.run(app, host=args.host, port=args.port)


if __name__ == "__main__":
    main()
