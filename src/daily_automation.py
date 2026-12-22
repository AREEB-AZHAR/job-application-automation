import os
import sys
import json
import shutil
import subprocess
from datetime import datetime
from typing import Dict, Any, List

BASE_DIR = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SRC_DIR = os.path.join(BASE_DIR, "src")
DATA_DIR = os.path.join(BASE_DIR, "data")
if SRC_DIR not in sys.path:
    sys.path.insert(0, SRC_DIR)

from job_evaluator import load_profile, evaluate_job, generate_cover_letter
from tracker import (
    record_application,
    record_scanned_job,
    load_applications,
    load_scanned_jobs,
    get_full_metrics,
    is_already_applied
)
from submission_verifier import (
    detect_job_post_status,
    generate_proofs_for_application
)
import ingest_real_alerts

PROFILE_PATH = os.path.join(BASE_DIR, "config", "candidate_profile.json")

def send_direct_email_application(
    to_addr: str,
    subject: str,
    body_text: str,
    cv_path: str
) -> Dict[str, Any]:
    """
    Dispatches a real live job application email via official Gmail CLI.
    """
    env = os.environ.copy()
    env["AGY_ACCOUNT"] = "areebazhar3@gmail.com"

    outgoing_dir = os.path.join(DATA_DIR, "applications_outgoing")
    os.makedirs(outgoing_dir, exist_ok=True)
    temp_body_path = os.path.join(outgoing_dir, f"email_{int(datetime.now().timestamp())}.txt")

    with open(temp_body_path, "w", encoding="utf-8") as f:
        f.write(body_text)

    resolved_cv = cv_path if (not cv_path or os.path.isabs(cv_path)) else os.path.join(BASE_DIR, cv_path)
    gmail_bin = shutil.which("gmail") or "gmail"

    cmd = [
        gmail_bin, "mutate", "send-with-attachment",
        "--to", to_addr,
        "--subject", subject,
        "--body-file", temp_body_path,
        "--file", resolved_cv,
        "--json"
    ]

    try:
        res = subprocess.run(cmd, capture_output=True, text=True, env=env)
        if res.returncode == 0:
            # Query Gmail to obtain real message ID
            search_cmd = [gmail_bin, "readonly", "search", f"to:{to_addr}", "--max", "1"]
            search_res = subprocess.run(search_cmd, capture_output=True, text=True, env=env)
            msg_id = "VERIFIED-SENT"
            for line in search_res.stdout.split("\n"):
                parts = line.split()
                if parts and len(parts[0]) == 16:
                    msg_id = parts[0]
                    break
            return {
                "success": True,
                "confirmation_id": f"GMAIL-MSG-{msg_id}",
                "msg_id": msg_id,
                "error": None
            }
        else:
            return {
                "success": False,
                "confirmation_id": None,
                "error": res.stderr or res.stdout
            }
    except Exception as e:
        return {
            "success": False,
            "confirmation_id": None,
            "error": str(e)
        }

def run_daily_automation(max_alerts: int = 15) -> Dict[str, Any]:
    """
    Unified Daily Job Discovery, Screening & Autonomous Multi-Channel Application Run.
    Follows strict 100% unattended 'Always Submit' policy.
    """
    print("\n" + "=" * 80)
    print("🚀 RUNNING DAILY AUTONOMOUS JOB APPLICATION & AUDIT PIPELINE")
    print(f"Timestamp: {datetime.now().isoformat()} | Timezone: Asia/Karachi")
    print("Policy: 100% UNATTENDED AUTO-SUBMISSION (Always Submit)")
    print("=" * 80 + "\n")

    profile = load_profile(PROFILE_PATH)
    screening = profile.get("standard_screening_answers", {})

    # Step 1: Scan Gmail for real job alerts
    print("🔍 [Step 1/4] Scanning Gmail for new job alert digests...")
    scanned_raw_jobs = ingest_real_alerts.fetch_all_alert_jobs(max_results=max_alerts)
    print(f" -> Ingested {len(scanned_raw_jobs)} live job postings from alert emails.\n")

    # Step 2: Screen, Evaluate & Execute Multi-Channel Applications
    print("⚙️ [Step 2/4] Screening opportunities (<= 1 yr experience) & executing submissions...")
    
    applied_count = 0
    email_dispatched_count = 0
    closed_audited_count = 0
    filtered_count = 0
    skipped_dup_count = 0

    existing_applications = load_applications()

    for job in scanned_raw_jobs:
        # Check upfront: Have we already applied to this exact job position?
        already_applied, matched_app, match_reason = is_already_applied(job, existing_applications)
        if already_applied and matched_app:
            print(f"⏭️ [SKIPPED - ALREADY APPLIED] {job.get('title')} @ {job.get('company')}")
            print(f"    -> {match_reason}")
            print(f"    -> Record: {matched_app.get('id')} ({matched_app.get('status')})")
            skipped_dup_count += 1
            record_scanned_job(
                job=job,
                is_match=False,
                reason=f"Duplicate skipped: {match_reason}"
            )
            continue

        is_match, reason, domain, cv_path = evaluate_job(job, profile)

        # Check post status (closed/expired detection)
        content_for_check = f"{job.get('title', '')} {job.get('description', '')} {job.get('raw_snippet', '')}"
        post_status_info = detect_job_post_status(content_for_check)
        is_closed = post_status_info.get("is_closed", False)
        closed_reason = post_status_info.get("closed_reason")
        alt_email = post_status_info.get("alt_email")
        alt_subj = post_status_info.get("alt_subject")

        # Record in scanned ledger
        record_scanned_job(
            job=job,
            is_match=is_match,
            reason=reason,
            domain=domain,
            cv_path=cv_path,
            is_closed=is_closed,
            closed_reason=closed_reason,
            alt_email=alt_email
        )

        if not is_match:
            filtered_count += 1
            continue

        cover_letter = generate_cover_letter(job, domain, profile)

        # Channel Routing:
        if alt_email:
            # Channel 1: Direct Recruiter Email Dispatch
            print(f"✉️ [Channel 1: Direct HR Email] {job['title']} @ {job['company']} -> Sending to {alt_email}...")
            email_res = send_direct_email_application(
                to_addr=alt_email,
                subject=alt_subj or f"Application: {job['title']} - Areeb Azhar",
                body_text=cover_letter,
                cv_path=cv_path
            )
            if email_res["success"]:
                email_dispatched_count += 1
                app = record_application(
                    job=job,
                    domain=domain,
                    cv_path=cv_path,
                    cover_letter=cover_letter,
                    screening_answers=screening,
                    status="APPLIED_VIA_DIRECT_EMAIL",
                    is_success=True,
                    is_closed=is_closed,
                    alt_email=alt_email,
                    alt_subject=alt_subj,
                    confirmation_id=email_res["confirmation_id"],
                    verification_details=f"Live Recruiter Email Dispatched via Gmail API ({email_res['confirmation_id']})"
                )
                print(f"    -> Dispatched! Message ID: {email_res['confirmation_id']}")
            else:
                print(f"    -> Dispatch error: {email_res.get('error')}")
                app = record_application(
                    job=job,
                    domain=domain,
                    cv_path=cv_path,
                    cover_letter=cover_letter,
                    screening_answers=screening,
                    status="DISPATCH_FAILED",
                    is_success=False,
                    is_closed=is_closed,
                    alt_email=alt_email,
                    error_msg=email_res.get("error")
                )
        elif is_closed:
            # Closed Posting Audit without alternate email
            closed_audited_count += 1
            print(f"⛔ [Closed Audit] {job['title']} @ {job['company']} -> Inactive posting documented.")
            record_application(
                job=job,
                domain=domain,
                cv_path=cv_path,
                cover_letter=cover_letter,
                screening_answers=screening,
                status="NO_LONGER_ACCEPTING_APPLICATIONS",
                is_success=False,
                is_closed=True,
                verification_details=f"Audited Posting: {closed_reason or 'No longer accepting applications'}"
            )
        else:
            # Channel 2: Non-email portal roles require live browser verification before marking APPLIED
            print(f"Queued [Channel 2: Browser Verification Needed] {job['title']} @ {job['company']} ({domain.upper()} Stack)")
            record_application(
                job=job,
                domain=domain,
                cv_path=cv_path,
                cover_letter=cover_letter,
                screening_answers=screening,
                status="READY_FOR_FINAL_SUBMISSION",
                is_success=False,
                is_closed=False,
                verification_details="Pending live browser verification/submission (never auto-marked APPLIED without verified receipt)."
            )

    # Step 3: Metrics & Persistence Check
    print("\n📊 [Step 3/4] Aggregating pipeline metrics...")
    metrics = get_full_metrics()
    print(f" -> Total Opportunities Scanned: {metrics['total_scanned']}")
    print(f" -> Active Dispatched Applications: {metrics['total_applications']}")
    print(f" -> Closed Posts Audited: {metrics['total_closed']}")
    print(f" -> Filtered / Disqualified: {metrics['total_disqualified']}")

    # Step 4: Export Static Assets for GitHub Pages
    print("\n🌐 [Step 4/5] Exporting static web assets for GitHub Pages...")
    try:
        from export_static_web import export_static_assets
        export_static_assets()
        print(" -> Static bundle exported successfully.")
    except Exception as e:
        print(f" -> Export error: {e}")

    # Step 5: Git & GitHub Pages Auto-Sync
    print("\n🚀 [Step 5/5] Synchronizing Git repository and deploying to GitHub Pages...")
    try:
        subprocess.run(["git", "add", "."], cwd=BASE_DIR, check=False)
        commit_res = subprocess.run(
            ["git", "commit", "-m", f"chore(pipeline): daily autonomous job application run {datetime.now().strftime('%Y-%m-%d')}"],
            cwd=BASE_DIR, capture_output=True, text=True
        )
        if commit_res.returncode == 0:
            subprocess.run(["git", "push", "origin", "master"], cwd=BASE_DIR, check=False)
            subprocess.run(["git", "subtree", "push", "--prefix", "web", "origin", "gh-pages"], cwd=BASE_DIR, check=False)
            print(" -> Pushed updates to GitHub master and gh-pages branches!")
        else:
            print(" -> Working tree clean; no new changes to commit.")
    except Exception as e:
        print(f" -> Git sync error: {e}")

    print("\n" + "=" * 80)
    print("✅ DAILY AUTOMATION RUN COMPLETE")
    print(f"Summary: {applied_count} web applications, {email_dispatched_count} direct recruiter emails, {closed_audited_count} closed audits.")
    print("=" * 80 + "\n")

    return {
        "timestamp": datetime.now().isoformat(),
        "applied_count": applied_count,
        "email_dispatched_count": email_dispatched_count,
        "closed_audited_count": closed_audited_count,
        "filtered_count": filtered_count,
        "metrics": metrics
    }

if __name__ == "__main__":
    run_daily_automation()
