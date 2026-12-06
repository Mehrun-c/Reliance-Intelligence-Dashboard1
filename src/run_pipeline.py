
import subprocess
import sys
import time

from pathlib import Path
from datetime import datetime


# ==========================================
# 1. PROJECT CONFIGURATION
# ==========================================

PROJECT_ROOT = Path(__file__).resolve().parent.parent

SRC_DIR = PROJECT_ROOT / "src"

DATA_DIR = PROJECT_ROOT / "data"

DATA_DIR.mkdir(exist_ok=True)

LOG_FILE = DATA_DIR / "pipeline_log.txt"


# ==========================================
# 2. DEFINE ALL PIPELINE TASKS
# ==========================================

TASKS = [

    (
        "Company Profile Extraction",
        "extract_company.py"
    ),

    (
        "Leadership Data Extraction",
        "extract_leadership.py"
    ),

    (
        "Business Segments Extraction",
        "extract_businesses.py"
    ),

    (
        "Subsidiaries and Associates Extraction",
        "extract_subsidiaries.py"
    ),

    (
        "Research Source Tracking",
        "track_sources.py"
    ),

    (
        "Data Quality Inspection",
        "inspect_datasets.py"
    ),

    (
        "Data Cleaning and Validation",
        "clean_datasets.py"
    ),

    (
        "Statistical Analysis",
        "generate_insights.py"
    ),

    (
        "Gemini AI Intelligence Generation",
        "generate_ai_insights.py"
    ),

    (
        "SQLite Database Creation",
        "create_database.py"
    ),

    (
        "Database Testing",
        "test_database.py"
    )

]


# ==========================================
# 3. LOGGING FUNCTION
# ==========================================

def log(message):

    print(message, flush=True)

    with open(
        LOG_FILE,
        "a",
        encoding="utf-8"
    ) as file:

        file.write(message + "\n")


# ==========================================
# 4. EXECUTE COMPLETE PIPELINE
# ==========================================

def main():

    LOG_FILE.write_text(
        "",
        encoding="utf-8"
    )

    start_time = time.time()

    successful_tasks = 0

    failed_tasks = 0

    log("=" * 65)

    log("RELIANCE INTELLIGENCE - AUTOMATED DATA PIPELINE")

    log("=" * 65)

    log(
        "Started at: "
        + datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    )

    log(f"Total tasks: {len(TASKS)}")

    log("=" * 65)


    # Check that all scripts exist

    missing_scripts = [

        filename

        for _, filename in TASKS

        if not (SRC_DIR / filename).is_file()

    ]

    if missing_scripts:

        log("ERROR: Missing required scripts.")

        for filename in missing_scripts:

            log(f"Missing: {filename}")

        return 1


    # Execute each task

    for number, (title, filename) in enumerate(
        TASKS,
        start=1
    ):

        script_path = SRC_DIR / filename

        log("\n" + "-" * 65)

        log(f"TASK {number}/{len(TASKS)}: {title}")

        log(f"Script: {filename}")

        log("-" * 65)

        task_start = time.time()

        try:

            subprocess.run(

                [
                    sys.executable,
                    str(script_path)
                ],

                cwd=str(PROJECT_ROOT),

                check=True

            )

            duration = time.time() - task_start

            successful_tasks += 1

            log(f"STATUS: SUCCESS")

            log(
                f"Execution time: "
                f"{duration:.2f} seconds"
            )

            # Delay between web extraction tasks

            if number < 5:

                time.sleep(3)

        except subprocess.CalledProcessError as error:

            failed_tasks += 1

            log("STATUS: FAILED")

            log(f"Exit code: {error.returncode}")

            log(f"Failed script: {filename}")

            log(
                "Pipeline stopped to prevent "
                "processing incomplete data."
            )

            break

        except Exception as error:

            failed_tasks += 1

            log("STATUS: FAILED")

            log(
                f"Error type: "
                f"{type(error).__name__}"
            )

            break


    # ======================================
    # 5. FINAL PIPELINE SUMMARY
    # ======================================

    total_time = time.time() - start_time

    log("\n" + "=" * 65)

    log("FINAL PIPELINE SUMMARY")

    log("=" * 65)

    log(f"Total tasks: {len(TASKS)}")

    log(f"Successful tasks: {successful_tasks}")

    log(f"Failed tasks: {failed_tasks}")

    skipped_tasks = (
        len(TASKS)
        - successful_tasks
        - failed_tasks
    )

    log(f"Skipped tasks: {skipped_tasks}")

    log(
        f"Total execution time: "
        f"{total_time:.2f} seconds"
    )

    log(
        "Completed at: "
        + datetime.now().strftime(
            "%Y-%m-%d %H:%M:%S"
        )
    )

    if successful_tasks == len(TASKS):

        log("\nPIPELINE COMPLETED SUCCESSFULLY!")

        log("Research datasets updated.")

        log("Statistical insights generated.")

        log("AI intelligence report generated.")

        log("SQLite database updated and tested.")

        log("Dashboard data is ready.")

        log("\nLaunch the website using:")

        log("python -m streamlit run app.py")

        log(f"\nLog saved to: {LOG_FILE}")

        log("=" * 65)

        return 0

    else:

        log("\nPIPELINE DID NOT COMPLETE.")

        log(
            "Check the failed task "
            "before running again."
        )

        log(f"Log saved to: {LOG_FILE}")

        log("=" * 65)

        return 1


# ==========================================
# 6. START PROGRAM
# ==========================================

if __name__ == "__main__":

    sys.exit(main())
