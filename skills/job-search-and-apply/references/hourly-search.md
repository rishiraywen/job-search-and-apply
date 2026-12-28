# Hourly search for new jobs

A skill cannot wake itself up. The assistant app's scheduler must start each run.

## Set up

1. Finish one normal search first, so the profile and tracker exist. Save the resume text and search choices to `profile.md` in the private folder.
2. Agree on: titles, locations, minimum score for making documents (suggest 70), active hours, and an end date. Explain that every run uses some of their plan's usage, and that daytime hours are usually enough.
3. Check for an existing job-search schedule so there are not two.
4. Create the schedule only after the candidate says yes:
   - **Claude desktop app:** a scheduled task. Every hour is `0 * * * *`; 8 am to 8 pm is `0 8-20 * * *`. It runs only while the app is open and the computer is awake and online, and may start a few minutes late.
   - **Claude Code in a terminal:** `/loop 1h` with the prompt below, while that session stays open.
   - **Codex or another app:** its own automation or scheduling feature, if it has one. If not, say so and offer "show only new jobs" on request.
5. Tell the candidate how to pause or delete it.

Each run starts with no memory, so the prompt must be complete. Fill in the brackets:

> Use the job-search-and-apply skill for an hourly search. Read profile.md and the tracker in [private folder]. Follow references/hourly-search.md, section "Each run". Make documents for new Live jobs scoring [70] or more. Search and prepare only. Do not submit applications or send messages. Stop searching after [end date] and say the schedule can be deleted.

## Each run

1. Search newest first, using "last 24 hours" or "date posted" filters where a site has them. Check company job feeds and hiring systems every run, and rotate through the portals so no site is hit heavily. If a site blocks or warns, leave it alone for the rest of the day.
2. Add each job to the tracker. Continue only with those marked `NEW`.
3. Open, verify and score them as usual. A job can be new to the tracker but old: show its posting date, and put jobs posted in the last 24 hours first. Label undated jobs.
4. For new Live jobs at or above the minimum score, make an ATS resume and cover letter, up to 5 jobs per run. Audit each resume with [ats-audit.md](ats-audit.md). List any left over.
5. Report only new jobs: title, company, score, date, link, files and ATS audit result. If there are none, reply "No new jobs this hour" and nothing more.

Hourly runs never apply, even if Auto mode was used before. Auto mode needs a fresh yes in a live chat.
