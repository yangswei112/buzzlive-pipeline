# 📡 Multi-Platform Live Streaming Analytics Pipeline (Shopee & TikTok)

An automated end-to-end data engineering pipeline that ingests exported live e-commerce streaming reports from **Shopee Seller Center** and **TikTok Seller Center** (landed on a local Windows filesystem and bridged into WSL2 Ubuntu), standardizes multi-platform schemas into a **SQL Server Medallion Data Warehouse (Bronze → Silver → Gold)**, replicates curated datasets into **Google BigQuery** and **Google Sheets** in parallel, and serves executive BI dashboards in **Looker Studio**.

---

## 🏗️ Architecture & Workflow

```text
[Shopee Seller Center]         [TikTok Seller Center]
  (Manual CSV/XLSX Export)       (Manual CSV/XLSX Export)
             │                              │
             └──────────────┬───────────────┘
                            ▼
          [Local Windows Landing Zone (C:\...)]
                            │  (Cross-OS Mount via /mnt/c/)
                            ▼
        [1. EXTRACT: Apache Airflow on WSL2 (@task)]
                            │
                            ▼
        [2. TRANSFORM: Pandas & Schema Alignment]
                            │
                            ▼
        [3. LOAD WAREHOUSE: SQL Server (Medallion)]
        ┌───────────────────┼───────────────────┐
        ▼                   ▼                   ▼
  [Bronze Layer]      [Silver Layer]      [Gold Layer]
   (Raw Landing)      (Filtered Data)     (BI Views)
                            │
               ┌────────────┴────────────┐
               ▼                         ▼
    [4a. Load to BigQuery]     [4b. Sync to Google Sheets]
     (Cloud Data Warehouse)     (`gspread` Batch Update)
               │                         │
               └────────────┬────────────┘
                            ▼
                 [5. BI & Visualization]
                    (Looker Studio)

Pipeline Stages

1. Local File Ingestion (extract_stage): Reads manual CSV/Excel exports downloaded from Shopee Seller Center and TikTok Seller Center into a designated Windows landing folder (C:\...), accessed natively from WSL2 Ubuntu via /mnt/c/ path mapping.

2. Cross-Platform Transformation (transform_stage): Cleans raw Seller Center exports in Python/Pandas, standardizes platform-specific column names (UserId/live_start vs. CreatorId/StartTime), handles numeric/datetime parsing, and outputs staging datasets.

3. Medallion Warehouse Loading (load_to_db): Executes stored procedures and batched parameterized updates across bronze, silver, and gold schemas in SQL Server (BuzzliveWarehouse) within atomic transactions.

4. Parallel Downstream Fan-Out (load_to_bigquery & load_silver_to_sheets): Once the Silver layer is committed, Airflow fans out concurrently to push curated metrics to Google Big Query and Google Sheets.

🛠️ Tech Stack

- Orchestration: Apache Airflow (TaskFlow API @dag / @task, pendulum Asia/Jakarta timezone scheduling) running on WSL2 Ubuntu

- Language & Processing: Python 3.12, Pandas, SQLAlchemy, pyodbc

- Data Warehouse: Microsoft SQL Server (BuzzliveWarehouse — bronze, silver, gold schemas)

- Reporting & Integration: Google Sheets and Big Query API (gspread, google-auth), Local Windows-to-WSL2 File Bridge (/mnt/c/)

- Security & Configuration: python-dotenv, Google Cloud IAM Service Accounts, Parameterized SQL Queries (? / :param)