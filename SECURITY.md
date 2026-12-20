# Security policy

## Reporting a vulnerability
Please report privately through GitHub: **Security tab > Report a vulnerability** (a private security advisory).
Don't open a public issue for security problems. We'll acknowledge within a few days.

## In scope
- **Phone chat pairing:** anything that lets someone other than the paired owner get answers or run tools through
  Telegram or the Android app.
- **Power mode:** code that runs without the spoken yes, or steps that skip the risky-step confirmation.
- **The confirm list:** any way to send, delete, shut down or switch a high-power appliance without asking first.
- **Prompt injection:** text in an email, web page or document that makes Karen take a PC action, leak data, or
  bypass a confirmation.
- Secrets ending up in logs, the repo or a release zip.

## Out of scope
- Problems that need an attacker who already controls your Windows account.
- Vulnerabilities in third-party services or models (report those upstream).

## Good to know
Keys live in `.env` on your PC and must never be shared. Requests that use tools go only to private backends
(Groq with Zero Data Retention, OpenRouter with zero-data-retention providers); without either, they fall back to
your first configured backend. See the Privacy section of the README.
