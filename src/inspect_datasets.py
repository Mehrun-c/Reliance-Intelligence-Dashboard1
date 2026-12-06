
import pandas as pd
from pathlib import Path

# Locate the project folder
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"

# List of datasets
datasets = [
    "company_profile.csv",
    "leadership.csv",
    "business_segments.csv",
    "subsidiaries.csv",
    "sources.csv"
]

report = []

total_records = 0


# Function to display and save information
def show(message):

    print(message)

    report.append(str(message))


show("=" * 60)

show("RELIANCE INTELLIGENCE - DATA QUALITY REPORT")

show("=" * 60)


# Inspect each CSV dataset
for filename in datasets:

    file_path = DATA_DIR / filename

    show("\n" + "=" * 60)

    show(f"DATASET: {filename}")

    show("=" * 60)

    # Check whether file exists
    if not file_path.exists():

        raise FileNotFoundError(
            f"Dataset not found: {filename}"
        )

    # Read CSV using Pandas
    df = pd.read_csv(
        file_path,
        dtype=str
    )

    # Count whitespace-only values as missing
    df = df.replace(
        r"^\s*$",
        pd.NA,
        regex=True
    )

    # Count rows and columns
    rows, columns = df.shape

    total_records += rows

    show(f"Total rows: {rows}")

    show(f"Total columns: {columns}")

    # Display column names
    show("\nColumn names:")

    for column in df.columns:

        show(f" - {column}")

    # Check missing values
    show("\nMissing values:")

    show(df.isna().sum().to_string())

    # Check duplicate rows
    duplicate_count = df.duplicated().sum()

    show(f"\nDuplicate rows: {duplicate_count}")

    # Display data types
    show("\nData types:")

    show(df.dtypes.to_string())

    # Display first three records
    show("\nFirst 3 records:")

    show(
        df.head(3).to_string(index=False)
    )

    # Leadership category analysis
    if filename == "leadership.csv":

        show("\nLeadership designation distribution:")

        show(
            df["designation"]
            .value_counts(dropna=False)
            .to_string()
        )

    # Subsidiaries category analysis
    if filename == "subsidiaries.csv":

        show("\nCompany relationship distribution:")

        show(
            df["relationship_type"]
            .value_counts(dropna=False)
            .to_string()
        )


# Display final summary
show("\n" + "=" * 60)

show("FINAL DATASET SUMMARY")

show("=" * 60)

show(f"Total datasets inspected: {len(datasets)}")

show(f"Total records inspected: {total_records}")

show("Data profiling completed successfully!")


# Save data quality report
output_file = DATA_DIR / "data_quality_report.txt"

output_file.write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("\nReport saved successfully:")

print(output_file)
