import datetime
import json

import pytest

import calendar_sync
from email_helper import (
    autocomplete_sentence,
    find_template_type,
    suggest_email_template,
)


def test_parse_time_supported_formats():
    assert calendar_sync.parse_time("17:05") == datetime.time(17, 5)
    assert calendar_sync.parse_time("5:05 pm") == datetime.time(17, 5)
    assert calendar_sync.parse_time("5pm") == datetime.time(17, 0)
    assert calendar_sync.parse_time("5:05 p.m.") == datetime.time(17, 5)


def test_parse_time_rejects_invalid_input():
    with pytest.raises(ValueError):
        calendar_sync.parse_time("25:00")
    with pytest.raises(ValueError):
        calendar_sync.parse_time("not a time")


def test_next_occurrence_today_or_tomorrow():
    now = datetime.datetime(2027, 1, 1, 12, 0, 0)
    assert calendar_sync.next_occurrence(datetime.time(13, 0), now=now) == datetime.datetime(
        2027, 1, 1, 13, 0
    )
    assert calendar_sync.next_occurrence(datetime.time(11, 0), now=now) == datetime.datetime(
        2027, 1, 2, 11, 0
    )


def test_take_due_reminders_respects_grace_period_and_non_reminders(monkeypatch, tmp_path):
    now = datetime.datetime(2027, 1, 1, 12, 10, 0)
    events = [
        {"date": "2027-01-01", "time": "12:04", "description": "too old", "reminder": True},
        {"date": "2027-01-01", "time": "12:10", "description": "not a reminder", "reminder": False},
        {"date": "2027-01-01", "time": "12:05", "description": "in window", "reminder": True},
    ]
    events_file = tmp_path / "events.json"
    events_file.write_text(json.dumps(events), encoding="utf-8")
    monkeypatch.setattr(calendar_sync, "EVENTS_FILE", str(events_file))

    assert calendar_sync.take_due_reminders(now=now) == ["Reminder: in window at 12:05"]


def test_add_event_appends_without_dropping_existing(monkeypatch, tmp_path):
    events_file = tmp_path / "events.json"
    events_file.write_text("[]", encoding="utf-8")
    monkeypatch.setattr(calendar_sync, "EVENTS_FILE", str(events_file))

    calendar_sync.add_event("2027-01-01", "15:00", "30 mins", "team meeting", reminder=False)
    saved = json.loads(events_file.read_text(encoding="utf-8"))
    assert saved == [
        {
            "date": "2027-01-01",
            "time": "15:00",
            "duration": "30 mins",
            "description": "team meeting",
            "reminder": False,
        }
    ]


def test_email_templates_and_matching():
    assert suggest_email_template("Leave Request").startswith("Subject: Leave Request")
    assert "Available types:" in suggest_email_template("unknown type")
    assert find_template_type("Write a formal resignation email") == "resignation"
    assert find_template_type("Send a thank-you email") == "thank you"
    assert find_template_type("hello there") is None


def test_autocomplete_sentence():
    assert autocomplete_sentence("Please Find Attached").startswith("Please find attached")
    assert autocomplete_sentence("unlisted phrase").startswith("Could not find")
