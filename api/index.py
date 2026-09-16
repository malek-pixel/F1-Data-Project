"""Vercel entrypoint for the FastAPI app.

`data/f1.db` is a gitignored build artefact. The Vercel build command builds
it before the function is bundled; if it is somehow absent at runtime, it is
rebuilt once into /tmp (the only writable path on Vercel) rather than every
request failing with "Database not found".
"""
from __future__ import annotations

import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT))

from backend.app import db  # noqa: E402

if not db.DB_PATH.exists():
    from backend.etl import build  # noqa: E402

    tmp_db = Path("/tmp/f1.db")
    if not tmp_db.exists():
        report = build.Report()
        rows = build.validate(
            build.load_raw(build.RAW_CSV), build.load_circuit_map(build.CIRCUIT_MAP_CSV), report
        )
        build.load(rows, tmp_db, report)
    db.DB_PATH = tmp_db

from backend.app.main import app  # noqa: E402,F401
