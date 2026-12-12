<div align="center">
  <a href="https://github.com/pjmarz/LUMINAL">
    <img src="./docs/media/LUMINAL.apng" alt="LUMINAL" width="400">
  </a>
</div>

## Overview

LUMINAL runs home automation, scheduled workflows, and job monitoring on the `dev` Proxmox VM. Dev supplies the host-specific settings and persistent storage.

Dev deployment verified December 6, 2026.

| Service | Version | Network | Role |
| --- | --- | --- | --- |
| [Home Assistant](https://www.home-assistant.io/) | 2026.12.0 | Host network, TCP `8123` | Manages household devices and runs Assist. Bilbo uses `gpt-6-luna` with reasoning effort set to `none` through OpenAI Conversation. |
| [Matter Server](https://github.com/matter-js/matterjs-server) | 1.6.1 | Host network, TCP `5580` | Provides the local Matter connection for Home Assistant. |
| [n8n](https://n8n.io/) | 3.4.4 | Docker bridge, published TCP `5678` | Runs the nightly Plex Butler workflow for HELIOS and VENUS. The scheduled workflow sends a combined Discord report, and a separate workflow reports execution failures. |
| [Healthchecks](https://healthchecks.io/docs/self_hosted/) | 5.0.3 | Dev LAN and loopback `8001`, tailnet HTTPS `8443` | Monitors scheduled jobs by accepting completion pings. |

Plex response codes show whether each server accepted the Butler request. Check Plex separately for maintenance completion.

## Midnight

The original LUMINAL deployment hosted Midnight in Open WebUI with local inference and tools for the [HELIOS](https://github.com/pjmarz/HELIOS) media stack. Midnight now runs in [Peter's Plexers](https://github.com/pjmarz/pplexers), which has its own Open WebUI and uses the OpenAI API. The [original Midnight tools](./midnight/README.md) and screenshots remain here as project history.

The retired Dev services were Open WebUI, Ollama, Qdrant, and SearXNG. The model initialization jobs were retired with Ollama.

## Configuration and updates

Home Assistant configuration and history, Matter state, and n8n workflows and credentials live in external named Docker volumes. Home Assistant mounts a local resolver file read-only. n8n mounts `shared/` at `/data/shared` and reads its encryption key and JWT secret from Docker-mounted files.

Dev keeps its `.env`, credentials, resolver file, and `docker-compose.override.yml` outside Git. The override pins the locally built Home Assistant, Matter Server, and n8n images with `pull_policy: never`. Healthchecks uses a versioned upstream image in the base Compose file. Run `docker compose config --images` to see the effective image references.

### Healthchecks on Dev

- Healthchecks is reachable on Dev's tailnet through Tailscale Serve. Dev's local Compose override also binds its HTTP port to the home-network IP.
- Dev sets `HEALTHCHECKS_PORT`, `HEALTHCHECKS_URL`, `HEALTHCHECKS_ALLOWED_HOSTS`, and `LUMINAL_LAN_IP` in the ignored `.env`. Healthchecks loads its signing key from a Docker secret file. Initial administrator credentials are kept under `/etc/LUMINAL/secrets`.
- Healthchecks stores its database in `luminal_healthchecks_data`. The nightly backup exports a private SQLite snapshot as `restic-staging/healthchecks.sqlite` and checks its integrity, foreign keys and schema. Restore it with Healthchecks stopped, in an isolated volume with the expected ownership. Verify checks and schedules before enabling outbound notifications.
- On VM201, `luminal-healthchecks.service` starts the existing container once `ens18` has `192.168.4.155`. Use `systemctl start|stop|restart luminal-healthchecks` for routine operation. Stop the unit before Compose maintenance.
- For a rebuild, set `restart: "no"` for Healthchecks in the LAN-specific Compose override, run `docker compose create healthchecks`, install `scripts/luminal-healthchecks.service` in `/etc/systemd/system/`, then run `systemctl daemon-reload` and `systemctl enable --now luminal-healthchecks.service`. If the reserved IPv4 address changes, update both the service and the published LAN binding. Configure checks and alert destinations in the web UI.

### Local Alexa Devices patch

Dev pins Home Assistant to `homelab/update-homeassistant:ha-dec4-alexa-comms`. The image applies the app-version change proposed in [aioamazondevices PR #1325](https://github.com/chemelli74/aioamazondevices/pull/1325) to the bundled `aioamazondevices` 18.0.4. Amazon was returning HTTP 503 for communications preferences while access-token refresh succeeded. The patch restored 26 communications, announcement, and Drop In controls across 10 devices. All 26 remained available after the December 4 Dev reboot.

Home Assistant updates require supervised validation on Dev. Before replacing its image, check whether the bundled library includes the upstream fix. Verify Alexa communications controls after the image change. Dev retains the previous image and a configuration backup for rollback.

### Update checks

The whole-project helper refuses changes while the Healthchecks unit is installed, including when it is stopped or disabled. An unavailable unit manager also blocks a rebuild. Use `scripts/docker-rebuild.sh --dry-run` for Compose validation only. Keep Healthchecks under its unit during maintenance.

On Dev, use the protected updater to inspect one service at a time:

```sh
python3 /usr/local/lib/homelab-container-updates/updater.py --project-dir /root/LUMINAL --service n8n
```

The updater keeps recovery material and verifies eligible deployments. See the [changelog](./CHANGELOG.md) for earlier versions and the [project showcase](./docs/index.html) for the original AI stack.
