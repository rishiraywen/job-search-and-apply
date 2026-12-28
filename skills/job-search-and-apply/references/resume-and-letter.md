# ATS resume and cover letter

An ATS (applicant tracking system) is the software many employers use to read and search applications. No format guarantees a pass, so never promise one or invent an "ATS score".

Make both documents for every Live job on the shortlist, each based on that job's own description. If the shortlist is longer than 10, start with the 10 best and offer the rest.

If the candidate gives their own ATS requirements, follow them over the format rules here. The truth rules cannot be overridden.

## 1. Read the job description

List its required skills, preferred skills, main duties, exact job title, and any application instructions. For each requirement, find the proof in the resume and mark it:

- **Shown:** the resume proves it. Use the employer's wording for it.
- **Related:** the candidate has something close. Describe what they really did; do not claim the missing item.
- **Missing:** leave it out of both documents and list it for the candidate.

## 2. ATS resume

- One column, standard font, normal text. No tables, text boxes, images, icons, skill bars or columns.
- Name and contact details in the main page, not in the header or footer.
- Standard headings: Summary, Skills, Work Experience, Projects, Education, Certifications. Leave out empty ones.
- Each job: real title, employer, location and dates in one consistent format, newest first.
- Use important terms naturally where they are true. Write a term in full with its short form once, such as "Application Programming Interface (API)". Never stuff keywords or hide text.
- Start bullets with an action and include results only if the resume gives them. Never add numbers.
- One page for under about 5 years of experience, otherwise two. Follow local custom where it differs.
- Leave out photo, age, religion, marital status and ID numbers unless local law or the form requires them.
- For freshers, put Skills, Projects and Education before any unrelated work. Label projects, courses and internships as what they are.

## 3. Cover letter

Keep it to one page, at most 300 words. A short letter is better than a padded one:

1. The exact role and company, and why this job, using a fact from the job description or the company's own site
2. The two or three strongest matches, each with real proof from the resume
3. A short, polite close

Write plainly and personally. Do not repeat the resume, use another company's name, claim feelings the candidate has not expressed, or apologise for missing skills. Address "Hiring Manager" if no name is given. Never use an unchanged letter for two jobs.

## 4. Make the files

Use DOCX unless the employer asks for PDF. Write each document in simple Markdown, then run:

```
python scripts/ats_docx.py build resume.md Name_Company_Role_Resume.docx
python scripts/ats_docx.py check Name_Company_Role_Resume.docx --resume
python scripts/ats_docx.py build letter.md Name_Company_Role_Cover_Letter.docx
python scripts/ats_docx.py check Name_Company_Role_Cover_Letter.docx
```

Supported Markdown: `# Name`, `## Section`, `### Job title, Employer, Dates`, `- bullet` and plain lines. Any other good document tool is fine if the result follows the same rules.

`check` prints the text as software would read it and reports layout problems. Read that text against the original resume: every fact, date and name must match, and the company and role must be right. For a PDF, confirm the text can be selected and is in the right order.

Save files in the private folder, record both names in the tracker, and show the candidate what changed and which skills are missing.
