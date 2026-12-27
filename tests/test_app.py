"""Smoke test: every page renders without raising."""
from pathlib import Path

from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")
PAGES = ["overview", "case_file", "network", "evaluation", "assistant", "audit_trail"]


def test_app_starts():
    app = AppTest.from_file(APP, default_timeout=120).run()
    assert not app.exception


def test_every_page_renders():
    for page in PAGES:
        script = f"""
import runpy, streamlit as st
ns = runpy.run_path({APP!r}, run_name="page_test")
st.session_state.data = ns["sidebar"]()
ns[{page!r}]()
"""
        app = AppTest.from_string(script, default_timeout=120).run()
        assert not app.exception, (page, app.exception)
