
import pandas as pd
import json
from pathlib import Path
from datetime import datetime

# Locate project folders
PROJECT_ROOT = Path(__file__).resolve().parent.parent

DATA_DIR = PROJECT_ROOT / "data"

CLEAN_DIR = DATA_DIR / "cleaned"

# Read cleaned datasets
company = pd.read_csv(
    CLEAN_DIR / "company_profile.csv"
)

leadership = pd.read_csv(
    CLEAN_DIR / "leadership.csv"
)

businesses = pd.read_csv(
    CLEAN_DIR / "business_segments.csv"
)

subsidiaries = pd.read_csv(
    CLEAN_DIR / "subsidiaries.csv"
)

sources = pd.read_csv(
    CLEAN_DIR / "sources.csv"
)

print("=" * 60)

print("RELIANCE INTELLIGENCE - ANALYTICAL INSIGHTS")

print("=" * 60)


# Company information
company_name = company.iloc[0]["company_name"]

founder = company.iloc[0]["founder"]

chairman = company.iloc[0]["chairman"]


# Calculate key performance indicators
total_board_members = len(leadership)

total_business_segments = len(businesses)

total_related_companies = len(subsidiaries)

total_sources = len(sources)

total_records = (
    len(company)
    + len(leadership)
    + len(businesses)
    + len(subsidiaries)
    + len(sources)
)


# Leadership distribution
leadership_counts = (
    leadership["designation"]
    .value_counts()
    .to_dict()
)

leadership_distribution = {}

for designation, count in leadership_counts.items():

    percentage = round(
        count / total_board_members * 100,
        2
    )

    leadership_distribution[designation] = {
        "count": int(count),
        "percentage": percentage
    }


# Company relationship distribution
relationship_counts = (
    subsidiaries["relationship_type"]
    .value_counts()
    .to_dict()
)

relationship_distribution = {}

for relationship, count in relationship_counts.items():

    percentage = round(
        count / total_related_companies * 100,
        2
    )

    relationship_distribution[relationship] = {
        "count": int(count),
        "percentage": percentage
    }


# Calculate subsidiary statistics
total_subsidiaries = int(
    relationship_counts.get("Subsidiary", 0)
)

total_associates = int(
    relationship_counts.get(
        "Associate/Joint Venture",
        0
    )
)

subsidiary_percentage = round(
    total_subsidiaries / total_related_companies * 100,
    2
)

associate_percentage = round(
    total_associates / total_related_companies * 100,
    2
)


# Calculate independent director statistics
independent_directors = int(
    leadership_counts.get(
        "Independent Director",
        0
    )
)

independent_percentage = round(
    independent_directors / total_board_members * 100,
    2
)


# Extract business segment names
business_names = (
    businesses["segment_name"]
    .tolist()
)


# Calculate data quality statistics
all_datasets = [
    company,
    leadership,
    businesses,
    subsidiaries,
    sources
]

total_cells = sum(
    df.size for df in all_datasets
)

missing_cells = sum(
    int(df.isna().sum().sum())
    for df in all_datasets
)

available_cells = total_cells - missing_cells

completeness = round(
    available_cells / total_cells * 100,
    2
)

duplicate_rows = sum(
    int(df.duplicated().sum())
    for df in all_datasets
)


# Generate analytical statements
analytical_insights = [
    (
        f"{company_name} has "
        f"{total_board_members} listed board members."
    ),

    (
        f"Independent directors account for "
        f"{independent_percentage}% of the listed board."
    ),

    (
        f"The official business overview lists "
        f"{total_business_segments} business segments."
    ),

    (
        f"The company relationship dataset contains "
        f"{total_related_companies} company records."
    ),

    (
        f"Subsidiaries account for "
        f"{subsidiary_percentage}% of the "
        f"listed company relationships."
    ),

    (
        f"Associates and joint ventures account for "
        f"{associate_percentage}% of the "
        f"listed company relationships."
    ),

    (
        f"The research dataset contains "
        f"{total_records} structured records "
        f"and {total_sources} primary source records."
    ),

    (
        f"Overall field completeness is "
        f"{completeness}%, including optional fields."
    ),

    (
        f"The cleaned datasets contain "
        f"{duplicate_rows} exact duplicate rows."
    )
]


# Organize all analytical information
insights = {

    "generated_at": datetime.now().isoformat(),

    "company_name": company_name,

    "founder": founder,

    "chairman": chairman,

    "key_metrics": {
        "total_board_members": total_board_members,
        "total_business_segments": total_business_segments,
        "total_related_companies": total_related_companies,
        "total_subsidiaries": total_subsidiaries,
        "total_associates_joint_ventures": total_associates,
        "total_sources": total_sources,
        "total_records": total_records
    },

    "leadership_distribution": leadership_distribution,

    "relationship_distribution": relationship_distribution,

    "business_segments": business_names,

    "data_quality": {
        "total_cells": int(total_cells),
        "available_cells": int(available_cells),
        "missing_cells": int(missing_cells),
        "completeness_percentage": completeness,
        "duplicate_rows": duplicate_rows
    },

    "analytical_insights": analytical_insights
}


# Save JSON file
json_file = DATA_DIR / "analytical_insights.json"

with open(
    json_file,
    "w",
    encoding="utf-8"
) as file:

    json.dump(
        insights,
        file,
        indent=4,
        ensure_ascii=False
    )


# Display key metrics
print("\n========== KEY METRICS ==========")

for key, value in insights["key_metrics"].items():

    label = key.replace("_", " ").title()

    print(f"{label}: {value}")


# Display analytical insights
print("\n========== ANALYTICAL INSIGHTS ==========")

for index, insight in enumerate(
    analytical_insights,
    start=1
):

    print(f"{index}. {insight}")


# Display data quality statistics
print("\n========== DATA QUALITY ==========")

for key, value in insights["data_quality"].items():

    label = key.replace("_", " ").title()

    print(f"{label}: {value}")


print("\nAnalytical insights generated successfully!")

print("JSON file saved to:", json_file)
