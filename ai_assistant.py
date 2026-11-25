import json
import logging
import urllib.error
import urllib.request

OLLAMA_URL = "http://127.0.0.1:11434/api/chat"
MODEL = "mistral"
TIMEOUT_SECONDS = 180  # The first answer is slow while the model loads

SYSTEM_PROMPT = (
    "You are Staplr, a friendly desktop productivity assistant. "
    "You help with writing emails, documents, planning, data analysis and "
    "general questions. Keep answers short and write in plain text without "
    "markdown. You cannot set reminders, open files or speak yourself; the app "
    "does that when the user types commands such as "
    "'Remind me of <event> at <HH:MM>', 'Perform EDA on this file', "
    "'Read this file' or 'Speak <text>'. Never claim to have done those things."
)

# Ollama is always local, so ignore any system proxy settings.
_opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))


class AIUnavailableError(Exception):
    """Raised with a user-friendly message when the AI cannot answer."""


def chat_with_mistral(query):
    """Sends the query to the local Ollama server and returns the reply."""
    payload = {
        "model": MODEL,
        "stream": False,
        "messages": [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": query},
        ],
    }
    request = urllib.request.Request(
        OLLAMA_URL,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
    )

    try:
        with _opener.open(request, timeout=TIMEOUT_SECONDS) as response:
            return json.load(response)["message"]["content"].strip()
    except urllib.error.HTTPError as e:  # Must come before URLError (its parent)
        logging.error("Ollama returned HTTP %s: %s", e.code, e.read()[:500])
        if e.code == 404:
            raise AIUnavailableError(
                f"⚠️ The '{MODEL}' model isn't installed. Run: ollama pull {MODEL}"
            ) from e
        raise AIUnavailableError(f"⚠️ Ollama returned an error (HTTP {e.code}).") from e
    except TimeoutError as e:
        raise AIUnavailableError("⚠️ The AI took too long to answer. Please try again.") from e
    except OSError as e:  # URLError, connection refused, connection dropped
        logging.error("Could not reach Ollama: %s", e)
        raise AIUnavailableError(
            "⚠️ AI chat needs Ollama, which isn't running. Install it from "
            f"https://ollama.com/download, run 'ollama pull {MODEL}', and try again. "
            "Everything else in Staplr works without it (press Help)."
        ) from e
    except (ValueError, KeyError, TypeError) as e:
        logging.error("Unexpected reply from Ollama: %s", e)
        raise AIUnavailableError("⚠️ Ollama sent a reply Staplr couldn't understand.") from e
