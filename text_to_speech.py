import logging
import queue
import re
import sys
import threading

# All speech happens on one background thread, so callers never block and two
# utterances can never collide ("run loop already started").
_queue = queue.Queue()
_worker_lock = threading.Lock()
_worker = None
_generation = 0  # Bumped by stop_speaking(); older queued text is then skipped


def _split_text(text, max_length=100):
    """Splits text into short pieces so that speech can be stopped part-way."""
    pieces, current = [], ""
    for sentence in re.split(r"(?<=[.!?])\s+|\n+", text):
        sentence = sentence.strip()
        if not sentence:
            continue
        if current and len(current) + len(sentence) > max_length:
            pieces.append(current)
            current = sentence
        else:
            current = f"{current} {sentence}".strip()
    if current:
        pieces.append(current)
    return pieces


def _speak_now(text):
    # A new engine each time: on Windows a reused pyttsx3 engine speaks only
    # once and silently ignores every later call.
    from pyttsx3.engine import Engine

    engine = Engine()
    engine.say(text)
    engine.runAndWait()


def _run_worker():
    if sys.platform == "win32":
        import comtypes
        comtypes.CoInitialize()  # Windows speech needs this once per thread

    while True:
        generation, text = _queue.get()
        try:
            if generation == _generation:
                _speak_now(text)
        except Exception:
            logging.exception("Text-to-speech failed")
        finally:
            _queue.task_done()


def speak_text(text):
    """Queues the text to be spoken and returns immediately."""
    global _worker
    with _worker_lock:
        if _worker is None or not _worker.is_alive():
            _worker = threading.Thread(target=_run_worker, daemon=True)
            _worker.start()
    for piece in _split_text(text):
        _queue.put((_generation, piece))


def stop_speaking():
    """Stops after the sentence currently being spoken."""
    global _generation
    _generation += 1


def wait_until_done():
    """Blocks until everything queued has been spoken."""
    _queue.join()


if __name__ == "__main__":
    speak_text("This is a test for text-to-speech.")
    wait_until_done()
