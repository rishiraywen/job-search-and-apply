# Tracker

The tracker is `tracker.csv` in the private folder. It opens in Excel or Google Sheets. `scripts/tracker.py` needs only Python 3.8+ and no installs.

Default folder: `job-search-private` in the user's home folder. Use `--dir PATH` before the command, or set `JOB_SEARCH_DIR`, to change it. The script refuses any folder inside a Git repository.

If Python is unavailable, keep the same columns by hand and apply the same checks yourself. Tell the candidate the automatic checks are off.

## Columns

`id, company, role, location, link, job_id, source, score, live, status, date_posted, date_checked, date_applied, resume_used, cover_letter, proof, follow_up_date, notes`

- `live`: Live, Unconfirmed or Closed
- `status`: Found, Prepared, Needs me, Submitted, Unclear, Interview, Offer, Rejected, Closed
- Dates are `YYYY-MM-DD`. Leave unknown dates blank.

Tell the candidate to close the file in Excel while a run is active, and to view rather than save it there, because Excel can change the dates.

## Commands

Run `python scripts/tracker.py COMMAND --help` for all options.

| Command | Purpose |
|---|---|
| `add --company --role --location --link --live [--job-id --source --score --date-posted --notes]` | Save a job. Prints `NEW` or `DUPLICATE`, plus any `FLAG` |
| `update ID [--status --live --score --resume --cover-letter --link --notes ...]` | Change a job. Setting `--live` records today's check |
| `start-run --mode review [--limit N]` | Start a Review run |
| `start-run --mode auto --limit N --min-score X --roles "a;b" --locations "a;b" --sites "a;b" --confirmed` | Start an Auto run after the candidate's yes |
| `begin ID [--approved]` | Final check before clicking Submit. Prints `ALLOW` or `BLOCK`. Review mode needs `--approved`, meaning the candidate said yes to this job |
| `result ID submitted --proof "..."` | Record success; proof is required |
| `result ID unclear`, `failed` or `needs-me --notes "..."` | Record any other outcome after `begin`. Before `begin`, use `update ID --status "Needs me"` |
| `stop --reason "..."` | End the run |
| `list [--status S]` | Show saved jobs |
| `followups` | Show applications whose follow-up is due |

`begin` reserves the slot by marking the job Unclear before the click. If the session crashes, the job stays Unclear, so it cannot be sent twice.

Unclear results count towards the limit. Failed and needs-me results free the slot.

In Auto mode, roles and locations match by text, so save locations in full ("Pune, India"). Sites are domains, such as `greenhouse.io`.

To retry an Unclear job, first confirm with the candidate that it was not received, then use `update ID --status Prepared --notes "checked: not received"`.
