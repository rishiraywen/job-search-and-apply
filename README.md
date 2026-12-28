# Job Search and Apply

A skill for Claude, Codex and similar assistants that helps anyone look for work, in any job, country or experience level. It:

- searches company sites, hiring systems and job portals
- opens each job to check it is still live
- scores each job out of 100 and shows your best match and biggest gap
- makes a truthful ATS-friendly resume and a cover letter for each shortlisted job, based on its description
- checks every resume against 9 ATS rules and fixes problems before you see it
- can look for new jobs every hour
- fills in applications through your Chrome browser
- keeps a private spreadsheet of everything

## Setup

1. **Get the files.** On GitHub, click **Code**, then **Download ZIP**, and unzip it.
2. **Add the skill.** Copy the `skills/job-search-and-apply` folder to:
   - Claude Code: `.claude/skills` in your home folder
   - Codex: `.codex/skills` in your home folder
3. **Start a new chat**, attach your resume and say what work you want.
4. **To apply through Chrome (optional):** install the Claude extension from [claude.com/chrome](https://claude.com/chrome) and sign in with the same Claude account. Searching and resumes work without it.

Python 3.8 or newer is recommended. It runs the tracker's safety checks and makes the Word files.

## Two ways to apply

| | Review mode (default) | Auto mode |
|---|---|---|
| Who approves | You say yes to each application | You approve the rules once per run |
| What you give | Your answers and resume | Also a maximum number, minimum score, roles, locations and sites |
| Best for | Most people | Many similar jobs on employer sites |

Even in Auto mode, your browser tool may still ask you to confirm. Many job portals do not allow automated applying, so there the skill prepares everything and you press Submit.

In both modes it stops and asks for you at a login, new account, CAPTCHA, OTP, payment, legal declaration or any required question you have not answered. It never guesses. Say **stop** at any time.

## Example requests

- "Find QA Engineer jobs in India for a fresher to 2 years. Do not apply yet."
- "I have retail experience and want hotel work in Bangkok with daytime shifts. Shortlist five."
- "Find part-time laboratory technician jobs near Dublin and flag any licences I need."
- "I managed a shop for six years. Suggest career paths from my resume before searching."
- "Make an ATS resume and cover letter for jobs 1, 3 and 4 and fill in the forms in Review mode."
- "Turn on Auto mode for this run: up to 5 applications, score 75 or higher, QA Engineer or Test Engineer, Pune or remote India, only on greenhouse.io and lever.co."
- "Audit my resume against this job posting." (paste the posting)
- "Show only new jobs since last time."
- "Search for new jobs every hour from 8 am to 8 pm. Do not apply."
- "Which applications need a follow-up?"

## Sample result

This person, company and job are made up.

> **1. QA Trainee, Example Software, Pune: 86/100 (Live)**
> Posted 3 days ago. Salary: unknown.
> Skills 26/35, experience 25/25, role 15/15, location 10/15, freshness 10/10.
> **Best match:** manual testing and Playwright, both shown in your college project.
> **Biggest gap:** SQL is required but is not in your resume. The job is office-only, and you prefer hybrid.
> **Files:** `Asha_ExampleSoftware_QATrainee_Resume.docx` and `Asha_ExampleSoftware_QATrainee_Cover_Letter.docx`
> **ATS audit:** 8/9. Keywords are Partial: 13 of 20 are true for you.
> **Don't add unless true:** SQL, TypeScript, API testing.
>
> **Also found:** 7 closed jobs left out, 2 unconfirmed jobs listed separately, 1 site blocked.
> **Next step:** check the resume, then say "fill in the form in Review mode".

## Hourly search

Do one normal search first, then ask for hourly updates. The assistant app does the scheduling, so it must support scheduled tasks. In the Claude desktop app, the app must be open and the computer awake and online. Each run uses some of your plan's usage.

Hourly runs show only new jobs and prepare documents. They never apply for you.

## Your privacy

Your resume, answers and tracker are kept in a `job-search-private` folder in your home folder, not here. This repository is public, so never add personal files to it. The `.gitignore` file blocks common ones as a backup.

The skill never saves passwords, OTPs, bank details or ID numbers.

## What is inside

- [SKILL.md](skills/job-search-and-apply/SKILL.md): the main instructions
- [sources.md](skills/job-search-and-apply/references/sources.md): where to search
- [ats-audit.md](skills/job-search-and-apply/references/ats-audit.md): the 9 ATS checks
- [resume-and-letter.md](skills/job-search-and-apply/references/resume-and-letter.md): ATS resume and cover letter rules
- [hourly-search.md](skills/job-search-and-apply/references/hourly-search.md): hourly searches
- [chrome-apply.md](skills/job-search-and-apply/references/chrome-apply.md): how applying works
- [tracker.md](skills/job-search-and-apply/references/tracker.md): how the spreadsheet works
- `tests`: automatic checks and a fake practice form

To run the checks: `python -m unittest discover tests`. GitHub also runs them on every pull request.

## Licence

[MIT](LICENSE): anyone may use, change and share this skill.
