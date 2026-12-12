"""A small browser-based language translation tool for the CodeAlpha task."""

from __future__ import annotations

import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlencode, urlsplit
from urllib.request import Request, urlopen

HOST = "127.0.0.1"
PORT = 8000
MAX_TEXT_LENGTH = 5000

LANGUAGES = {
    "auto": "Detect language",
    "ar": "Arabic",
    "bn": "Bengali",
    "zh-CN": "Chinese (Simplified)",
    "nl": "Dutch",
    "en": "English",
    "fr": "French",
    "de": "German",
    "el": "Greek",
    "gu": "Gujarati",
    "hi": "Hindi",
    "id": "Indonesian",
    "it": "Italian",
    "ja": "Japanese",
    "kn": "Kannada",
    "ko": "Korean",
    "ml": "Malayalam",
    "mr": "Marathi",
    "ne": "Nepali",
    "pt": "Portuguese",
    "pa": "Punjabi",
    "ru": "Russian",
    "es": "Spanish",
    "ta": "Tamil",
    "te": "Telugu",
    "th": "Thai",
    "tr": "Turkish",
    "ur": "Urdu",
    "vi": "Vietnamese",
}


def translate_text(text: str, source: str, target: str) -> tuple[str, str]:
    """Translate through Google's public web translation endpoint."""
    params = urlencode({"client": "gtx", "sl": source, "tl": target, "dt": "t", "q": text})
    request = Request(
        f"https://translate.googleapis.com/translate_a/single?{params}",
        headers={"User-Agent": "Mozilla/5.0 CodeAlphaLanguageTool/1.0"},
    )
    with urlopen(request, timeout=20) as response:
        payload = json.loads(response.read().decode("utf-8"))
    translated = "".join(part[0] for part in payload[0] if part and part[0])
    detected = payload[2] if len(payload) > 2 and payload[2] else source
    return translated, detected


class Handler(BaseHTTPRequestHandler):
    def _send_json(self, status: int, data: dict) -> None:
        body = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self) -> None:
        path = urlsplit(self.path).path
        files = {
            "/": ("index.html", "text/html; charset=utf-8"),
            "/index.html": ("index.html", "text/html; charset=utf-8"),
            "/styles.css": ("styles.css", "text/css; charset=utf-8"),
            "/script.js": ("script.js", "text/javascript; charset=utf-8"),
        }
        if path not in files:
            self.send_error(404)
            return
        try:
            filename, content_type = files[path]
            with open(filename, "rb") as page:
                body = page.read()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        except OSError:
            self.send_error(500, "Could not read index.html")

    def do_POST(self) -> None:
        if self.path != "/translate":
            self._send_json(404, {"error": "Endpoint not found."})
            return
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 20000:
                self._send_json(413, {"error": "Request is too large."})
                return
            data = json.loads(self.rfile.read(length).decode("utf-8"))
            text = str(data.get("text", "")).strip()
            source = str(data.get("source", "auto"))
            target = str(data.get("target", "en"))
            if not text:
                self._send_json(400, {"error": "Enter some text to translate."})
                return
            if len(text) > MAX_TEXT_LENGTH:
                self._send_json(400, {"error": f"Please keep text under {MAX_TEXT_LENGTH:,} characters."})
                return
            if source not in LANGUAGES or target not in LANGUAGES or target == "auto":
                self._send_json(400, {"error": "Choose valid source and target languages."})
                return
            if source == target:
                self._send_json(200, {"translatedText": text, "detectedLanguage": source})
                return
            translated, detected = translate_text(text, source, target)
            self._send_json(200, {"translatedText": translated, "detectedLanguage": detected})
        except TimeoutError:
            self._send_json(504, {"error": "The translation service took too long. Please try again."})
        except (OSError, ValueError, json.JSONDecodeError) as error:
            self._send_json(502, {"error": "Could not reach the translation service. Check your internet connection and try again."})
        except Exception:
            self._send_json(502, {"error": "The translation service returned an unexpected response."})

    def log_message(self, _format: str, *_args: object) -> None:
        pass


if __name__ == "__main__":
    print(f"Language Translation Tool is running at http://{HOST}:{PORT}")
    print("Press Ctrl+C to stop the server.")
    ThreadingHTTPServer((HOST, PORT), Handler).serve_forever()

