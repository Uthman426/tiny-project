"""A tiny bill splitter. Run: python3 app.py"""
import html
import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

import flags  # FLAG: round_up
import split

PAGE = """<!doctype html>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Bill splitter</title>
<h1>Bill splitter</h1>
<form>
  <label>Total <input name="total" inputmode="decimal" value="{total}" required></label>
  <label>People <input name="people" inputmode="numeric" value="{people}" required></label>
  {hidden}<button>Split</button>
</form>
{result}
"""


def money(cents):
    return f"{cents // 100:,}.{cents % 100:02d}"


def render(total="", people="", round_up=False, hidden=""):
    """Return (status, page). round_up selects the new behaviour."""
    status, result = 200, ""
    if total or people:
        try:
            cents, count = split.parse(total, people)
        except ValueError as error:
            status, result = 400, f"<p role=alert>{html.escape(str(error))}</p>"
        else:
            shares = (split.rounded_shares if round_up else split.exact_shares)(cents, count)
            items = "".join(f"<li>{money(share)}</li>" for share in shares)
            result = f"<ol>{items}</ol>"
            if round_up:
                result += (f"<p>Rounded up. Collected {money(sum(shares))}, "
                           f"{money(sum(shares) - cents)} over the bill.</p>")
    return status, PAGE.format(total=html.escape(total), people=html.escape(people),
                               hidden=hidden, result=result)


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlsplit(self.path)
        query = parse_qs(url.query)
        if url.path == "/health":
            body = "ok\n"
            body = f"ok round_up={flags.state()}\n"  # FLAG: round_up
            return self.reply(200, body, "text/plain")
        if url.path != "/":
            return self.reply(404, "not found\n", "text/plain")

        total = query.get("total", [""])[0]
        people = query.get("people", [""])[0]
        preview = query.get("preview") == ["1"]  # FLAG: round_up
        round_up = flags.enabled(preview)  # FLAG: round_up
        hidden = '<input type="hidden" name="preview" value="1">' if preview else ""  # FLAG: round_up
        try:
            status, body = render(total, people, round_up, hidden)
        except Exception as error:
            print(f"split_error round_up={int(round_up)} {type(error).__name__}: {error}",
                  file=sys.stderr, flush=True)
            return self.reply(500, "something went wrong\n", "text/plain")
        if total or people:
            print(f"split round_up={int(round_up)} status={status}", file=sys.stderr, flush=True)
        self.reply(status, body, "text/html")

    def reply(self, status, body, kind):
        data = body.encode()
        self.send_response(status)
        self.send_header("Content-Type", f"{kind}; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass  # the split / split_error lines are the log; bill amounts stay out of it


if __name__ == "__main__":
    address = (os.environ.get("HOST", "127.0.0.1"), int(os.environ.get("PORT", "8000")))
    print(f"listening on http://{address[0]}:{address[1]}", file=sys.stderr, flush=True)
    ThreadingHTTPServer(address, Handler).serve_forever()
