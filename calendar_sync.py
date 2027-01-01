import datetime
import json
import logging
import os
import threading
import time
from text_to_speech import speak_text

# Stored next to this file, so it works whatever folder Staplr is started from
EVENTS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "events.json")
CHECK_INTERVAL_SECONDS = 5
GRACE_PERIOD = datetime.timedelta(minutes=5)  # Older reminders count as missed
TIME_FORMATS = ("%H:%M", "%I:%M %p", "%I:%M%p", "%I %p", "%I%p")

_file_lock = threading.Lock()


def load_events():
    try:
        with open(EVENTS_FILE, "r", encoding="utf-8") as file:
            return json.load(file)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        # Keep the unreadable file instead of overwriting it on the next save
        backup = EVENTS_FILE + ".corrupt"
        os.replace(EVENTS_FILE, backup)
        logging.error("events.json was unreadable; moved it to %s", backup)
        return []


def save_events(events):
    # Write to a temporary file first so a crash can't leave half a file behind
    temp_file = EVENTS_FILE + ".tmp"
    with open(temp_file, "w", encoding="utf-8") as file:
        json.dump(events, file, indent=4, ensure_ascii=False)
    os.replace(temp_file, EVENTS_FILE)


def parse_time(text):
    """Turns '17:05', '5:05 pm' or '5pm' into a time. Raises ValueError otherwise."""
    cleaned = text.strip().upper().replace(".", "")
    for time_format in TIME_FORMATS:
        try:
            return datetime.datetime.strptime(cleaned, time_format).time()
        except ValueError:
            continue
    raise ValueError(f"'{text}' is not a valid time")


def next_occurrence(event_time, now=None):
    """Returns the next datetime with that time: today, or tomorrow if it has passed."""
    now = now or datetime.datetime.now()
    when = datetime.datetime.combine(now.date(), event_time)
    if when < now.replace(second=0, microsecond=0):
        when += datetime.timedelta(days=1)
    return when


def add_event(date, time_str, duration, description, reminder):
    with _file_lock:
        events = load_events()
        events.append({
            "date": date,
            "time": time_str,
            "duration": duration,
            "description": description,
            "reminder": reminder
        })
        save_events(events)


def take_due_reminders(now=None):
    """Returns messages for reminders due now and marks them so they fire only once."""
    now = now or datetime.datetime.now()
    messages = []

    with _file_lock:
        events = load_events()
        for event in events:
            if not isinstance(event, dict) or not event.get("reminder") or event.get("notified"):
                continue
            try:
                due = datetime.datetime.strptime(f"{event['date']} {event['time']}", "%Y-%m-%d %H:%M")
            except (KeyError, ValueError):
                continue  # One malformed entry must not stop the others
            if due <= now <= due + GRACE_PERIOD:
                event["notified"] = True
                messages.append(f"Reminder: {event.get('description', 'event')} at {event['time']}")
        if messages:
            save_events(events)

    return messages


def check_reminders(on_reminder=print):
    """Runs forever, announcing each reminder when its time comes."""
    while True:
        try:
            for message in take_due_reminders():
                on_reminder(message)
                speak_text(message)
        except Exception:
            logging.exception("Reminder check failed")
        time.sleep(CHECK_INTERVAL_SECONDS)
