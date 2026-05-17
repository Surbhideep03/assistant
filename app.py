from __future__ import annotations

import json
from datetime import datetime
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


HTML_PAGE = """<!doctype html>
<html lang=\"en\">
<head>
  <meta charset=\"utf-8\" />
  <meta name=\"viewport\" content=\"width=device-width, initial-scale=1\" />
  <title>Assistant Chatbot</title>
  <style>
    :root {
      color-scheme: light;
      font-family: Arial, sans-serif;
    }
    body {
      margin: 0;
      background: #f4f7fb;
      display: flex;
      justify-content: center;
      align-items: center;
      min-height: 100vh;
      padding: 16px;
    }
    .chat {
      width: min(800px, 100%);
      height: min(85vh, 680px);
      background: #fff;
      border-radius: 14px;
      box-shadow: 0 8px 30px rgba(0, 0, 0, 0.08);
      display: flex;
      flex-direction: column;
      overflow: hidden;
    }
    .chat-header {
      padding: 14px 16px;
      background: #2f6fed;
      color: #fff;
      font-size: 1.1rem;
      font-weight: 700;
    }
    .messages {
      flex: 1;
      overflow-y: auto;
      padding: 14px;
      display: flex;
      flex-direction: column;
      gap: 10px;
    }
    .bubble {
      max-width: 80%;
      padding: 10px 12px;
      border-radius: 10px;
      line-height: 1.35;
      word-break: break-word;
    }
    .user { align-self: flex-end; background: #dbe8ff; }
    .assistant { align-self: flex-start; background: #edf2f7; }
    .composer {
      display: flex;
      gap: 8px;
      border-top: 1px solid #e5e7eb;
      padding: 12px;
    }
    .composer input {
      flex: 1;
      padding: 10px;
      border: 1px solid #cbd5e1;
      border-radius: 8px;
      font-size: 1rem;
    }
    .composer button {
      border: 0;
      background: #2f6fed;
      color: white;
      border-radius: 8px;
      padding: 10px 14px;
      cursor: pointer;
      font-weight: 600;
    }
    @media (max-width: 640px) {
      body { padding: 0; }
      .chat {
        height: 100vh;
        max-height: 100vh;
        border-radius: 0;
      }
      .bubble { max-width: 90%; }
    }
  </style>
</head>
<body>
  <main class=\"chat\" aria-label=\"Chatbot container\">
    <header class=\"chat-header\">Assistant Chatbot</header>
    <section id=\"messages\" class=\"messages\"></section>
    <form id=\"form\" class=\"composer\">
      <input id=\"message\" placeholder=\"Ask me anything...\" autocomplete=\"off\" required />
      <button type=\"submit\">Send</button>
    </form>
  </main>
  <script>
    const messages = document.getElementById('messages');
    const form = document.getElementById('form');
    const input = document.getElementById('message');

    function addMessage(text, role) {
      const div = document.createElement('div');
      div.className = `bubble ${role}`;
      div.textContent = text;
      messages.appendChild(div);
      messages.scrollTop = messages.scrollHeight;
    }

    addMessage('Hi! I am your Python assistant. How can I help you today?', 'assistant');

    form.addEventListener('submit', async (event) => {
      event.preventDefault();
      const content = input.value.trim();
      if (!content) return;
      addMessage(content, 'user');
      input.value = '';

      try {
        const response = await fetch('/api/chat', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ message: content })
        });
        const payload = await response.json();
        addMessage(payload.reply || 'Sorry, I could not generate a reply.', 'assistant');
      } catch (error) {
        addMessage('Network error. Please try again.', 'assistant');
      }
    });
  </script>
</body>
</html>
"""


def generate_response(message: str) -> str:
    text = message.strip()
    if not text:
        return "Please type a message so I can help."

    lowered = text.lower()
    if any(word in lowered for word in ("hello", "hi", "hey")):
        return "Hello! 👋 I can help with ideas, summaries, and quick answers."
    if "time" in lowered:
        return f"Current server time is {datetime.now().strftime('%H:%M:%S')}."
    if "help" in lowered:
        return "Try asking for a summary, a plan, or a Python explanation."

    return f"You said: {text}. I am a simple assistant built with Python."


class AssistantHandler(BaseHTTPRequestHandler):
    def do_GET(self) -> None:
        if self.path != "/":
            self.send_error(404, "Not Found")
            return
        body = HTML_PAGE.encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self) -> None:
        if self.path != "/api/chat":
            self.send_error(404, "Not Found")
            return

        try:
            length = int(self.headers.get("Content-Length", "0"))
            payload = self.rfile.read(length).decode("utf-8")
            data = json.loads(payload or "{}")
            message = str(data.get("message", ""))
        except (ValueError, json.JSONDecodeError):
            self.send_error(400, "Bad Request")
            return

        reply = generate_response(message)
        response = json.dumps({"reply": reply}).encode("utf-8")

        self.send_response(200)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(response)))
        self.end_headers()
        self.wfile.write(response)


def run_server(host: str = "0.0.0.0", port: int = 8000) -> None:
    with ThreadingHTTPServer((host, port), AssistantHandler) as server:
        print(f"Assistant chatbot running at http://{host}:{port}")
        server.serve_forever()


if __name__ == "__main__":
    run_server()
