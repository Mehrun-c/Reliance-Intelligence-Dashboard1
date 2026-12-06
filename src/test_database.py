
import sqlite3
import pandas as pd

from pathlib import Path


# ----------------------------------------
# 1. Locate the database
# ----------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DB_PATH = (
    PROJECT_ROOT
    / "data"
    / "reliance_intelligence.db"
)

if not DB_PATH.exists():
    raise FileNotFoundError("Database not found.")

connection = sqlite3.connect(DB_PATH)

print("Database connected successfully!")


# ----------------------------------------
# 2. Create a reusable query function
# ----------------------------------------

def run_query(title, query, params=()):

    print("\n" + "=" * 60)

    print(title)

    print("=" * 60)

    result = pd.read_sql_query(
        query,
        connection,
        params=params
    )

    print(result.to_string(index=False))

    return result


try:

    # ------------------------------------
    # 3. Retrieve company information
    # ------------------------------------

    run_query(
        "COMPANY OVERVIEW",
        """
        SELECT company_name, founder, chairman, motto
        FROM company_profile
        """
    )


    # ------------------------------------
    # 4. Display board members
    # ------------------------------------

    run_query(
        "BOARD OF DIRECTORS",
        """
        SELECT name, designation
        FROM leadership
        """
    )


    # ------------------------------------
    # 5. Analyze leadership distribution
    # ------------------------------------

    run_query(
        "LEADERSHIP DISTRIBUTION",
        """
        SELECT
            designation,
            COUNT(*) AS total_members,
            ROUND(
                COUNT(*) * 100.0 /
                (SELECT COUNT(*) FROM leadership),
                2
            ) AS percentage
        FROM leadership
        GROUP BY designation
        ORDER BY total_members DESC
        """
    )


    # ------------------------------------
    # 6. Display business segments
    # ------------------------------------

    run_query(
        "BUSINESS SEGMENTS",
        """
        SELECT segment_name
        FROM business_segments
        """
    )


    # ------------------------------------
    # 7. Analyze corporate structure
    # ------------------------------------

    run_query(
        "CORPORATE STRUCTURE",
        """
        SELECT
            relationship_type,
            COUNT(*) AS total_companies,
            ROUND(
                COUNT(*) * 100.0 /
                (SELECT COUNT(*) FROM subsidiaries),
                2
            ) AS percentage
        FROM subsidiaries
        GROUP BY relationship_type
        ORDER BY total_companies DESC
        """
    )


    # ------------------------------------
    # 8. Search related companies
    # ------------------------------------

    search_keyword = "Jio"

    run_query(
        "COMPANY SEARCH: JIO",
        """
        SELECT company_name, relationship_type
        FROM subsidiaries
        WHERE company_name LIKE ?
        ORDER BY company_name
        LIMIT 10
        """,
        (f"%{search_keyword}%",)
    )


    # ------------------------------------
    # 9. Display research sources
    # ------------------------------------

    run_query(
        "RESEARCH SOURCES",
        """
        SELECT source_name, date_accessed
        FROM sources
        """
    )


    # ------------------------------------
    # 10. Retrieve AI report information
    # ------------------------------------

    run_query(
        "AI INSIGHTS INFORMATION",
        """
        SELECT
            ai_provider,
            ai_model,
            generated_at,
            review_status,
            LENGTH(ai_generated_insights)
                AS report_characters
        FROM ai_insights
        """
    )


    print("\n" + "=" * 60)

    print("All database queries executed successfully!")

    print("=" * 60)


finally:

    connection.close()

    print("Database connection closed.")
