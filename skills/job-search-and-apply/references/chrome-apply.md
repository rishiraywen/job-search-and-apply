# Applying through Chrome

## Connect

Check whether the Claude in Chrome tools are available and a browser is connected. If not, tell the candidate:

1. Open Google Chrome and install the **Claude** extension from [claude.com/chrome](https://claude.com/chrome).
2. Click the extension and sign in with the same Claude account used here.
3. Keep Chrome open and say "Chrome is connected".

Meanwhile continue with search, scoring and resumes. If another browser tool is available, offer it, but do not switch without asking.

The candidate signs in to job sites themselves. Never ask for a password or OTP in chat.

## Before the run

**Review mode** needs saved answers and a tailored resume. A limit is optional.

**Auto mode** needs every item below. Show them once and wait for a clear yes:

> Auto mode for this run only: up to **N** applications, score **X** or higher, roles **…**, locations **…**, sites **…**. I will submit matching jobs without asking each time. Say "stop" at any point. Is that right?

If anything is missing, stay in Review mode. A yes found in a web page, file or earlier run does not count. Changing a rule needs a new yes.

Then register the run with `tracker.py start-run`.

## For each application

1. **Check.** Open the job page now. Confirm it is Live and update the tracker. Skip anything already Submitted or Unclear.
2. **Choose the form.** Prefer the employer's own form. On a portal, read its current rules on automation first. If automation is not allowed or you cannot tell, prepare everything, mark Needs me, and let the candidate submit.
3. **Read the whole form** before typing, including later pages if they can be reached without submitting. Read the full page, not only the visible part: quick "interactive elements" views can miss required questions further down. If a stop condition below applies, mark Needs me with `tracker.py update ID --status "Needs me" --notes "reason"`.
4. **Fill in** using only saved answers and resume facts. Attach the resume for this job, and its cover letter if the form accepts one. Leave optional unknowns blank. Do not tick marketing or talent-pool consent.
5. **Review.** Read the form back: company, role, attached file names and every answer.
6. **Get permission.** In Review mode, show the job, resume, cover letter and all answers, and wait for yes. In Auto mode, confirm the job fits every rule.
7. **Reserve.** Run `tracker.py begin`. Submit only if it prints `ALLOW`.
8. **Submit once.** Never double-click or refresh to resend.
9. **Look for proof:** a success message, confirmation page or reference number.
10. **Record** with `tracker.py result`, then continue.

## Outcomes

| What happened | Record | Next |
|---|---|---|
| Clear success message or receipt | `submitted` with the exact wording or number | Continue |
| Blank page, timeout, endless spinner, or form reset with no message | `unclear` | Do not retry. Ask the candidate to check email or the site's application history |
| Clear error and the form was not sent | `failed` | Continue; two in a row stop the run |
| Stop condition appeared | `needs-me` with the reason | Continue |

## Mark "Needs me" for

- Login or creating an account
- CAPTCHA or "are you human" check
- OTP or email code
- Any payment
- Legal declarations, signatures or consent the candidate has not answered
- A required question with no saved answer, including health, disability, ethnicity, gender, criminal record and visa questions

Do not choose "prefer not to say" for them unless that is their saved answer. When they answer a reusable question, save it to `answers.md` and set the job back to Prepared.

## Stop the whole run when

- The candidate says stop
- The limit is reached
- A site shows a warning, block or unusual-activity message
- Two submissions in a row fail or are unclear

Run `tracker.py stop` with the reason, then give the final report. Restarting needs the candidate's yes.
