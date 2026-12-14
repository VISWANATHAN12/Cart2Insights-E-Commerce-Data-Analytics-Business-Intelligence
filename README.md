# Cart2Insights — Decoding E-Commerce Performance

An end-to-end e-commerce data analytics and business intelligence project using the Olist Brazilian e-commerce dataset. The project combines Python-based data preparation and exploratory analysis, MySQL-based querying, statistical analysis, and an interactive Streamlit dashboard to examine sales, customers, sellers, delivery performance, and customer reviews.

> **Project focus:** Convert raw, related e-commerce data into structured analysis and business insights using Python, SQL, statistics, and data visualisation.

## 1. Project Objective

The objective of Cart2Insights is to understand e-commerce performance by answering practical business questions, including:

- How do order value and sales patterns change over time?
- Which product categories and sellers contribute most to order value and sales activity?
- Where are customers located, and how do their purchasing patterns differ?
- How often are orders delivered late, and how does delivery performance relate to review scores?
- What do customer reviews and payment patterns tell us about the customer experience?

## 2. Dataset

This project uses the **Olist Brazilian E-Commerce Public Dataset**, which contains related CSV data about customers, orders, order items, products, sellers, payments, reviews, and supporting information.

The data is analysed across related tables. The original dataset contains multiple records per order in some tables (for example, order items and payments), so the analysis uses appropriate grouping and aggregation to avoid unintended double counting.

**Data files are not necessarily included in this repository.** If a dataset file is too large for GitHub's browser uploader or is not committed to the repository, obtain the dataset from its original source and place the files in the appropriate `data/` subfolders before running the workflow. Do not upload database passwords, access tokens, or other credentials.

## 3. Tools and Technologies

| Tool / technology | How it is used |
|---|---|
| Python | Data preparation, feature creation, analysis, and dashboard integration |
| Pandas and NumPy | Loading, cleaning, transforming, merging, and aggregating data |
| Matplotlib and Seaborn | Exploratory data analysis and visualisation |
| Jupyter Notebook | Organising the analysis workflow into documented steps |
| MySQL | Relational data storage and SQL-based business analysis |
| SQL | Filtering, aggregation, joins, subqueries, CTEs, and window functions |
| Streamlit | Interactive dashboard application |
| Plotly | Interactive charts in the dashboard |
| Git and GitHub | Version control and project documentation |

## 4. Project Workflow and Methodology

1. **Data understanding:** Load the CSV files and inspect their rows, columns, data types, table relationships, and basic distributions.
2. **Data quality assessment:** Check missing values, duplicate records, inconsistent data types, and date fields. Handle issues according to the meaning and use of each field.
3. **Data cleaning and preparation:** Standardise relevant columns, convert date fields to appropriate formats, and prepare related tables for analysis.
4. **Data integration and feature engineering:** Merge related datasets where required and derive analysis fields such as item value, delivery duration, delivery difference, and customer order frequency.
5. **Exploratory data analysis:** Use Python to examine sales, product categories, customer locations, seller activity, order status, delivery patterns, and reviews.
6. **SQL analysis:** Store the prepared relational data in MySQL and use SQL queries to answer business questions.
7. **Statistical analysis:** Apply hypothesis tests to examine selected relationships in the data, interpret p-values, and consider test assumptions and effect sizes.
8. **Dashboard development:** Connect the Streamlit application to MySQL and present key metrics, query results, and interactive visualisations.

## 5. SQL Skills Applied

The SQL analysis uses:

- `SELECT`, `WHERE`, and `ORDER BY` to retrieve, filter, and sort records.
- Aggregate functions including `COUNT`, `SUM`, and `AVG` to calculate business metrics.
- `GROUP BY` and `HAVING` to summarise and filter grouped results.
- Joins to combine customer, order, item, product, seller, payment, and review information.
- Subqueries and Common Table Expressions (CTEs) to organise multi-step analysis.
- Window functions to rank and compare customers, sellers, and products.

## 6. Dashboard Sections

The Streamlit dashboard is organised into seven sections:

1. **Business Overview** — headline business metrics and order-status distribution.
2. **Sales Analysis** — monthly order value, category performance, top-selling product records, and state-level sales.
3. **Customer Analysis** — customer distribution, spending patterns, single-order versus repeat-order customers, and top customers.
4. **Seller & Product Analysis** — seller activity, seller order value, product/category performance, and seller review performance.
5. **Delivery Analysis** — delivery duration, on-time versus delayed orders, location-level delivery performance, and delivery-date difference by review score.
6. **Customer Experience** — review-score distribution, reviews by category, and review patterns alongside delivery performance.
7. **Business Insights** — interpretation of key observations and practical business recommendations.

## 7. Key Findings

The following figures are from the project's analysed dataset and current dashboard calculations. Monetary values are in Brazilian reais (R$).

### Dashboard metrics

| Metric | Result |
|---|---:|
| Total orders | 99,441 |
| Unique customers (`customer_unique_id`) | 96,096 |
| Sellers | 3,095 |
| Gross order value | R$15,843,553.24 |
| Average order value | R$159.33 |
| Average review score | 4.09 / 5 |

**Important revenue definition:** Gross order value is calculated as the sum of item price and freight value across order items and all order statuses. It should not be interpreted as net revenue, recognised revenue, profit, or revenue from delivered orders only.

### Statistical analysis

- **Delivery performance and review scores — Welch's two-sample t-test:** Orders delivered on time or early had an average review score of **4.29** (89,443 orders), while delayed orders had an average score of **2.27** (6,381 orders). The test result was statistically significant (**t = -100.7444, p < 0.001**). This indicates a strong association between delivery timing and review scores in this dataset; it does not establish that delay alone caused the lower scores.
- **Order value across product categories — one-way ANOVA:** The analysis included **98,019 order-category observations across 73 categories**. The test found a statistically significant difference among category means (**F = 151.8765, p < 0.001**), indicating that at least one category mean differs. However, Levene's test indicated unequal variances (**p < 0.001**), so the standard ANOVA result should be interpreted cautiously. Orders containing multiple categories can also contribute more than one observation, which is a limitation to consider when interpreting independence.
- **Payment method and grouped order status — chi-square test:** The analysis used **99,437 order-level observations**. It found a statistically significant association (**χ² = 234.7617, df = 8, p < 0.001**), but Cramér's V was **0.0344**, indicating that the association was very weak in practical terms.

## 8. Repository Structure

The repository is organised into the following main areas. The exact dataset files available locally may differ depending on which files have been added to GitHub.

```text
Cart2Insights/
├── data/
│   ├── raw/                 # Original dataset files, when available
│   └── cleaned/             # Prepared dataset files, when available
├── notebooks/               # Jupyter notebooks for the analysis workflow
├── streamlit/
│   ├── app.py                # Streamlit dashboard entry point
│   ├── database.py           # MySQL connection and connection checks
│   ├── queries.py            # SQL query functions used by the dashboard
│   └── utils.py              # Formatting and reusable dashboard functions
├── .streamlit/
│   └── secrets.toml          # Local database credentials (not committed)
├── .gitignore
├── requirements.txt
└── README.md
```

## 9. Setup and Run Instructions

### Prerequisites

- Python 3.10 or a compatible version supported by the packages in `requirements.txt`.
- MySQL Server.
- Git (optional, for cloning and version control).
- The project dataset files, stored locally in the expected `data/` locations or another location configured in the notebooks.

### A. Get the project

Clone the repository:

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd <YOUR_REPOSITORY_FOLDER>
```

Alternatively, download the repository as a ZIP file from GitHub and extract it.

### B. Create and activate a Python environment

On Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
pip install -r requirements.txt
```

If PowerShell blocks environment activation, use the Python executable inside `.venv` directly or follow your organisation's approved PowerShell execution policy.

### C. Prepare the MySQL database

1. Start MySQL Server and sign in using a local MySQL account.
2. Create the project database:

```sql
CREATE DATABASE cart2insights;
```

3. Import the prepared dataset tables into `cart2insights` using your preferred MySQL import method (for example, MySQL Workbench or `LOAD DATA LOCAL INFILE`, where enabled).
4. Ensure that the imported table names and columns match the SQL queries in `streamlit/queries.py`.

The database must be populated before the dashboard can display query results. This repository's application code does not include a database password.

### D. Configure database credentials locally

Create the folder `.streamlit` in the repository root if it does not already exist. Inside it, create `secrets.toml`:

```toml
[mysql]
host = "127.0.0.1"
port = 3306
user = "YOUR_MYSQL_USERNAME"
password = "YOUR_MYSQL_PASSWORD"
database = "cart2insights"
```

Replace the placeholders with your own local MySQL connection details. **Never commit `secrets.toml` or publish your database password.** The `.gitignore` file should exclude `.streamlit/secrets.toml`.

### E. Run the Streamlit dashboard

From the repository root, run:

```powershell
python -m streamlit run .\streamlit\app.py
```

Streamlit will display a local URL in the terminal. Open that URL in your browser to use the dashboard.

## 10. Limitations and Interpretation Notes

- Findings describe the records and observation period available in the Olist dataset; they should not automatically be generalised to all e-commerce businesses.
- Gross order value is a project-defined measure based on item price plus freight and includes all order statuses. It is not the same as net sales or profit.
- A customer with one recorded order is labelled a **single-order customer**, not necessarily a newly acquired customer, because the dataset's observation window does not establish the customer's full purchase history.
- Statistical significance does not necessarily imply a large or causal business effect. Effect size, test assumptions, sample construction, and practical context should also be considered.
- The ANOVA analysis has unequal group variances and potentially non-independent observations where an order contains multiple categories. Its result is therefore reported with these qualifications.

## 11. Future Improvements

- Add a repeatable data-import and validation script.
- Add automated checks for row counts, duplicate keys, missing values, and referential integrity after data loading.
- Add robust post-hoc category comparisons and alternative methods that account for unequal variances and clustered observations.
- Add dashboard filters for date range, order status, category, state, and seller.
- Improve deployment documentation and configure a managed database for shared access.

## 12. Author and Project

**Project:** Cart2Insights — Decoding E-Commerce Performance  
**Focus areas:** Data Analytics, Python, SQL, MySQL, Statistical Analysis, Streamlit, and Data Visualisation.

---

*This README documents the project workflow and the current analysis results. Update the setup instructions and findings whenever the repository structure, database schema, dashboard, or analysis changes.*
