# Bill splitter

A tiny web app, plus one feature behind a runtime flag: **round each share up to a whole amount**.
Python 3.8+, no dependencies.

```sh
python3 app.py                 # http://127.0.0.1:8000  (HOST and PORT to change)
python3 -m unittest -v         # tests
python3 flags.py status        # off | preview | on | status
```

## The flag

| `flags.json` | Effect |
|---|---|
| missing, broken or unknown value | off (the default) |
| `{"round_up": "off"}` | off |
| `{"round_up": "preview"}` | on only for URLs with `preview=1` |
| `{"round_up": "on"}` | on for everyone |

The file is read on every request. `flags.json` is not committed; `flags.example.json` shows the format.
Set `FLAGS_FILE` to keep it elsewhere. With several servers, each has its own file, so change each one.

See [ROLLOUT.md](ROLLOUT.md) for the rollout and rollback plan.

## Removing the flag (after 7 good days at `on`)

1. In `app.py`, delete every line marked `FLAG: round_up`, except `round_up = flags.enabled(...)`.
2. Still in `app.py`, replace these in order:
   - delete the `round_up = flags.enabled(...)` line;
   - `render(total, people, round_up, hidden)` becomes `render(total, people)`;
   - `split_error round_up={int(round_up)}` and `split round_up={int(round_up)}` lose the `round_up=...` part;
   - in `render`, drop the `round_up` and `hidden` parameters, the `{hidden}` placeholder and `hidden=hidden`,
     update the docstring, always call `split.rounded_shares`, and always show the "Rounded up" line.
3. Delete `flags.py`, `test_flag.py`, `flags.example.json`, any server `flags.json`, `ROLLOUT.md`,
   and `exact_shares` with its test.
4. Run `python3 -m unittest -v`, and check that `grep -rn "flags\|round_up" *.py` finds nothing.
