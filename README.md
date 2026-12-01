# Midea UAE Operations – Business Intelligence & AI

A business intelligence and AI-assisted operations project for Midea UAE. The solution combines SQL Server business data, Power BI analytics, a Streamlit management dashboard, and n8n workflows using Google Gemini.

> **Project status:** This repository starter documents the work completed so far. Add the actual application source, Power BI file, exported n8n workflows, and approved SQL scripts before treating this repository as the complete source-code submission.

## Solution components

- **Microsoft SQL Server**
  - `Midea_UAE_BI`: operational and analytical source data.
  - `Midea_AI_Actions`: AI-generated reports and action records.
- **Power BI:** interactive business analytics.
- **Streamlit:** local management dashboard with executive, sales, fulfilment, inventory, after-sales, and AI-report pages.
- **n8n:** orchestration, scheduled reporting, AI-agent interactions, and operational workflows.
- **Google Gemini:** language-model support for business Q&A, analysis, and report generation.

## Business data

The current `Midea_UAE_BI` database contains these tables:

| Table | Rows reported during development | Purpose |
|---|---:|---|
| `dbo.Product_Master` | 120 | Product reference data |
| `dbo.Sales_Orders` | 3,800 | Sales order and fulfilment records |
| `dbo.Sales_Performance` | 1,799 | Actual sales and target performance |
| `dbo.Inventory_Snapshot` | 360 | Warehouse/product inventory snapshots |
| `dbo.After_Sales_Tickets` | 1,500 | After-sales service tickets |

Counts are the figures recorded during development and may change if the source data is refreshed.

## AI and automation capabilities

1. **Business data Q&A:** n8n AI Agent connected to a read-only SQL Server tool for retrieving business data.
2. **Intelligent business analysis:** instructions guide the agent to retrieve evidence, distinguish facts from possible causes, explain business impact, and recommend actions.
3. **Overdue-order follow-up:** a tested workflow created a follow-up task in `Midea_AI_Actions.dbo.Follow_Up_Tasks` for test order `ORD-000005`.
4. **Inventory shortage analysis:** SQL identifies products/warehouses below safety stock and Gemini prepares a consolidated analysis. Email delivery is not yet configured.
5. **Periodic operations report:** an AI-generated management report was saved in `Midea_AI_Actions.dbo.Operations_Reports` and displayed in Streamlit.

## Repository layout

```text
.
├── README.md
├── requirements.txt
├── .gitignore
├── .env.example
├── SECURITY.md
├── dashboard/
│   └── README.md
├── n8n_workflows/
│   └── README.md
├── sql/
│   └── README.md
├── documentation/
│   └── technical_architecture.md
└── evidence/
    └── README.md
```

Add the actual `app.py`, Power BI `.pbix`, n8n workflow JSON exports, approved SQL scripts, and screenshots to the relevant folders when ready.

## Run the Streamlit dashboard

The dashboard currently runs locally on the Windows development computer and connects to SQL Server. It is not automatically hosted by GitHub.

1. Install Python 3.10 or later (use the version tested in the project environment).
2. Install ODBC Driver 17 or 18 for SQL Server.
3. Copy the final dashboard source file into `dashboard/app.py` (or adjust the path to match the final repository layout).
4. Install dependencies:

   ```powershell
   python -m pip install -r requirements.txt
   ```

5. Configure a secure SQL Server connection for the local environment. Do not commit passwords or connection secrets.
6. Run:

   ```powershell
   python -m streamlit run dashboard/app.py
   ```

The exact connection settings depend on the deployment environment. The development version used Windows Integrated Authentication on the Windows computer.

## n8n workflows

Export the workflows from the n8n editor as JSON and place the sanitized exports in `n8n_workflows/`. Before committing, remove credential values, tokens, personal email addresses, and other secrets. n8n credential references may remain only if they do not expose secrets.

## Technical documentation

See [`documentation/technical_architecture.md`](documentation/technical_architecture.md).

## Important limitations and next steps

- The actual Streamlit Python source and Power BI `.pbix` file still need to be added to this repository.
- The four actual n8n workflow JSON exports still need to be exported and sanitized.
- Inventory alert email delivery is pending.
- Streamlit timed refresh and page-specific recommendations are planned enhancements and should only be marked complete after they are implemented and tested.
- A public live dashboard requires a separately configured hosting/tunnel solution. A GitHub repository alone does not host the local Streamlit application.

## Security

Review [`SECURITY.md`](SECURITY.md) before uploading files. Never commit database backups, real customer-level data, API keys, passwords, connection strings, or n8n credential secrets.
