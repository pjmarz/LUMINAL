<div align="center">
  <a href="https://github.com/pjmarz/LUMINAL">
    <img src="./docs/media/LUMINAL.apng" alt="LUMINAL" width="400">
  </a>
</div>

## Overview

LUMINAL runs home automation and scheduled workflows on the `dev` Proxmox VM. The base Compose file defines three services. Dev supplies the local image pins, settings, and persistent storage.

Dev deployment verified December 6, 2026.

| Service | Version | Network | Role |
| --- | --- | --- | --- |
| [Home Assistant](https://www.home-assistant.io/) | 2026.12.0 | Host network, TCP `8123` | Manages household devices and runs Assist. Bilbo uses `gpt-6-luna` with reasoning effort set to `none` through OpenAI Conversation. |
| [Matter Server](https://github.com/matter-js/matterjs-server) | 1.6.1 | Host network, TCP `5580` | Provides the local Matter connection for Home Assistant. |
| [n8n](https://n8n.io/) | 3.4.4 | Docker bridge, published TCP `5678` | Runs the nightly Plex Butler workflow for HELIOS and VENUS. The scheduled workflow sends a combined Discord report, and a separate workflow reports execution failures. |

Plex response codes show whether each server accepted the Butler request. Check Plex separately for maintenance completion.

## Midnight

The original LUMINAL deployment hosted Midnight in Open WebUI with local inference and tools for the [HELIOS](https://github.com/pjmarz/HELIOS) media stack. Midnight now runs in [Peter's Plexers](https://github.com/pjmarz/pplexers), which has its own Open WebUI and uses the OpenAI API. The [original Midnight tools](./midnight/README.md) and screenshots remain here as project history.

The retired Dev services were Open WebUI, Ollama, Qdrant, and SearXNG. The model initialization jobs were retired with Ollama.

## Configuration and updates

Home Assistant configuration and history, Matter state, and n8n workflows and credentials live in external named Docker volumes. Home Assistant mounts a local resolver file read-only. n8n mounts `shared/` at `/data/shared` and reads its encryption key and JWT secret from Docker-mounted files.

Dev keeps its `.env`, credentials, resolver file, and `docker-compose.override.yml` outside Git. The override pins all three locally built images and sets `pull_policy: never`. Run `docker compose config --images` to see the effective image references.

### Local Alexa Devices patch

Dev pins Home Assistant to `homelab/update-homeassistant:ha-dec4-alexa-comms`. The image applies the app-version change proposed in [aioamazondevices PR #1325](https://github.com/chemelli74/aioamazondevices/pull/1325) to the bundled `aioamazondevices` 18.0.4. Amazon was returning HTTP 503 for communications preferences while access-token refresh succeeded. The patch restored 26 communications, announcement, and Drop In controls across 10 devices. All 26 remained available after the December 4 Dev reboot.

Home Assistant updates require supervised validation on Dev. Before replacing its image, check whether the bundled library includes the upstream fix. Verify Alexa communications controls after the image change. Dev retains the previous image and a configuration backup for rollback.

### Update checks

On Dev, use the protected updater to inspect one service at a time:

```sh
python3 /usr/local/lib/homelab-container-updates/updater.py --project-dir /root/LUMINAL --service n8n
```

The updater keeps recovery material and verifies eligible deployments. See the [changelog](./CHANGELOG.md) for earlier versions and the [project showcase](./docs/index.html) for the original AI stack.
