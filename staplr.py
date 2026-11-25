import logging
import re
import sys
import threading
from ai_assistant import AIUnavailableError, chat_with_mistral
from calendar_sync import add_event, check_reminders, next_occurrence, parse_time
from eda_analysis import perform_eda
from email_helper import TEMPLATE_TYPES, autocomplete_sentence, find_template_type, suggest_email_template
from logger import setup_logger
from text_to_speech import speak_text, wait_until_done

EXIT_MESSAGE = "👋 Exiting Staplr."
REMINDER_PATTERN = re.compile(r"remind me (?:of|to|about)\b(.*)", re.IGNORECASE | re.DOTALL)
EVENT_PATTERN = re.compile(r"add event\b(.*)", re.IGNORECASE | re.DOTALL)
SPEAK_PATTERN = re.compile(r"(?:speak|repeat after me)\b[\s:,]*(.*)", re.IGNORECASE | re.DOTALL)
COMPLETE_PATTERN = re.compile(r"(?:auto)?complete\b[\s:,]*(.*)", re.IGNORECASE | re.DOTALL)
EMAIL_PATTERN = re.compile(r"\b(e-?mails?|mail|template)\b", re.IGNORECASE)


# Start reminder checking in a separate thread
def start_reminder_thread(on_reminder=print):
    reminder_thread = threading.Thread(target=check_reminders, args=(on_reminder,), daemon=True)
    reminder_thread.start()


def is_eda_query(query):
    return query.strip().lower().startswith("perform eda")


def choose_csv_file():
    """Opens a file dialog (terminal mode has no window of its own, so hide the blank one)."""
    import tkinter as tk
    from tkinter import filedialog

    root = tk.Tk()
    root.withdraw()
    root.attributes("-topmost", True)
    try:
        return filedialog.askopenfilename(parent=root, filetypes=[("CSV Files", "*.csv")])
    finally:
        root.destroy()


def schedule(text, reminder):
    """Handles '<description> at <time>' for both reminders and events."""
    example = "Remind me of <event> at <HH:MM>" if reminder else "Add event <description> at <HH:MM>"
    description, separator, time_text = text.rpartition(" at ")  # Last " at ", so "Meet at HQ at 10:00" works
    description = description.strip()
    if not separator or not description:
        return f"⚠️ Invalid format. Try: '{example}'"

    try:
        when = next_occurrence(parse_time(time_text))
    except ValueError:
        return f"⚠️ I couldn't understand the time '{time_text.strip()}'. Use something like 17:30 or 5:30 pm."

    time_str = when.strftime("%H:%M")
    add_event(when.strftime("%Y-%m-%d"), time_str, "30 mins", description, reminder=reminder)

    day = "" if when.date() == when.today().date() else " tomorrow"
    if reminder:
        return f"✅ Reminder set for '{description}' at {time_str}{day}."
    return f"✅ Event '{description}' added at {time_str}{day}."


def process_staplr_query(query, csv_path=None):
    """Answers a query. csv_path is the file to analyse, if one was already chosen."""
    query = query.strip()
    if not query:
        return "⚠️ Please type something first."

    try:
        if is_eda_query(query):
            csv_path = csv_path or choose_csv_file()
            return perform_eda(csv_path) if csv_path else "⚠️ No file selected."

        if match := REMINDER_PATTERN.match(query):
            return schedule(match.group(1), reminder=True)

        if match := EVENT_PATTERN.match(query):
            return schedule(match.group(1), reminder=False)

        if match := SPEAK_PATTERN.match(query):
            text_to_speak = match.group(1).strip()
            if not text_to_speak:
                return "⚠️ No text provided to speak."
            speak_text(text_to_speak)
            return f"🎤 Speaking: {text_to_speak}"

        if match := COMPLETE_PATTERN.match(query):
            suggestion = autocomplete_sentence(match.group(1))
            if not suggestion.startswith("Could not find"):
                return suggestion  # Unknown phrases go on to the AI below

        if query.lower() == "exit":
            return EXIT_MESSAGE

        is_email = EMAIL_PATTERN.search(query)
        if is_email and (template_type := find_template_type(query)):
            return f"✉️ Here's a {template_type} template:\n\n{suggest_email_template(template_type)}"

        try:
            return chat_with_mistral(query)
        except AIUnavailableError as e:
            if is_email:
                return f"{e}\n\n✉️ Built-in email templates: {', '.join(TEMPLATE_TYPES)}.\nTry: 'Write a leave request email'."
            return str(e)

    except Exception as e:
        logging.exception("Query failed: %r", query)
        return f"❌ Something went wrong: {e}"


# Main function to run Staplr in terminal mode
def main():
    setup_logger()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(errors="replace")  # Older consoles can't print emoji
    start_reminder_thread()

    while True:
        try:
            user_input = input("Ask Staplr: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        response = process_staplr_query(user_input)
        print(response)

        if response == EXIT_MESSAGE:
            break

    wait_until_done()


if __name__ == "__main__":
    main()
