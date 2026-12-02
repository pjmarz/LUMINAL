<div align="center">
  <a href="https://github.com/pjmarz/LUMINAL">
    <img src="./docs/media/LUMINAL.apng" alt="LUMINAL" width="400">
  </a>
</div>

## Overview

LUMINAL runs home automation and scheduled workflows on a Proxmox VM. This repository documents the setup. The Compose project uses host-specific settings and existing Docker volumes.

| Service | Role |
| --- | --- |
| [Home Assistant](https://www.home-assistant.io/) | Manages household devices and runs Assist. Bilbo uses GPT-6 Luna with reasoning effort set to None through the OpenAI conversation integration. |
| [Matter Server](https://github.com/matter-js/matterjs-server) | Connects Home Assistant to Matter devices. Both services use host networking for discovery. |
| [n8n](https://n8n.io/) | Runs scheduled Plex Butler requests for HELIOS and VENUS and reports each server's response to Discord. A successful response confirms receipt of the request. |

## Midnight

The original LUMINAL deployment hosted Midnight in Open WebUI with local inference and tools for the [HELIOS](https://github.com/pjmarz/HELIOS) media stack. Midnight now runs in [Peter's Plexers](https://github.com/pjmarz/pplexers), which has its own Open WebUI and uses the OpenAI API. The [original Midnight tools](./midnight/README.md) and screenshots remain here as project history.

The retired Dev services were Open WebUI, Ollama, Qdrant, and SearXNG. The model initialization jobs were retired with Ollama.

## Configuration and updates

Persistent Home Assistant, Matter, and n8n data lives in external named Docker volumes. n8n reads its encryption key and JWT secret from Docker-mounted files.

Dev's Git-ignored `docker-compose.override.yml` pins the locally built images for Home Assistant, Matter Server, and n8n. It sets `pull_policy: never` so Compose uses the images already on the host. Run `docker compose config --images` to see which image references Compose will use.

On Dev, use the protected updater to inspect one service at a time:

```sh
python3 /usr/local/lib/homelab-container-updates/updater.py --project-dir /root/LUMINAL --service n8n
```

The updater keeps recovery material and verifies eligible deployments. See the [changelog](./CHANGELOG.md) for earlier versions and the [project showcase](./docs/index.html) for the original AI stack.
