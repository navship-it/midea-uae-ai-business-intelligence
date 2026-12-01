# n8n workflow exports

Export the actual workflows from the n8n editor as JSON and save sanitized copies here.

Expected workflow exports:

- `business_qa_agent.json` – Chat Trigger, AI Agent, Gemini model, and read-only SQL tool.
- `overdue_order_followup.json` – scheduled overdue-order retrieval and follow-up task creation.
- `inventory_shortage_alerts.json` – scheduled shortage retrieval and consolidated AI analysis; email delivery is pending configuration.
- `periodic_operations_report.json` – scheduled KPI retrieval, AI report generation, and SQL report storage.

## Export and sanitize

1. Open the workflow in n8n.
2. Use the workflow menu to download/export the workflow JSON.
3. Inspect the JSON before committing.
4. Remove secret values, personal data, and sensitive internal connection details.
5. Keep the credential names or placeholders only where safe and useful.

Do not create substitute JSON files and describe them as actual workflow exports. Only commit exports downloaded from the working n8n instance.
