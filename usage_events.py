"""Counts app usage in Google Analytics 4, so the numbers survive app restarts.

Each event carries only its name and the app's name: no URLs, brands, inputs or visitor details.
It does nothing until GA4_MEASUREMENT_ID and GA4_API_SECRET are added to the app's secrets,
and a failed send never affects the app.
"""
import threading
import uuid

import requests
import streamlit as st

GA4_ENDPOINT = "https://www.google-analytics.com/mp/collect"


def _settings():
    try:
        return st.secrets.get("GA4_MEASUREMENT_ID", ""), st.secrets.get("GA4_API_SECRET", "")
    except FileNotFoundError:
        return "", ""


def _visit_id():
    """A random ID for this browser session, so GA4 can count visitors without knowing who they are."""
    if "ga4_client_id" not in st.session_state:
        st.session_state.ga4_client_id = str(uuid.uuid4())
    return st.session_state.ga4_client_id


def track(event_name, app_name):
    """Sends one event, such as 'cro_audit_run', to GA4 in the background."""
    measurement_id, api_secret = _settings()
    if not measurement_id or not api_secret:
        return
    payload = {
        "client_id": _visit_id(),
        "events": [{"name": event_name, "params": {"app_name": app_name, "engagement_time_msec": 1}}],
    }

    def send():
        try:
            requests.post(
                GA4_ENDPOINT,
                params={"measurement_id": measurement_id, "api_secret": api_secret},
                json=payload,
                timeout=5,
            )
        except requests.RequestException:
            pass

    threading.Thread(target=send, daemon=True).start()
