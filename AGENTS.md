# AGENTS.md — Autonomous Job Pipeline (Remote & Local Rules)

This repository runs **Areeb Azhar's (`areebazhar3@gmail.com`)** autonomous job search, inbox audit, live direct-email dispatch, and GitHub Pages dashboard pipeline.

## 1. Environment & Paths (Cross-Platform)
- Always use **repo-relative paths** from the repository root (works identically on Linux Remote Agents and local Windows).
- Candidate profile: `config/candidate_profile.json`
- Domain PDF CVs: `cvs/`
  - `full_stack`: `cvs/Areeb_Azhar_Full_Stack_Web_CV.pdf`
  - `ai_ml`: `cvs/Areeb Azhar - AI Resume PDF.pdf`
  - `flutter`: `cvs/Areeb Azhar - Flutter Developer Resume PDF.pdf`
  - `game_dev`: `cvs/Areeb Azhar - Game Developer.pdf`
  - `rust_blockchain`: `cvs/Areeb_Azhar_Rust_Blockchain_CV.pdf`
- Ledgers & proofs: `data/applications.json`, `data/scanned_jobs.json`, `data/proofs/{job_id}/`
- Never assume `C:\Users\...` or `http://localhost:5000` exist in a remote/cloud environment. Skip starting `web/server.py` when running headlessly in the cloud.

## 2. Strict Candidate Filtering (`<= 1 Year`)
- Candidate is a BS Software Engineering graduate (September 2026, Iqra University, `<= 1 year` experience).
- Inspect the **live job description** before applying whenever publicly reachable (e.g., `https://www.linkedin.com/jobs-guest/jobs/api/jobPosting/<id>`, Indeed viewjob, or public company ATS pages).
- Strictly disqualify roles requiring `2+` years of experience (`2+`, `2-3`, `3+`, `5+`), senior/lead/principal/staff/manager titles, non-engineering roles, or incompatible on-site-only locations.

## 3. Gmail Inbox Audit (Offers, Interviews, Confirmations, Rejections, Bounces)
Use `AGY_ACCOUNT=areebazhar3@gmail.com` with the connected `gmail` plugin CLI:
1. **Return Offers, Shortlists & Interviews**:
   - `gmail readonly search "subject:(offer letter) OR subject:(return offer) OR subject:(job offer) OR subject:(interview)" --max 20`
   - `gmail readonly search "(offer OR interview OR shortlisted OR assessment OR congratulations OR return) newer_than:14d" --max 40`
2. **Confirmations, Rejections & Bounces**:
   - `gmail readonly search "(indeedapply OR mailer-daemon OR rejected OR application) newer_than:7d" --max 40`
3. **Reconciliation**:
   - Highlight any return offer, offer letter, assessment invite/deadline, or interview invite at the top of the report.
   - **Ignored / Scam Senders (Never Highlight as Offers)**: Strictly ignore `CodeAlpha` (`codealpha.tech`, `CodeAlpha Internships`) — flagged by the user as a scam/pay-to-certificate program. Do not report CodeAlpha offer letters or task emails as genuine offers.
   - If an `Indeed Apply` confirmation matches a `READY_FOR_FINAL_SUBMISSION` entry in `data/applications.json`, upgrade it to `APPLIED` (`CONFIRMED_SUBMITTED`) with the real 16-char Gmail Message ID.
   - If `Mail Delivery Subsystem` reports a permanent bounce, annotate `verification_details` on that record and flag it.

## 4. Rolling 7-Day Alert Scan & 4-Tier Deduplication
- Scan Gmail job alerts received in the last 7 days (`newer_than:7d`) across LinkedIn, Glassdoor, Indeed, and company ATS notifications (e.g., Teamtailor).
- Check `data/applications.json` before acting on any job across all 4 tiers:
  1. Clean Job ID / key
  2. Canonical URL (strip tracking params)
  3. Recruiter email address
  4. Normalized company + job title
- Skip duplicates and already-audited closed postings.

## 5. Multi-Channel Execution (Zero Simulated Data)
- **Never** mark non-email jobs as `APPLIED` without live browser confirmation receipts (and never rely on `src/daily_automation.py` to auto-submit portals).
- **Channel 1 — Direct Recruiter Email (Always Live in Remote & Local Runs)**:
  - When an eligible (`<= 1 yr`) JD explicitly lists a direct HR/recruiter email (`hr@`, `talent@`, `careers@`, `info@`, etc.), write a tailored UTF-8 cover letter file under `data/applications_outgoing/`, attach the matching PDF from `cvs/`, send live via `gmail mutate send-with-attachment`, verify the real 16-char Message ID in Sent, and save proof metadata/notes under `data/proofs/{job_id}/`.
- **Channel 2 — LinkedIn Easy Apply / Indeed SmartApply / External ATS**:
  - In **local Hub runs** with an active `browser` subagent, complete and submit unblocked forms and capture pre-submit + post-submit screenshots.
  - In **remote/cloud headless runs** (no logged-in desktop browser session), **do not** fabricate submissions, solve/bypass CAPTCHAs or Cloudflare gates, or fabricate sensitive personal IDs (e.g., CNIC, Father's Name). Instead, list every eligible open portal URL + recommended CV path in a dedicated **"Pending In-App Browser Queue"** section of the final report so the user can complete them in one Hub session.
- **Closed Postings**:
  - If a live public posting clearly states `"No longer accepting applications"` / `"NOT accepting new applications"`, record it as `NO_LONGER_ACCEPTING_APPLICATIONS` (and only email an alternate recruiter address if the role is eligible `<= 1 yr`).

## 6. Ledger Sync, Documentation & Live GitHub Pages Deployment
1. Update `data/applications.json`, `data/scanned_jobs.json`, `data/proofs/{job_id}/`, and `README.md`.
2. Run `python3 src/export_static_web.py` (or `python src/export_static_web.py`) to regenerate `web/data.json`, `web/api/data.json`, and `web/proofs/`.
3. Commit changes and push to both `master` and `gh-pages` (`git subtree push --prefix web origin gh-pages`) so the live dashboard at `https://areeb-azhar.github.io/job-application-automation/` updates automatically.
4. Only start `web/server.py 5000` when running locally on the user's workstation—skip it in remote/cloud runs.
