# Security

This foundation targets a trusted self-hosted environment. Default Compose binding is 127.0.0.1. There is no account system, role model or per-user data isolation. Reads are public to anyone who can reach the server. Set ADMIN_TOKEN before exposing mutation endpoints; the UI accepts it under Settings and retains it in memory only. Use TLS and authentication/access controls at Nginx Proxy Manager for remote access. Do not expose an unprotected backend publicly.

Report vulnerabilities privately through GitHub's private vulnerability reporting if available; otherwise contact the repository owner before disclosing sensitive details. Do not put credentials or exploit data in a public issue.

Controls: same-origin checks for writes; optional constant-time bearer-token verification; fixed HTTPS source endpoints; policy checks on redirects; bounded requests; no execution of extracted formulas or source HTML; React escaping; SQL parameters; limited FTS grammar; single writer process lock; non-root read-only container, dropped capabilities, resource limits and health checks. Raw errors are not sent to ordinary users.

Limitations: no login/rate-limit gateway, data signatures or field-level conflict arbitration; upstream compromise can poison displayed facts. Source URLs and external artwork disclose requests to providers. Browser caches hold previously visited public records on that device. HTTP/raw revision history needs operator-managed disk monitoring and future retention controls. Host resource limits do not apply to native development. Never treat Documented data as experimentally verified.

Dependency audits are snapshots, not guarantees. Container OS vulnerability scanning is separate and must be included before a public production deployment. See docs/HANDOFF.md for actual checks run.
