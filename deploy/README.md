# Deployment entry points
Use the root Dockerfile and compose.yaml for a localhost-only PostgreSQL demonstration. See docs/SELF_HOSTING.md for operation and docs/CHECKPOINTS.md for gates. Production reverse proxy/TLS, tenant isolation, migrations, secrets, backups and load balancing are intentionally not supplied as production-ready. Never publish port 8000 on the Internet.
