# ATS resume audit

Check a resume against one job posting and say exactly what to fix, so recruiters can find it when they search their ATS.

Use it in two ways:

- **Every resume you make:** write it to these rules, audit it, fix what can truthfully be fixed, and audit again before showing it.
- **On request:** audit a resume the candidate already has, and give the full report below.

## Inputs

1. **Resume:** a DOCX or PDF file, or pasted text. For pasted text, say up front that layout cannot be checked, and mark those items "Unable to verify: please attach the original file."
2. **Job posting:** the full description from the live page. If it is missing, ask for it before starting. Checks 1 and 5 need it.

## The 9 checks

Give each one ✅ Pass, ⚠️ Partial or ❌ Fail.

1. **Exact job title.** The header or summary contains the posting's title word for word. A synonym or close variant fails. Quote both. Ignore job codes and locations added to the title. Present it as the role being applied for; never change the title of a job the candidate held.
2. **Single column.** No multi-column sections, layout tables, text boxes, graphics, charts, skill bars or photos.
3. **Standard headings.** Summary, Skills, Work Experience (or Experience, Professional Experience), Projects, Education, Certifications. For each creative heading, give its standard replacement.
4. **Contact details in the body.** Name, email, phone, LinkedIn and city are in the main page. Flag anything found only in the header or footer. If the candidate has no LinkedIn profile, mark Partial and say so.
5. **Keyword coverage.**
   - List the posting's hard skills, tools, technologies, certifications and domain terms. Skip soft skills and filler.
   - Mark each Found (exact wording), Variant (different spelling or wording) or Missing.
   - Aim for about 25-35 exact matches, used naturally. If the posting has fewer terms, or the candidate truthfully matches fewer, say so and mark Partial. Never pad to reach the number.
   - Replace variants with the posting's exact wording when it means the same thing. Use an abbreviation only if the posting does; otherwise write the full term.
6. **No stuffing or hidden text.** No white or hidden text, pasted job description, repeated lists or keyword blocks that do not read as real experience.
7. **Consistent dates.** Use `Mon YYYY – Mon YYYY`, such as "Jan 2020 – Mar 2023", or "Present". List each inconsistent date with its correction. Flag missing months, overlaps and unexplained gaps. If a month is unknown, ask; never make one up.
8. **No icons, emojis or decorative symbols.** Plain "•" or "-" bullets are fine.
9. **File format.** DOCX unless the posting asks for something else. A text-based PDF is usually fine. A scanned or image PDF fails.

## Run the automatic part

Put the keywords in a text file, one per line, then run:

```
python scripts/ats_docx.py check RESUME.docx --resume --title "Exact Job Title" --keywords keywords.txt
```

It checks what software can: title, layout, headings, contact details, exact keywords, hidden text, dates and symbols. It cannot judge truth, variants, stuffing, gaps or overlaps, so check those yourself. For a PDF, do all checks by reading it.

## Report

Use plain language and quote the resume's actual text when flagging a problem.

1. **Score:** X/9 passed (Partial does not count as passed), and a verdict: Ready to submit, Needs minor fixes, or Needs major fixes
2. **Checklist table:** Check | Status | What I found | Fix
3. **Keyword table:** Keyword | Found, Variant or Missing | Where to add it
4. **Top 3 fixes** by impact, starting with the job title if it fails
5. **Ready-to-paste rewrites:** a headline with the exact title, a 3-4 line summary, and up to 5 experience bullets that add missing keywords truthfully
6. **Don't add unless true:** missing keywords that nothing in the resume supports

For resumes you made yourself, apply the fixes instead of listing them. Then show the score, anything not passed and why, and the "Don't add unless true" list. Give the full report if asked.

This score is a checklist result, not a prediction. Never present it as an employer's ATS score or a promise of an interview.

## Rules

- Never invent experience, skills, tools, dates or numbers. If the resume does not support a keyword, it goes on the "Don't add unless true" list and never into a rewrite.
- Keep real accomplishments and figures. Change wording, not facts.
- If the candidate confirms they do have a listed skill, ask where they used it, then add it truthfully.
- Do not call a resume ready while check 1, 2, 4, 6 or 9 fails.
