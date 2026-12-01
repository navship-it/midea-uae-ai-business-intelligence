# Technical Architecture – Midea UAE Operations BI and AI

## 1. Purpose

This document describes the architecture of the Midea UAE business intelligence and AI-assisted operations solution. It records the implemented design and identifies items that remain to be finalized for submission.

## 2. High-level architecture

```mermaid
flowchart TD
    A[Operational business data] --> B[(SQL Server: Midea_UAE_BI)]
    B --> C[Power BI dashboard]
    B --> D[Streamlit management dashboard]
    B --> E[n8n workflows]
    E --> F[Google Gemini model]
    F --> E
    E --> G[(SQL Server: Midea_AI_Actions)]
    G --> D
```

## 3. Main components

### Microsoft SQL Server

Two databases are used:

- `Midea_UAE_BI` contains the business data used for analytics and AI-assisted Q&A.
- `Midea_AI_Actions` stores workflow outputs, including follow-up tasks and generated management reports.

The business database includes product master, sales orders, sales performance, inventory snapshots, and after-sales tickets.

### Power BI

Power BI provides interactive business analytics across the operational data. The report includes executive KPIs and sales, fulfilment, inventory, and after-sales views.

### Streamlit

The Python Streamlit application provides a management-facing dashboard with six pages: Executive Overview, Sales Performance, Order Fulfilment, Inventory Management, After-Sales Service, and AI Management Report. It reads business data from SQL Server and displays the latest saved AI report and follow-up tasks.

The development version runs locally on Windows and uses `pyodbc` with Microsoft ODBC Driver 17 and Windows Integrated Authentication. A hosted deployment needs an appropriately secured database connectivity design.

### n8n

n8n orchestrates the agent and scheduled workflows:

- Chat-based business Q&A using an AI Agent and a read-only Microsoft SQL tool.
- Intelligent business analysis based on retrieved business data.
- Scheduled overdue-order follow-up task generation.
- Scheduled inventory shortage analysis.
- Scheduled consolidated operations report generation and storage.

The daily report workflow is configured for a 9:00 AM schedule in the workflow timezone. Production activation and reliable operation should be verified before claiming unattended daily execution.

### Google Gemini

Gemini Flash 3 Preview is configured as the language model for agent reasoning, analysis, and report generation. Model access and quotas are subject to the provider's availability and limits.

## 4. Data flow

### Business Q&A

1. A user submits a natural-language question through the n8n chat interface.
2. The AI Agent determines what business data is needed.
3. The SQL tool executes a read-only query against `Midea_UAE_BI`.
4. The agent explains the retrieved results and identifies unavailable information rather than inventing values.

### Overdue-order follow-up

1. A scheduled n8n workflow queries overdue, undelivered orders.
2. The AI Agent reviews each returned order and assigns a priority based on days overdue.
3. The SQL action tool writes a follow-up task to `Midea_AI_Actions.dbo.Follow_Up_Tasks`.
4. A test insertion was verified for order `ORD-000005`. The workflow's duplicate-prevention behavior and production schedule should be verified before activation.

### Inventory shortage analysis

1. n8n queries the latest valid inventory snapshot.
2. It identifies warehouse/product combinations where projected stock is below safety stock.
3. Gemini prepares a consolidated shortage analysis and recommendations.
4. Email delivery is not yet configured and must not be represented as completed.

### Periodic operations report

1. n8n retrieves consolidated sales, order, inventory, and after-sales KPIs.
2. Gemini generates a management report using the supplied SQL result.
3. The report is saved in `Midea_AI_Actions.dbo.Operations_Reports`.
4. Streamlit reads and displays the latest saved report.

## 5. Security and access design

The development setup used separate SQL logins and least-privilege database roles:

- A read-only SQL login for `Midea_UAE_BI`.
- A separate restricted read/write login for `Midea_AI_Actions`.

Credentials are stored in application/node credential configuration and must not be included in this repository. The Streamlit development connection used Windows Integrated Authentication on the local Windows machine.

## 6. Deployment and operational considerations

- SQL Server, n8n, and Streamlit must be running and reachable for the local solution to operate.
- The Streamlit local URL is not a public evaluator URL.
- GitHub stores source and documentation; it does not host the local Streamlit app.
- Public access requires a separate, secured hosting or tunnel configuration.
- Scheduled n8n workflows must be activated and tested in the intended timezone.
- Automatic Streamlit refresh and page-specific recommendation panels are enhancements to be documented as implemented only after verification.

## 7. Current verification status

| Area | Evidence/status |
|---|---|
| SQL Server source data | Databases and five business tables established |
| Power BI | Dashboard built |
| Streamlit | Six-page dashboard runs locally |
| AI Q&A | Agent and read-only SQL tool tested |
| Intelligent analysis | Agent instructions configured |
| Overdue follow-up | One test task inserted and verified |
| Inventory shortage analysis | SQL query and consolidated Gemini analysis configured; email pending |
| Periodic report | Report generated, saved, and displayed |
| Public dashboard hosting | Not yet configured |
| Workflow exports | Actual sanitized JSON exports still to be added |

## 8. Final submission items

Before final submission, add the actual Streamlit source code, Power BI `.pbix`, sanitized n8n workflow exports, exact approved SQL scripts, and screenshots of successful tests.
