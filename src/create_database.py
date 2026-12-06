
import sqlite3
import pandas as pd
import json

from pathlib import Path


# ----------------------------------------
# 1. Define project paths
# ----------------------------------------

PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"

CLEANED_DIR = DATA_DIR / "cleaned"

DB_PATH = DATA_DIR / "reliance_intelligence.db"

TEMP_DB_PATH = DATA_DIR / "reliance_temp.db"


# ----------------------------------------
# 2. Define datasets and table names
# ----------------------------------------

datasets = {
    "company_profile": "company_profile.csv",
    "leadership": "leadership.csv",
    "business_segments": "business_segments.csv",
    "subsidiaries": "subsidiaries.csv",
    "sources": "sources.csv"
}


# ----------------------------------------
# 3. Load cleaned datasets
# ----------------------------------------

tables = {}

for table_name, file_name in datasets.items():

    file_path = CLEANED_DIR / file_name

    if not file_path.exists():
        raise FileNotFoundError(file_path)

    df = pd.read_csv(file_path, dtype=str)

    tables[table_name] = df

    print(f"Loaded {table_name}: {len(df)} records")


# ----------------------------------------
# 4. Load AI-generated insights
# ----------------------------------------

with open(
    DATA_DIR / "ai_insights.json",
    "r",
    encoding="utf-8"
) as file:

    ai_data = json.load(file)

ai_record = {
    "company_name": ai_data["company_name"],
    "ai_provider": ai_data["ai_provider"],
    "ai_model": ai_data["ai_model"],
    "generated_at": ai_data["generated_at"],
    "source_statistics_generated_at":
        ai_data["source_statistics_generated_at"],
    "source_files": json.dumps(
        ai_data["source_files"]
    ),
    "review_status": ai_data["review_status"],
    "ai_generated_insights":
        ai_data["ai_generated_insights"]
}

tables["ai_insights"] = pd.DataFrame([ai_record])

print("AI insights loaded: 1 record")


# ----------------------------------------
# 5. Create SQLite database
# ----------------------------------------

print("\nCreating SQLite database...")

TEMP_DB_PATH.unlink(missing_ok=True)

connection = sqlite3.connect(TEMP_DB_PATH)

try:

    # Transfer datasets into database tables

    for table_name, df in tables.items():

        df.to_sql(
            table_name,
            connection,
            if_exists="replace",
            index=False
        )

        print(f"Created table: {table_name}")


    # ------------------------------------
    # 6. Create database indexes
    # ------------------------------------

    connection.execute("""
        CREATE UNIQUE INDEX idx_leadership_name
        ON leadership(name)
    """)

    connection.execute("""
        CREATE UNIQUE INDEX idx_business_name
        ON business_segments(segment_name)
    """)

    connection.execute("""
        CREATE INDEX idx_subsidiary_name
        ON subsidiaries(company_name)
    """)

    connection.execute("""
        CREATE INDEX idx_relationship_type
        ON subsidiaries(relationship_type)
    """)

    print("\nDatabase indexes created!")


    # ------------------------------------
    # 7. Verify database records
    # ------------------------------------

    print("\n" + "=" * 55)
    print("DATABASE VERIFICATION")
    print("=" * 55)

    total_records = 0

    for table_name, df in tables.items():

        cursor = connection.execute(
            f'SELECT COUNT(*) FROM "{table_name}"'
        )

        count = cursor.fetchone()[0]

        if count != len(df):
            raise ValueError(
                f"Record mismatch in {table_name}"
            )

        total_records += count

        print(f"{table_name:<25}: {count} records")


    # ------------------------------------
    # 8. Test database integrity
    # ------------------------------------

    integrity = connection.execute(
        "PRAGMA integrity_check"
    ).fetchone()[0]

    if integrity != "ok":
        raise RuntimeError(
            "Database integrity check failed."
        )

    connection.commit()

    print("-" * 55)

    print(f"Total database records: {total_records}")

    print("Database integrity: PASSED")

finally:

    connection.close()


# ----------------------------------------
# 9. Save verified database
# ----------------------------------------

TEMP_DB_PATH.replace(DB_PATH)

print("\nDatabase created successfully!")

print("Database location:", DB_PATH)

print(
    "Database size:",
    round(DB_PATH.stat().st_size / 1024, 2),
    "KB"
)

print("=" * 55)
