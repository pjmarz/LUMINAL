# [![LUMINAL](docs/media/banner.svg)](https://pjmarz.github.io/LUMINAL/)

**LUMINAL runs my home automation and scheduled jobs.** Four services share a Proxmox VM called Dev. Two connect devices around the house. The other two run workflows and watch for missed jobs.

[Project tour](https://pjmarz.github.io/LUMINAL/) · [Compose file](docker-compose.yml) · [Maintenance](#maintenance) · [Troubleshooting](#troubleshooting) · [History](#project-history)

## Service map

| Service | What it does |
| --- | --- |
| <img src="https://cdn.jsdelivr.net/gh/walkxcode/dashboard-icons/png/home-assistant.png" width="24" alt=""> [Home Assistant](https://www.home-assistant.io/) | Runs household automations and the Assist voice interface. |
| <picture><source media="(prefers-color-scheme: dark)" srcset="https://cdn.jsdelivr.net/gh/walkxcode/dashboard-icons/png/matter-light.png"><img src="https://cdn.jsdelivr.net/gh/walkxcode/dashboard-icons/png/matter.png" width="24" alt=""></picture> [Matter Server](https://github.com/matter-js/matterjs-server) | Connects Home Assistant to Matter devices on the local network. |
| <img src="https://cdn.jsdelivr.net/gh/walkxcode/dashboard-icons/png/n8n.png" width="24" alt=""> [n8n](https://n8n.io/) | Schedules workflows and reports the results of nightly Plex maintenance requests. |
| <picture><source media="(prefers-color-scheme: dark)" srcset="https://cdn.jsdelivr.net/gh/walkxcode/dashboard-icons/png/healthchecks-light.png"><img src="https://cdn.jsdelivr.net/gh/walkxcode/dashboard-icons/png/healthchecks.png" width="24" alt=""></picture> [Healthchecks](https://healthchecks.io/docs/self_hosted/) | Receives completion pings and alerts when a scheduled job goes quiet. |

## What are you trying to do?

| Task | Start here |
| --- | --- |
| Trace a device command or a nightly run | [Follow a workflow](https://pjmarz.github.io/LUMINAL/#workflows) |
| Check networking or persistent storage | [Architecture](#architecture) |
| Investigate a missed job or an unavailable device | [Troubleshooting](#troubleshooting) |
| Review the original Midnight tools | [Project history](#project-history) |

## Architecture

<details>
<summary><strong>Device discovery and networking</strong></summary>

Home Assistant and Matter Server share the VM’s network so local discovery can reach devices. Home Assistant serves its interface on port `8123` and connects to Matter Server on `5580`. n8n and Healthchecks use a Docker bridge. n8n listens on `5678`.

The base Compose file binds Healthchecks to loopback on `8001`. Dev adds a LAN binding and serves HTTPS privately through Tailscale Serve on `8443`. The startup unit waits for the LAN address before starting the existing container.

</details>

<details>
<summary><strong>Storage, secrets and recovery</strong></summary>

External Docker volumes keep Home Assistant configuration and history, Matter pairing data, n8n workflows and credentials, and the Healthchecks database across container replacement. Home Assistant mounts a local resolver file read-only. n8n mounts a shared directory at `/data/shared` and reads its encryption key and JWT secret from mounted files.

Keep the n8n encryption key with the recovery material. A workflow database alone cannot restore usable credentials. Healthchecks also reads its signing key from a file. Keep credentials, the resolver, the environment file and the local Compose override outside Git.

Healthchecks stores its database in `luminal_healthchecks_data`. The nightly backup exports a private SQLite snapshot as `restic-staging/healthchecks.sqlite` and checks its integrity, foreign keys and schema. Restore it with Healthchecks stopped, in an isolated volume with the expected ownership. Verify checks and schedules before enabling outbound notifications.

</details>

<details>
<summary><strong>Deployment reference · December 2026</strong></summary>

The December 6 deployment record lists Home Assistant 2026.12.0, Matter Server 1.6.1, n8n 3.4.4 and Healthchecks 5.0.3. Check the effective images on Dev before planning an update. The base Compose tags alone do not identify a locally patched build.

</details>

## Maintenance

This repository documents a running system. Dev supplies external volumes, private settings and locally built images. Its override pins Home Assistant, Matter Server and n8n. Healthchecks uses a versioned upstream image.

| Entry point | Purpose |
| --- | --- |
| [Compose configuration](docker-compose.yml) | Review services, mounts, networks and secret references. |
| [Rebuild helper](scripts/docker-rebuild.sh) | Use `--dry-run` to validate Compose and preview the plan. |
| [Healthchecks startup unit](scripts/luminal-healthchecks.service) | Waits for the LAN address, starts the container and follows Docker restarts. |

<details>
<summary><strong>Before an update</strong></summary>

Check effective image references with `docker compose config --images`. Inspect one service at a time with Dev’s protected updater. Keep the previous image and configuration backup until the replacement passes its application checks.

The whole-project helper refuses changes while the Healthchecks unit is installed, including when it is stopped or disabled. An unavailable unit manager also blocks a rebuild. Use `scripts/docker-rebuild.sh --dry-run` for Compose validation only. Keep Healthchecks under its unit during maintenance.

For a single-service review on Dev, the n8n inspection command is

```sh
python3 /usr/local/lib/homelab-container-updates/updater.py \
  --project-dir /root/LUMINAL --service n8n
```

</details>

<details>
<summary><strong>Healthchecks after a reboot</strong></summary>

The LAN override uses `restart: "no"` for Healthchecks so systemd controls startup. For a rebuild, stop the unit before recreating the container with `docker compose create healthchecks`. Check that the unit and the published LAN binding refer to the same reserved address. Start the unit, then confirm the web interface and a scheduled ping.

</details>

## Troubleshooting

<details>
<summary><strong>Home Assistant and Matter</strong></summary>

For a missing device, check local discovery, the Matter Server connection and the saved fabric before changing pairings. For voice issues, check the Assist conversation agent independently. Bilbo uses OpenAI Conversation.

In December 2026, Amazon returned HTTP 503 for communications preferences even though token refresh succeeded. A local Home Assistant image with a patched Alexa Devices library restored 26 controls across 10 devices. Before replacing that image, check the bundled library and verify announcements, communications and Drop In after restart.

[Review the Alexa Devices patch →](https://github.com/chemelli74/aioamazondevices/pull/1325)

</details>

<details>
<summary><strong>n8n and Plex Butler</strong></summary>

The nightly workflow asks HELIOS and VENUS to run Plex Butler and posts both responses together in Discord. A separate workflow reports execution failures. If the report is missing, start with the n8n execution history. An accepted request confirms delivery. Check each Plex server separately for completion.

</details>

<details>
<summary><strong>Healthchecks</strong></summary>

Compare the job’s last successful run with its latest ping and grace period. A job can finish while the ping fails. If the dashboard itself is unavailable, check the startup unit, LAN address and local binding before investigating remote access.

</details>

## Project history

**December 2026 · Midnight moved to a separate project.** LUMINAL retired Open WebUI, Ollama, Qdrant, SearXNG and four model initialization jobs. The original media assistant tools remain here as historical source.

[Tool builder](midnight/build_tools.py) · [Self-tests](midnight/_selftest.py) · [Changelog](CHANGELOG.md) · [License](LICENSE)
