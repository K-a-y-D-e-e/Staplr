import datetime
import json

import calendar_sync

NOW = datetime.datetime(2027, 1, 1, 12, 0, 30)


def _due(description):
    return {
        "date": "2027-01-01",
        "time": "12:00",
        "duration": "30 mins",
        "description": description,
        "reminder": True,
    }


def _use_events_file(monkeypatch, tmp_path, events):
    events_file = tmp_path / "events.json"
    events_file.write_text(json.dumps(events), encoding="utf-8")
    monkeypatch.setattr(calendar_sync, "EVENTS_FILE", str(events_file))
    return events_file


def test_malformed_non_dict_entry_does_not_stop_other_reminders(monkeypatch, tmp_path):
    events_file = _use_events_file(
        monkeypatch,
        tmp_path,
        [_due("first"), None, "not an event", _due("second")],
    )

    messages = calendar_sync.take_due_reminders(now=NOW)

    assert messages == [
        "Reminder: first at 12:00",
        "Reminder: second at 12:00",
    ]
    saved = json.loads(events_file.read_text(encoding="utf-8"))
    assert saved[0]["notified"] is True
    assert saved[3]["notified"] is True
    # Once saved as notified, they must not fire again on the next check.
    assert calendar_sync.take_due_reminders(now=NOW) == []


def test_due_reminders_fire_only_once(monkeypatch, tmp_path):
    _use_events_file(monkeypatch, tmp_path, [_due("lunch"), _due("standup")])

    assert len(calendar_sync.take_due_reminders(now=NOW)) == 2
    assert calendar_sync.take_due_reminders(now=NOW) == []


def test_malformed_dict_entries_are_already_skipped(monkeypatch, tmp_path):
    _use_events_file(
        monkeypatch,
        tmp_path,
        [
            {"reminder": True},  # missing date/time
            {"date": "bad-date", "time": "12:00", "reminder": True},
            _due("valid"),
        ],
    )

    assert calendar_sync.take_due_reminders(now=NOW) == ["Reminder: valid at 12:00"]
