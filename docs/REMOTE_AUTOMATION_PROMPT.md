# Remote Cloud Automation Setup (Antigravity Web)

This guide configures Areeb Azhar's **daily 8:00 AM PKT (`Asia/Karachi`)** job pipeline as a **Cloud Automation** powered by **Antigravity Remote Agents**, so it runs even when your PC is powered off.

## 1. Prerequisites on Antigravity Web
1. Confirm you are signed into an eligible plan on [antigravity.google](https://antigravity.google) (**Google AI Pro**, **Google AI Ultra**, or eligible Workspace/work plan).
2. In **Marketplace / Plugins**, verify the **Gmail** plugin is installed and connected to `areebazhar3@gmail.com` for remote sessions.
3. Attach the GitHub repository **`AREEB-AZHAR/job-application-automation`** to your Remote Project (`Projects > Remote > + Add Resource > GitHub`).

## 2. Cloud Automation Settings
- **Name:** `Autonomous Job Search & Application Dispatcher (Cloud)`
- **Schedule / Cron:** `CRON_TZ=Asia/Karachi 0 8 * * *` (daily at 8:00 AM PKT / 03:00 UTC)
- **Repository:** `AREEB-AZHAR/job-application-automation` (`master` branch)
- **Required Plugin:** `gmail` (`areebazhar3@gmail.com`)

## 3. Ready-to-Paste Prompt

```text
Follow AGENTS.md at the repository root of AREEB-AZHAR/job-application-automation.

Execute the daily remote autonomous job pipeline for Areeb Azhar (areebazhar3@gmail.com):
1. Load config/candidate_profile.json and use the repo-relative domain CV PDFs under cvs/. Strictly disqualify roles requiring 2+ years of experience or senior/lead/principal/staff titles after inspecting the live public job description (e.g., LinkedIn jobs-guest API, Indeed viewjob, or public ATS page).
2. Inbox Audit (AGY_ACCOUNT=areebazhar3@gmail.com):
   - Check Gmail for return offers, offer letters, assessment invites/deadlines, interview invitations, and recruiter replies (newer_than:14d + subject search).
   - Check Gmail for Indeed Apply confirmations, rejections, and Mail Delivery Subsystem permanent bounces (newer_than:7d). Auto-upgrade matching READY_FOR_FINAL_SUBMISSION records in data/applications.json to APPLIED with the real 16-char Message ID, and annotate any bounces.
   - Surface any offers, interviews, or urgent assessments at the very top of your final report.
3. Rolling 7-Day Alert Scan & 4-Tier Deduplication:
   - Scan Gmail job alerts from LinkedIn, Glassdoor, Indeed, and company ATS portals received in the last 7 days (newer_than:7d).
   - Deduplicate against data/applications.json across Job ID, canonical URL, recruiter email, and normalized company + title. Never re-apply or re-email an already-handled role.
4. Remote Multi-Channel Execution (Zero Simulated Data):
   - Channel 1 (Direct Recruiter Email): When an eligible (<= 1 yr) JD explicitly lists a direct HR/recruiter email (hr@, talent@, careers@, info@, etc.), save a tailored UTF-8 cover letter in data/applications_outgoing/, attach the matching PDF from cvs/, dispatch live via `gmail mutate send-with-attachment`, verify the real 16-char Message ID in Sent, and save proof details in data/proofs/{job_id}/.
   - Channel 2 (Easy Apply / SmartApply / External ATS): Since this runs headlessly without a logged-in desktop browser, NEVER fabricate receipts, bypass CAPTCHAs/Cloudflare, or mark portal jobs APPLIED. Put every eligible open portal URL + recommended CV path into a "Pending In-App Browser Queue" section in the final report for one-click Hub follow-up.
   - Closed Posting Audit: Record verified closed public postings as NO_LONGER_ACCEPTING_APPLICATIONS.
5. Ledger Sync, README & Live GitHub Pages Deploy:
   - Update data/applications.json, data/scanned_jobs.json, data/proofs/{job_id}/, and README.md.
   - Run `python3 src/export_static_web.py` to regenerate web/data.json, web/api/data.json, and web/proofs/.
   - Commit and push changes to both `origin master` and `origin gh-pages` (`git subtree push --prefix web origin gh-pages`) so https://areeb-azhar.github.io/job-application-automation/ stays current.
   - Skip launching localhost:5000 (cloud/headless run).
```

## 4. Cutover Checklist (Avoid Duplicate Emails)
1. Enable the new **Cloud Automation** in **Antigravity Web → Automations**.
2. Trigger one manual test run (**Run Now**) and confirm:
   - Gmail inbox audit runs with zero auth errors.
   - `cvs/` attachments resolve cleanly.
   - `export_static_web.py` succeeds and pushes update `master` + `gh-pages`.
   - Any open Easy Apply/ATS roles appear under **Pending In-App Browser Queue**.
3. Only **after** the cloud test run passes, **pause/disable** the local desktop automation **`Autonomous Job Search & Application Dispatcher`** (`daily-job-search`) in the desktop **Automations** dashboard so both do not fire at 8:00 AM PKT.
