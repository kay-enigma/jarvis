"""
Daily check-in.

The home page asks these questions on the first open of each day; answers are
saved locally (state.checkins) and feed the dashboard, streaks, and the Garage
self-study.

Editing the questions: just change CHECKIN_QUESTIONS. Each has:
    id        stable key the answer is stored under
    prompt    the question text
    type      number | bool | scale | text   (drives the input the UI shows)
    maps_to   optional metric to also log the answer into (e.g. "weight")
"""

from __future__ import annotations

from datetime import date

from .schema import JarvisState

CHECKIN_QUESTIONS: list[dict] = [
    {"id": "weight", "prompt": "Morning weight (lb)?", "type": "number", "maps_to": "weight"},
    {"id": "protein", "prompt": "Hit your protein target yesterday?", "type": "bool"},
    {"id": "trained", "prompt": "Did you train yesterday?", "type": "bool"},
    {"id": "energy", "prompt": "Energy & focus right now?", "type": "scale"},
    {"id": "sleep", "prompt": "Sleep quality last night?", "type": "scale"},
    # The "lap time" outputs — what the inputs above are studied against.
    {"id": "deep_work", "prompt": "Deep-work hours yesterday?", "type": "number"},
    {"id": "degging", "prompt": "Hours lost to degging yesterday?", "type": "number"},
    {"id": "focus", "prompt": "The one thing that matters today?", "type": "text"},
]


def needs_checkin(state: JarvisState, today: date) -> bool:
    """True on the first open of a day (no check-in logged for `today` yet)."""
    return state.profile.last_checkin_date != today
