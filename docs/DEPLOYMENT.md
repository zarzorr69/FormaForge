# Deployment and recovery

## Docker Compose / local ZimaOS-compatible deployment

No remote deployment is performed in this phase. The Compose service uses an ordinary OCI image, a persistent volume and configurable limits; it does not require privileged mode, GPU devices or host packages.

```bash
cp .env.example .env
# Edit .env for port, storage, limits and administrator token.
docker compose up -d --build
docker compose ps
```

Open http://localhost:7865. The container always listens on 7865 internally; `PORT` configures the published host port. Default `BIND_ADDRESS=127.0.0.1` is local-only. For trusted LAN access choose the intended LAN bind address and set ADMIN_TOKEN. Use a reverse-proxy access policy for any public exposure. Automatic sync starts on a fresh volume, so initial counts are zero until sources finish.

Defaults: CPU 1.0, memory 512m, PID limit 128, read-only root filesystem, /tmp 32 MB, no Linux capabilities, non-root UID/GID 10001, one Uvicorn worker. Resources and ports are configured in `.env`. `AUTO_SYNC=false` disables periodic work while manual sync remains available. Graceful stop permits an active short database transaction to finish; a killed source is retried idempotently after restart.

### Storage

`STORAGE_DIR=formaforge-data` uses the declared named volume. Set it to an **absolute existing directory** for a ZimaOS bind mount. Its owner must permit UID 10001 to write; prepare permissions deliberately for this directory only. The application never changes host-wide ownership. Persist the entire data directory for cache continuity; DB-only backups are sufficient for equipment recovery.

The image build pins base versions; deployments should additionally resolve/record image digests in their own release process. No image was published to a registry. Host architecture compatibility and real ZimaOS operation require testing on that device in a later authorized phase.

### Nginx Proxy Manager

Create a proxy host for your domain, forward scheme HTTP to the reachable FormaForge host/service and internal port 7865 (or published PORT), enable TLS and an appropriate access list. If NPM is another container, `127.0.0.1` inside it is not the host: place both services on a private shared Docker network and forward to `formaforge:7865`, or publish to a reachable private host address. Preserve Host and Origin headers. Do not expose tokens in URLs. PWA offline/install functionality requires HTTPS except on localhost. No base-path hosting support is claimed; use a dedicated origin.

## Health and logs

```bash
docker compose exec -T formaforge /app/backend/.venv/bin/python -c "import urllib.request; print(urllib.request.urlopen('http://127.0.0.1:7865/api/health').read().decode())"
docker compose logs --tail=100 formaforge
```

Docker health checks query SQLite-backed `/api/health`. Source errors do not make cached data unhealthy. The dashboard reports partial syncs separately. Logs expose exception types, not provider payloads or credentials. Logs rotate at 10 MB × 3 files.

## Backup

Use SQLite's online backup API, not an ordinary copy of an active WAL database:

```bash
docker compose exec -T formaforge /app/backend/.venv/bin/python -m app.cli backup --output /data/backups/formaforge-backup.db
```

Choose a new filename for every backup. Export it with `docker compose cp formaforge:/data/backups/formaforge-backup.db ./formaforge-backup.db`. It may contain copyrighted source content; keep backups private unless redistribution is permitted. Verify backups with SQLite `PRAGMA integrity_check` and periodically rehearse recovery.

## Restore

1. Stop FormaForge: `docker compose stop formaforge`.
2. Preserve the current data directory as a rollback copy. Validate the selected backup's integrity.
3. Replace `formaforge.db` in the mounted data directory with the backup, **with the service stopped**. Remove the old `formaforge.db-wal` and `formaforge.db-shm` belonging to the replaced DB; never mix old WAL files with a restored snapshot. Preserve owner UID 10001 for Docker.
4. Start: `docker compose start formaforge`. Startup applies forward migrations; verify health, counts and provenance.

For a named volume, use a temporary maintenance container mounted to that same volume to perform the stopped replacement. Do not run `docker compose down -v` unless intentionally deleting all stored data. Cache files are optional for restore and can be refetched when access is permitted.

Database revision/cache storage currently has no automatic retention pruning. Monitor disk use and rotate external backups. Restrict native processes with your service manager if running outside Compose.
