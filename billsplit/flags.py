"""The ROUND_UP feature flag.

flags.json is re-read on every request, so editing it takes effect on the next
request with no restart or redeploy.

    {"round_up": "off"}      nobody gets the feature (default)
    {"round_up": "preview"}  only requests that carry preview=1
    {"round_up": "on"}       everybody

Anything else (no file, bad JSON, unknown value) means "off".

TEMPORARY: delete this file once the rollout ends. See README, "Removing the flag".
"""
import json
import os
import sys
from pathlib import Path

STATES = ("off", "preview", "on")
DEFAULT_PATH = Path(__file__).with_name("flags.json")


def path():
    return Path(os.environ.get("FLAGS_FILE") or DEFAULT_PATH)


def state():
    try:
        value = json.loads(path().read_text(encoding="utf-8-sig"))["round_up"]
    except FileNotFoundError:
        return "off"
    except Exception as error:  # a broken flag file must never break the app
        print(f"flag_error {type(error).__name__}: {error}", file=sys.stderr, flush=True)
        return "off"
    if value not in STATES:
        print(f"flag_error unknown value {value!r}", file=sys.stderr, flush=True)
        return "off"
    return value


def enabled(preview_requested):
    current = state()
    return current == "on" or (current == "preview" and preview_requested)


def set_state(value):
    """Write the file atomically, so a request never sees half a file."""
    target = path()
    temp = target.with_name(target.name + ".tmp")
    temp.write_text(json.dumps({"round_up": value}) + "\n", encoding="utf-8")
    os.replace(temp, target)


def main(argv):
    if len(argv) == 1 and argv[0] in STATES:
        set_state(argv[0])
    elif argv != ["status"]:
        print("usage: python3 flags.py off|preview|on|status", file=sys.stderr)
        return 2
    print(f"round_up is {state()} (file: {path()})")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
