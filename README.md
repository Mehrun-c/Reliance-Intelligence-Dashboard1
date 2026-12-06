
# Reliance Intelligence Dashboard

An AI-powered Company Intelligence and Analytics Dashboard developed as part of the Stage-X Space Data Analyst Practical Technical Assessment.

## Live Website

https://reliance-intelligence-dashboard1.streamlit.app/

## Project Overview

This project provides an interactive platform for exploring Reliance Industries Limited through automated web scraping, structured data processing, statistical analysis, artificial intelligence and interactive data visualizations.

The project uses publicly available information collected from the official Reliance Industries website.

## Project Objectives

- Automate company information collection.
- Extract and organize publicly available corporate data.
- Clean and validate collected datasets.
- Generate statistical and AI-powered insights.
- Store structured information in a SQLite database.
- Develop an interactive company intelligence dashboard.
- Deploy the dashboard as an accessible website.

## Key Findings

| Metric | Value |
|---|---:|
| Board Members | 14 |
| Business Segments | 6 |
| Related Companies | 292 |
| Subsidiaries | 272 |
| Associates and Joint Ventures | 20 |
| Research Sources | 7 |
| Structured Research Records | 320 |
| Database Records Including AI Report | 321 |
| Data Completeness | 75.19% |
| Duplicate Rows | 0 |

Research data was collected on December 6, 2026.
Subsidiary and associate information is based on the official list as of March 31, 2026.

## Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core programming |
| Requests | Web page retrieval |
| BeautifulSoup | HTML parsing and data extraction |
| Pandas | Data cleaning and analysis |
| Google Gemini AI | AI-generated business insights |
| SQLite | Database management |
| Plotly | Interactive charts and graphs |
| Streamlit | Dashboard and website development |
| Git | Version control |
| GitHub | Source code hosting |
| Streamlit Community Cloud | Website deployment |

## Project Architecture

Official Company Website
        |
        v
Automated Web Scraping
        |
        v
Raw CSV Datasets
        |
        v
Data Cleaning and Validation
        |
        v
Statistical Analysis
        |
        v
Google Gemini AI Processing
        |
        v
SQLite Database
        |
        v
Streamlit and Plotly Dashboard
        |
        v
Cloud Deployment

## Dashboard Features

### Overview

- Company profile
- Key performance indicators
- Leadership distribution
- Corporate structure visualization
- Research coverage
- Data completeness charts

### Leadership

- Board of directors
- Designation distribution
- Search and filtering
- Official director profile links
- CSV export

### Businesses

- Six major business segments
- Business descriptions
- Official business links
- Business category visualization

### Companies

- Subsidiaries and associates
- Corporate relationship analysis
- Interactive search and filtering
- Donut charts and treemaps
- CSV downloads

### AI Insights

- AI-generated executive summary
- Leadership and governance analysis
- Business diversification analysis
- Corporate structure insights
- Statistical findings
- Research limitations

### Data Quality

- Missing value analysis
- Dataset completeness
- Duplicate detection
- Dataset coverage
- Interactive quality visualizations

### Research Sources

- Official company information sources
- Source URLs
- Research access dates
- Downloadable source records

## Web Scraping Methodology

The project uses Python Requests and BeautifulSoup to retrieve and parse publicly available HTML content from the official Reliance Industries website.

The scraping scripts extract:

- Company profile
- Leadership information
- Business segments
- Subsidiaries
- Associates and joint ventures
- Research source information

Extracted information is stored in structured CSV files.

## Data Cleaning and Validation

The cleaning process includes:

- Removing unnecessary whitespace
- Handling missing values
- Checking duplicate records
- Validating required fields
- Validating source URL formats
- Checking corporate relationship categories
- Validating research dates

Missing optional information is preserved rather than replaced with fabricated values.

## Artificial Intelligence Integration

Google Gemini AI is integrated using the Google GenAI Python SDK.

AI model used:

gemini-3.5-flash-lite

The AI model receives structured company information and calculated statistical findings to generate a company intelligence report.

The generated report is stored in JSON format and in the SQLite database.

AI-generated conclusions require factual review.

The deployed dashboard displays the stored AI report and does not require a live API key.

## Database Structure

The SQLite database contains six tables:

| Table | Records |
|---|---:|
| company_profile | 1 |
| leadership | 14 |
| business_segments | 6 |
| subsidiaries | 292 |
| sources | 7 |
| ai_insights | 1 |
| Total | 321 |

Database integrity and SQL queries were tested successfully.

## Project Folder Structure

    Reliance-Intelligence-Dashboard1/
    |
    |-- .streamlit/
    |   |-- config.toml
    |
    |-- data/
    |   |-- cleaned/
    |   |-- company_profile.csv
    |   |-- leadership.csv
    |   |-- business_segments.csv
    |   |-- subsidiaries.csv
    |   |-- sources.csv
    |   |-- analytical_insights.json
    |   |-- ai_insights.json
    |   |-- reliance_intelligence.db
    |   |-- pipeline_log.txt
    |
    |-- src/
    |   |-- extract_company.py
    |   |-- extract_leadership.py
    |   |-- extract_businesses.py
    |   |-- extract_subsidiaries.py
    |   |-- track_sources.py
    |   |-- clean_datasets.py
    |   |-- generate_insights.py
    |   |-- generate_ai_insights.py
    |   |-- create_database.py
    |   |-- test_database.py
    |   |-- run_pipeline.py
    |
    |-- app.py
    |-- requirements.txt
    |-- .gitignore
    |-- .env.example
    |-- README.md

## Installation and Setup

Clone the repository:

```bash
git clone https://github.com/Mehrun-c/Reliance-Intelligence-Dashboard1.git
```

Navigate to the project directory:

```bash
cd Reliance-Intelligence-Dashboard1
```

Install the required libraries:

```bash
python -m pip install -r requirements.txt
```

Run the dashboard:

```bash
python -m streamlit run app.py
```

## Automated Data Pipeline

To regenerate the datasets and AI report, create a local .env file using .env.example as a reference and configure a valid Gemini API key.

Never commit the actual API key to GitHub.

Run the complete automation pipeline:

```bash
python src/run_pipeline.py
```

The pipeline performs 11 automated tasks covering data extraction, source tracking, inspection, cleaning, statistical analysis, AI report generation, database creation and database testing.

During local testing, all 11 tasks completed successfully.

## Challenges and Solutions

| Challenge | Solution |
|---|---|
| Complex HTML structure | BeautifulSoup selectors and structured extraction |
| Inconsistent website metadata | Extracted information from actual page content |
| Missing optional information | Preserved missing values without fabrication |
| AI model availability | Selected an available Gemini model |
| Database validation | Implemented record-count and integrity checks |
| API key security | Environment variables and Git ignore configuration |
| GitHub push protection | Removed the secret from commit history |
| Dashboard presentation | Interactive charts and top navigation |

## Research Limitations

- The dataset is a research snapshot and is not real-time.
- Some optional information was unavailable.
- Associates and joint ventures are grouped according to the official source.
- Data completeness does not independently establish factual accuracy.
- AI-generated insights require human verification.
- Financial performance and historical financial trends are outside the collected dataset.
- Future data refreshes depend on website availability, applicable access permissions and API availability.

## Primary Research Source

https://www.ril.com/

## Disclaimer

This project is developed for educational and technical assessment purposes using publicly available corporate information.

It is an independent research project and is not affiliated with or endorsed by Reliance Industries Limited.
