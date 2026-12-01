# Security and data handling

This project connects to operational business data. Treat the repository as a software deliverable, not as a place to publish live business records.

## Never commit

- SQL Server usernames/passwords or full connection strings containing credentials.
- Gemini API keys, OAuth tokens, SMTP passwords, Gmail app passwords, or n8n secrets.
- n8n credential exports or credential data.
- Database backups (`.bak`, `.mdf`, `.ldf`) or raw production data extracts.
- Customer names, contact details, order-level personal information, or confidential business records unless explicitly approved for evaluator access.
- Screenshots that expose credentials, customer data, or internal network details.

## Before each commit

1. Review `git status`.
2. Inspect every new or modified file.
3. Search for terms such as `password`, `token`, `api_key`, `Authorization`, and `smtp`.
4. Use `.env.example` only for placeholder names and empty values.
5. Keep the repository private unless public access is explicitly required and all content is approved for publication.

## Database access

Use least-privilege SQL accounts. The development setup used a read-only login for the business database and a separate restricted login for action/report records. Do not publish their passwords or credential exports.

## If a secret is exposed

Revoke or rotate it immediately. Removing the value in a later commit does not remove it from Git history.
