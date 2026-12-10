# Security Policy

## Supported Versions

| Version | Supported |
|---------|-----------|
| 0.1.x   | ✅        |

## Reporting a Vulnerability

**Do not open a public GitHub issue for security vulnerabilities.**

Report privately via [GitHub Private Vulnerability Reporting](https://github.com/messeb/databricks-sql-ai-data-product/security/advisories/new).

Include:
- Description of the vulnerability
- Steps to reproduce
- Potential impact
- Suggested fix (if any)

We aim to respond within 48 hours and release a patch within 14 days for confirmed critical issues.

## Security Best Practices

- Keep credentials out of the repo. Databricks auth uses CLI profiles; LLM keys use the `LLM_API_KEY` environment variable.
- Dependabot is enabled for Python dependencies and GitHub Actions.
- The sample data is synthetic. Do not commit real customer data.
