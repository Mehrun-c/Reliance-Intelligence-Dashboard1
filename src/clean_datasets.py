
import pandas as pd
from pathlib import Path
from urllib.parse import urlparse

# Locate project folders
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"

CLEAN_DIR = DATA_DIR / "cleaned"

CLEAN_DIR.mkdir(exist_ok=True)

# Define required fields for each dataset
datasets = {
    "company_profile.csv": [
        "company_name",
        "industry",
        "founder",
        "chairman",
        "corporate_office",
        "website",
        "motto",
        "email",
        "phone"
    ],

    "leadership.csv": [
        "name",
        "designation",
        "source_url"
    ],

    "business_segments.csv": [
        "segment_name",
        "description",
        "source_url"
    ],

    "subsidiaries.csv": [
        "company_name",
        "relationship_type",
        "source_url"
    ],

    "sources.csv": [
        "source_name",
        "website_url",
        "information_collected",
        "date_accessed"
    ]
}

# Define unique record identifiers
unique_keys = {
    "company_profile.csv": ["company_name"],
    "leadership.csv": ["name"],
    "business_segments.csv": ["segment_name"],
    "subsidiaries.csv": [
        "company_name",
        "relationship_type"
    ],
    "sources.csv": ["website_url"]
}

report = []

cleaned_datasets = {}

total_before = 0

total_after = 0


# Function to display and record messages
def show(message):

    print(message)

    report.append(str(message))


# Function to validate URL format
def valid_url(value):

    if pd.isna(value):
        return False

    parsed = urlparse(str(value))

    return (
        parsed.scheme == "https"
        and parsed.hostname == "www.ril.com"
    )


show("=" * 60)

show("RELIANCE INTELLIGENCE - DATA CLEANING")

show("=" * 60)


# Process each dataset
for filename, required_columns in datasets.items():

    show("\n" + "=" * 60)

    show(f"CLEANING: {filename}")

    show("=" * 60)

    # Read original dataset
    df = pd.read_csv(
        DATA_DIR / filename,
        dtype=str,
        keep_default_na=False
    )

    rows_before = len(df)

    total_before += rows_before

    show(f"Original records: {rows_before}")

    # Remove extra spaces from all columns
    for column in df.columns:

        df[column] = (
            df[column]
            .str.strip()
            .str.replace(
                r"\s+",
                " ",
                regex=True
            )
        )

    # Convert empty values into missing values
    df = df.replace("", pd.NA)

    # Remove exact duplicate rows
    df = df.drop_duplicates()

    duplicates_removed = rows_before - len(df)

    show(
        f"Duplicates removed: {duplicates_removed}"
    )

    # Check required columns
    for column in required_columns:

        if column not in df.columns:

            raise ValueError(
                f"{filename}: Missing column {column}"
            )

        if df[column].isna().any():

            raise ValueError(
                f"{filename}: Missing required values "
                f"in {column}"
            )

    show("Required fields: PASSED")

    # Check that the dataset is not empty
    if df.empty:

        raise ValueError(
            f"{filename}: Dataset is empty."
        )

    # Check duplicate record identifiers
    keys = unique_keys[filename]

    normalized_keys = df[keys].apply(
        lambda column: column.str.casefold()
    )

    if normalized_keys.duplicated().any():

        raise ValueError(
            f"{filename}: Duplicate record identifiers."
        )

    show("Unique identifiers: PASSED")

    # Validate official website URLs
    for column in [
        "website",
        "website_url",
        "source_url"
    ]:

        if column in df.columns:

            if not df[column].apply(valid_url).all():

                raise ValueError(
                    f"{filename}: Invalid URL in {column}"
                )

    show("URL format validation: PASSED")

    # Validate company relationship categories
    if filename == "subsidiaries.csv":

        allowed_types = [
            "Subsidiary",
            "Associate/Joint Venture"
        ]

        if not df["relationship_type"].isin(
            allowed_types
        ).all():

            raise ValueError(
                "Invalid company relationship category."
            )

        show("Relationship validation: PASSED")

    # Validate source dates
    if filename == "sources.csv":

        dates = pd.to_datetime(
            df["date_accessed"],
            format="%Y-%m-%d",
            errors="coerce"
        )

        if dates.isna().any():

            raise ValueError(
                "Invalid source access date."
            )

        df["date_accessed"] = dates.dt.strftime(
            "%Y-%m-%d"
        )

        show("Date validation: PASSED")

    # Count remaining missing values
    missing_values = int(
        df.isna().sum().sum()
    )

    show(
        f"Optional missing values: {missing_values}"
    )

    # Reset row numbering
    df = df.reset_index(drop=True)

    rows_after = len(df)

    total_after += rows_after

    show(f"Cleaned records: {rows_after}")

    # Store validated dataset temporarily
    cleaned_datasets[filename] = df


# Save only after all datasets pass validation
for filename, df in cleaned_datasets.items():

    output_file = CLEAN_DIR / filename

    df.to_csv(
        output_file,
        index=False,
        encoding="utf-8-sig"
    )

    show(f"Saved: {output_file}")


# Display final summary
show("\n" + "=" * 60)

show("DATA CLEANING SUMMARY")

show("=" * 60)

show(f"Datasets cleaned: {len(datasets)}")

show(f"Records before cleaning: {total_before}")

show(f"Records after cleaning: {total_after}")

show(
    f"Total records removed: "
    f"{total_before - total_after}"
)

show("Validation status: PASSED")

show("Original datasets preserved.")

show("Data cleaning completed successfully!")


# Save cleaning report
report_file = DATA_DIR / "cleaning_report.txt"

report_file.write_text(
    "\n".join(report),
    encoding="utf-8"
)

print("\nCleaning report saved to:")

print(report_file)
