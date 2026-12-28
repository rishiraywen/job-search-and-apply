#!/usr/bin/env python3
"""Private job tracker with safety checks before each submission. Standard library only."""
import argparse
import csv
import json
import os
import re
import sys
from datetime import date, timedelta
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit

COLUMNS = ["id", "company", "role", "location", "link", "job_id", "source", "score", "live",
           "status", "date_posted", "date_checked", "date_applied", "resume_used", "cover_letter", "proof",
           "follow_up_date", "notes"]
STATUSES = ["Found", "Prepared", "Needs me", "Submitted", "Unclear", "Interview", "Offer",
            "Rejected", "Closed"]
LIVE = ["Live", "Unconfirmed", "Closed"]
TRACKING = re.compile(r"^(utm_.*|gh_src|trid|ref|refid|trackingid|lever-source.*|source|src|gclid|fbclid)$", re.I)
FOLLOW_UP_DAYS = 7
MAX_FAILURES = 2


class Refused(Exception):
    pass


def today():
    return date.today().isoformat()


def norm(text):
    return " ".join(re.findall(r"\w+", (text or "").casefold()))


def norm_link(link):
    parts = urlsplit((link or "").strip())
    host = re.sub(r"^www\.", "", parts.hostname or "")
    query = sorted((k, v) for k, v in parse_qsl(parts.query) if not TRACKING.match(k))
    return host + parts.path.rstrip("/") + ("?" + urlencode(query) if query else "")


def valid_link(value):
    parts = urlsplit(value)
    if parts.scheme not in ("http", "https") or not parts.hostname:
        raise argparse.ArgumentTypeError("use a full http(s) link")
    return value


def valid_date(value):
    try:
        return date.fromisoformat(value).isoformat()
    except ValueError:
        raise argparse.ArgumentTypeError("use YYYY-MM-DD")


def valid_score(value):
    try:
        number = int(value)
    except ValueError:
        number = -1
    if not 0 <= number <= 100:
        raise argparse.ArgumentTypeError("use a whole number from 0 to 100")
    return number


def positive(value):
    try:
        number = int(value)
    except ValueError:
        number = 0
    if number < 1:
        raise argparse.ArgumentTypeError("use a whole number of 1 or more")
    return number


def items(value):
    return [part.strip() for part in (value or "").split(";") if part.strip()]


class Tracker:
    def __init__(self, folder):
        self.folder = Path(folder).expanduser().resolve()
        for parent in [self.folder, *self.folder.parents]:
            if (parent / ".git").exists():
                raise Refused(f"{self.folder} is inside a Git repository. Choose a private folder with --dir.")
        self.folder.mkdir(parents=True, exist_ok=True)
        self.csv_path = self.folder / "tracker.csv"
        self.run_path = self.folder / "run.json"
        self.rows = []
        if self.csv_path.exists():
            with open(self.csv_path, newline="", encoding="utf-8-sig") as handle:
                reader = csv.DictReader(handle)
                missing = set(COLUMNS) - set(reader.fieldnames or [])
                if missing - {"cover_letter"} or set(reader.fieldnames) - set(COLUMNS):
                    raise Refused("tracker.csv has unexpected columns. Fix or rename it; nothing was changed.")
                self.rows = list(reader)

    def save(self):
        temp = self.csv_path.with_suffix(".tmp")
        with open(temp, "w", newline="", encoding="utf-8-sig") as handle:
            writer = csv.DictWriter(handle, COLUMNS)
            writer.writeheader()
            writer.writerows({k: self.safe(row.get(k)) for k in COLUMNS} for row in self.rows)
        try:
            os.replace(temp, self.csv_path)
        except PermissionError:
            temp.unlink()
            raise Refused("tracker.csv is open in another program. Close it and try again; nothing was saved.")

    @staticmethod
    def safe(value):
        """Stop spreadsheet apps running text copied from a web page as a formula."""
        text = "" if value is None else str(value)
        return "'" + text if text[:1] in ("=", "+", "-", "@", "\t", "\r") else text

    def load_run(self):
        return json.loads(self.run_path.read_text(encoding="utf-8")) if self.run_path.exists() else None

    def save_run(self, run):
        temp = self.run_path.with_suffix(".tmp")
        temp.write_text(json.dumps(run, indent=1), encoding="utf-8")
        os.replace(temp, self.run_path)

    def get(self, job):
        for row in self.rows:
            if row["id"] == str(job):
                return row
        raise Refused(f"No job with id {job}.")

    def duplicate_of(self, new):
        for row in self.rows:
            if row["id"] == new.get("id"):
                continue
            if norm_link(row["link"]) == norm_link(new["link"]):
                return row
            if norm(row["company"]) != norm(new["company"]):
                continue
            ids = norm(row["job_id"]), norm(new.get("job_id"))
            if all(ids):
                if ids[0] == ids[1]:
                    return row
                continue  # same employer, different requisitions
            if norm(row["role"]) == norm(new["role"]) and norm(row["location"]) == norm(new["location"]):
                return row
        return None


def flags(row):
    found = []
    if not row["date_posted"]:
        found.append("undated")
    else:
        try:
            age = (date.today() - date.fromisoformat(row["date_posted"])).days
            if age > 180:
                found.append("over 6 months old, may be forgotten")
            elif age > 30:
                found.append("over 30 days old")
            elif age < 0:
                found.append("posting date is in the future")
        except ValueError:
            found.append("unreadable posting date")
    return found


def add(t, a):
    row = {c: "" for c in COLUMNS}
    row.update(company=a.company, role=a.role, location=a.location, link=a.link, job_id=a.job_id,
               source=a.source, score="" if a.score is None else str(a.score), live=a.live,
               status="Closed" if a.live == "Closed" else "Found",
               date_posted=a.date_posted or "", date_checked=today(), notes=a.notes)
    same = t.duplicate_of(row)
    if same:
        return f"DUPLICATE of id {same['id']} ({same['company']}, {same['role']}, {same['status']})"
    row["id"] = str(max((int(r["id"]) for r in t.rows), default=0) + 1)
    t.rows.append(row)
    t.save()
    note = flags(row)
    return f"NEW id {row['id']}" + (f"  FLAG: {', '.join(note)}" if note else "")


def update(t, a):
    row = t.get(a.id)
    if a.status == "Submitted" and not (a.proof or row["proof"]):
        raise Refused("Submitted needs proof. Add --proof, or use Unclear.")
    if a.status in ("Found", "Prepared") and row["status"] == "Unclear" and not a.notes:
        raise Refused("This job is Unclear. Check whether it was received, then add --notes saying how.")
    for column in ("status", "live", "link", "job_id", "source", "date_posted", "proof", "notes"):
        value = getattr(a, column)
        if value is not None:
            row[column] = value
    if a.score is not None:
        row["score"] = str(a.score)
    if a.resume is not None:
        row["resume_used"] = a.resume
    if a.cover_letter is not None:
        row["cover_letter"] = a.cover_letter
    if a.live:
        row["date_checked"] = today()
        if a.live == "Closed" and row["status"] in ("Found", "Prepared", "Needs me"):
            row["status"] = "Closed"
    if a.status == "Submitted" and not row["date_applied"]:
        mark_applied(row)
    t.save()
    return f"UPDATED id {row['id']}: {row['status']}, {row['live']}"


def mark_applied(row):
    row["date_applied"] = today()
    row["follow_up_date"] = (date.today() + timedelta(days=FOLLOW_UP_DAYS)).isoformat()


def start_run(t, a):
    run = {"mode": a.mode, "limit": a.limit, "min_score": a.min_score, "roles": items(a.roles),
           "locations": items(a.locations), "sites": [s.lower() for s in items(a.sites)],
           "used": [], "pending": None, "failures": 0, "stopped": None, "date": today()}
    if a.mode == "auto":
        missing = [k for k in ("limit", "min_score", "roles", "locations", "sites") if run[k] in (None, [])]
        if missing:
            raise Refused("Auto mode is missing: " + ", ".join(missing) + ".")
        if not a.confirmed:
            raise Refused("Show the candidate these rules and get a yes, then add --confirmed.")
    t.save_run(run)
    return f"RUN STARTED in {a.mode} mode" + (f", limit {a.limit}" if a.limit else "")


def block_reason(t, run, row, approved):
    if not run:
        return "no run started"
    if run["stopped"]:
        return "run stopped: " + run["stopped"]
    if run["date"] != today():
        return "the run is from another day; start a new one"
    if run["pending"]:
        return f"record the result of id {run['pending']} first"
    if run["limit"] and len(run["used"]) >= run["limit"]:
        return f"limit of {run['limit']} reached"
    if row["status"] not in ("Found", "Prepared"):
        return f"status is {row['status']}"
    if row["live"] != "Live":
        return f"job is {row['live']}, not Live"
    if row["date_checked"] != today():
        return "job was not checked today; open it again"
    same = t.duplicate_of(row)
    if same:
        return f"duplicate of id {same['id']} ({same['status']})"
    if run["mode"] == "review":
        return None if approved else "the candidate has not approved this application"
    if not row["score"].isdigit() or int(row["score"]) < run["min_score"]:
        return f"score {row['score'] or 'unknown'} is below {run['min_score']}"
    padded = {k: f" {norm(row[k])} " for k in ("role", "location")}
    if not any(f" {norm(r)} " in padded["role"] for r in run["roles"]):
        return "role is not on the allowed list"
    if not any(f" {norm(p)} " in padded["location"] for p in run["locations"]):
        return "location is not on the allowed list"
    host = (urlsplit(row["link"]).hostname or "").lower()
    if not any(host == s or host.endswith("." + s) for s in run["sites"]):
        return f"site {host} is not on the allowed list"
    return None


def begin(t, a):
    row, run = t.get(a.id), t.load_run()
    reason = block_reason(t, run, row, a.approved)
    if reason:
        raise Refused("BLOCK: " + reason)
    row["status"] = "Unclear"
    row["notes"] = (row["notes"] + " | " if row["notes"] else "") + f"submit started {today()}"
    t.save()
    run["used"].append(row["id"])
    run["pending"] = row["id"]
    t.save_run(run)
    return f"ALLOW id {row['id']}: submit once, then record the result"


def result(t, a):
    row, run = t.get(a.id), t.load_run()
    if not run or run["pending"] != row["id"]:
        raise Refused(f"No submission in progress for id {a.id}. Run begin first.")
    if a.outcome == "submitted" and not (a.proof or "").strip():
        raise Refused("Submitted needs --proof. Without proof, record unclear.")
    if a.notes:
        row["notes"] += " | " + a.notes
    if a.outcome == "submitted":
        row["status"], row["proof"] = "Submitted", a.proof
        mark_applied(row)
        run["failures"] = 0
    elif a.outcome == "unclear":
        row["status"] = "Unclear"
        run["failures"] += 1
    else:
        row["status"] = "Needs me"
        run["used"].remove(row["id"])
        run["failures"] += a.outcome == "failed"
    run["pending"] = None
    if run["failures"] >= MAX_FAILURES:
        run["stopped"] = "two submissions in a row failed or were unclear"
    elif run["limit"] and len(run["used"]) >= run["limit"]:
        run["stopped"] = f"limit of {run['limit']} reached"
    t.save()
    t.save_run(run)
    return f"RECORDED id {row['id']}: {row['status']}" + (f"  STOP: {run['stopped']}" if run["stopped"] else "")


def stop(t, a):
    run = t.load_run()
    if not run:
        raise Refused("No run started.")
    run["stopped"] = a.reason
    t.save_run(run)
    return "RUN STOPPED: " + a.reason


def show(rows):
    return "\n".join(" | ".join([r["id"], r["company"], r["role"], r["location"], r["score"] or "-",
                                  r["live"], r["status"], r["follow_up_date"] or "-", r["link"]])
                     for r in rows) or "Nothing to show."


def list_jobs(t, a):
    return show([r for r in t.rows if not a.status or r["status"] == a.status])


def followups(t, a):
    return show([r for r in t.rows if r["status"] == "Submitted" and r["follow_up_date"]
                 and r["follow_up_date"] <= today()])


def parser():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--dir", default=os.environ.get("JOB_SEARCH_DIR") or str(Path.home() / "job-search-private"))
    sub = p.add_subparsers(dest="command", required=True)

    c = sub.add_parser("add")
    for name in ("company", "role", "location"):
        c.add_argument("--" + name, required=True)
    c.add_argument("--link", required=True, type=valid_link)
    c.add_argument("--live", required=True, choices=LIVE)
    for name in ("job-id", "source", "notes"):
        c.add_argument("--" + name, default="")
    c.add_argument("--score", type=valid_score)
    c.add_argument("--date-posted", type=valid_date)
    c.set_defaults(run=add)

    c = sub.add_parser("update")
    c.add_argument("id")
    c.add_argument("--status", choices=STATUSES)
    c.add_argument("--live", choices=LIVE)
    c.add_argument("--link", type=valid_link)
    c.add_argument("--score", type=valid_score)
    c.add_argument("--date-posted", type=valid_date)
    for name in ("job-id", "source", "resume", "cover-letter", "proof", "notes"):
        c.add_argument("--" + name)
    c.set_defaults(run=update)

    c = sub.add_parser("start-run")
    c.add_argument("--mode", choices=["review", "auto"], default="review")
    c.add_argument("--limit", type=positive)
    c.add_argument("--min-score", type=valid_score)
    for name in ("roles", "locations", "sites"):
        c.add_argument("--" + name, help="separate with ;")
    c.add_argument("--confirmed", action="store_true")
    c.set_defaults(run=start_run)

    c = sub.add_parser("begin")
    c.add_argument("id")
    c.add_argument("--approved", action="store_true", help="the candidate said yes to this job")
    c.set_defaults(run=begin)

    c = sub.add_parser("result")
    c.add_argument("id")
    c.add_argument("outcome", choices=["submitted", "unclear", "failed", "needs-me"])
    c.add_argument("--proof")
    c.add_argument("--notes")
    c.set_defaults(run=result)

    c = sub.add_parser("stop")
    c.add_argument("--reason", required=True)
    c.set_defaults(run=stop)

    c = sub.add_parser("list")
    c.add_argument("--status", choices=STATUSES)
    c.set_defaults(run=list_jobs)
    sub.add_parser("followups").set_defaults(run=followups)
    return p


def main(argv=None):
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8", errors="replace")
    args = parser().parse_args(argv)
    try:
        print(args.run(Tracker(args.dir), args))
        return 0
    except Refused as error:
        print(error)
        return 1


if __name__ == "__main__":
    sys.exit(main())
