"""Tie-Out entry point: `streamlit run app/main.py`."""

import sys
from pathlib import Path

APP_DIR = Path(__file__).resolve().parent
# Hosts such as Streamlit Community Cloud install requirements.txt but not this
# package, so the repository root must be importable for `import tieout`.
for path in (APP_DIR.parent, APP_DIR):
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))


def _forget_stale_modules() -> None:
    """Drop the app's imported modules when any source file changed.

    Streamlit keeps imported modules between runs, and a host that updates the files of a
    running app (Streamlit Community Cloud after a push) can be left running the old
    ``components`` code under the new pages, which fails on the first new import.
    """
    roots = (APP_DIR, APP_DIR.parent / "tieout")
    stamp = max(p.stat().st_mtime_ns for root in roots for p in root.rglob("*.py"))
    if getattr(sys, "_tieout_source_stamp", None) != stamp:
        for name in [m for m in sys.modules if m.split(".")[0] in ("components", "tieout")]:
            if name == "components" or name.startswith(("components.", "tieout.views")):
                del sys.modules[name]
        sys._tieout_source_stamp = stamp  # type: ignore[attr-defined]


_forget_stale_modules()

import streamlit as st  # noqa: E402
from components.header import render_header  # noqa: E402
from components.style import inject_style  # noqa: E402

PAGES = [
    ("Overview", "overview"),
    ("Data", "data"),
    ("Matching", "matching"),
    ("Savings", "synergies"),
    ("Risk & roadmap", "risk_roadmap"),
    ("Assumptions", "assumptions"),
    ("Export", "export"),
    ("Method & limits", "method_limits"),
]

st.set_page_config(page_title="Tie-Out", layout="wide", initial_sidebar_state="collapsed")

pages = [
    st.Page(str(APP_DIR / "screens" / f"{module}.py"), title=title, url_path=module, default=i == 0)
    for i, (title, module) in enumerate(PAGES)
]
current = st.navigation(pages, position="top")
inject_style()
if current.title != "Overview":  # the Overview shows its headline first, then the controls
    render_header()
current.run()
