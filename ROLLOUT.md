# Rollout plan: round each share up (`round_up`)

**Fill in before stage 1.** Log in: `ssh ________` · App folder: `________` · Port: `8000`

## EMERGENCY: turn it off

On the server, in the app folder:

```sh
python3 flags.py off
curl -s http://127.0.0.1:8000/health      # must print: ok round_up=off
```

No restart or deploy. It applies from the next request. **You never need permission to do this.**

| Problem | Do this |
|---|---|
| Don't know the folder | `ls -l /proc/$(pgrep -f 'app\.py')/cwd` (Linux) |
| `flags.py` fails | `echo '{"round_up": "off"}' > flags.json` |
| Health still says `preview` or `on` | The app reads a different file: run `tr '\0' '\n' < /proc/$(pgrep -f 'app\.py')/environ \| grep FLAGS_FILE`, then write the line above to that path |
| Still broken with the flag off | The flag is not the cause. Restart or roll back the app as a normal incident |

Users with a result already on screen keep it until they press Split again.

## Who sees it, and when

| Stage | Command | Who | Stay at least | Go on if |
|---|---|---|---|---|
| 0 | (default) | Nobody | 1 day | Health says `off`; splits work |
| 1 | `python3 flags.py preview` | The team, using `/?preview=1` | 2 working days | Checks below pass; 3+ teammates tried it |
| 2 | `python3 flags.py on` | Everybody | 7 days | No rollback trigger; then remove the flag |

Start stages on a weekday morning. `preview=1` is **not** access control: anyone who knows it can use it.

## What to watch

At 15 minutes, 1 hour, then daily. These assume the app's output goes to `app.log`
(`python3 app.py >> app.log 2>&1`).

```sh
grep -c '^split_error' app.log                 # crashes: expect 0
grep -c '^flag_error' app.log                  # bad flag file: expect 0
grep -c 'round_up=1 status=200' app.log        # feature is being used
grep -c 'round_up=1 status=400' app.log        # rejected input, feature on
grep -c 'round_up=0 status=400' app.log        # rejected input, feature off
grep -c 'round_up=0 status=200' app.log        # accepted input, feature off
```

Manual check, total `100`, people `3`: with the feature, three shares of `34.00` and `2.00 over`.
Without it, `33.34`, `33.33`, `33.33`.

## Turn it off if any of these happens

- Any `split_error` line with `round_up=1`.
- Any share that is wrong, or a total collected below the bill.
- A user says they paid more than they expected because they did not notice the rounding.
- Status 400 as a share of `round_up=1` requests is clearly higher than for `round_up=0`.
- You are unsure. Turning it off costs nothing and loses no data.

Afterwards, note the time, the command you ran and the log lines, and tell the team.
