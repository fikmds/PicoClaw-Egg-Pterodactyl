# PicoClaw Egg Pterodactyl

Pterodactyl egg for running **[PicoClaw](https://github.com/sipeed/picoclaw)** as a Telegram-only AI assistant. Everything is configured from the panel **Startup** tab — the container writes its own `config.json`, prints a status report and connects to Telegram on boot.

- **Egg file:** [`egg-picoclaw-telegram.json`](egg-picoclaw-telegram.json)
- **Author:** Fik Project — fikxzmodss@gmail.com
- **License:** MIT

---

## Features

- One-click install: downloads the official PicoClaw release for `x86_64` or `arm64`
- Config generated at every start from panel variables — no manual JSON editing
- Telegram user whitelist (or open access with `ALLOW_ALL=1`)
- OpenAI-compatible providers: OpenAI, 9Router, OpenRouter, Ollama, LM Studio, vLLM, etc.
- Status report in the console: container path, model, API base, whitelist, workspace and folder permissions; secrets are masked
- Workspace auto-follows the container directory (`/home/container/.picoclaw/workspace`)
- Automatic cleanup of rotated `*.bak` config files, keeps the newest one
- Works on Pterodactyl 1.x and 2.x (Wings on Debian/Ubuntu)

## Requirements

- Pterodactyl panel with at least one working Wings node
- A Telegram bot token from [@BotFather](https://t.me/BotFather)
- Your Telegram user ID (send `/start` to [@userinfobot](https://t.me/userinfobot))
- An API key for an OpenAI-compatible endpoint (optional if the endpoint has no auth)

## Installation

1. **Import the egg**

   Panel → **Admin → Nests → Import Egg** → select `egg-picoclaw-telegram.json`.
   The egg is created in the nest you are viewing; variables and install script come with it.

2. **Create a server**

   **Admin → Servers → Create Server** → pick the imported egg.
   Suggested resources: **memory 512 MB**, **disk 1024 MB**, **CPU 100%**, no ports or allocations needed (the bot talks outbound only).

3. **Fill the Startup variables** (see table below). Minimum to boot:

   - `TELEGRAM_BOT_TOKEN`
   - `ALLOW_FROM`
   - `BASE_URL`
   - `MODEL_ID`
   - `API_KEY`

4. **Start the server.** The console shows a status report and then `Gateway starting - connecting to Telegram ...`. Send a message to your bot — it should answer.

Reinstalling the server re-runs the installer and re-downloads the binary at `PICOCLAW_VERSION`.

## Variables

| Variable | Default | Description |
|---|---|---|
| `PICOCLAW_VERSION` | `latest` | GitHub release tag (`v0.2.9`) or `latest`. Used only during install/reinstall. |
| `TELEGRAM_BOT_TOKEN` | — | Bot token from @BotFather. **Required.** |
| `ALLOW_FROM` | — | Comma-separated Telegram user IDs allowed to chat (`123456,789012`). |
| `ALLOW_ALL` | `0` | `1` = anyone may use the bot (ignores the whitelist), `0` = whitelist only. |
| `BASE_URL` | `https://api.openai.com/v1` | OpenAI-compatible endpoint written to `api_base`. |
| `MODEL_ID` | `gpt-4o-mini` | Model identifier at the provider. |
| `API_KEY` | — | Provider API key. Leave empty for unauthenticated endpoints. |
| `PROXY` | — | Optional proxy for the Telegram API, e.g. `socks5://host:port`. |
| `USE_MARKDOWN_V2` | `0` | Telegram MarkdownV2 formatting. |
| `MEDIA_GROUP_DELAY` | `0` | Delay (ms) when grouping album media. |
| `WORKSPACE_DIR` | *(empty)* | Agent workspace. Empty = auto `<container dir>/.picoclaw/workspace`. |
| `AUTO_CONFIG` | `1` | `1` = rewrite `config.json` from variables on every start, `0` = keep a hand-edited config. |
| `SHOW_STATUS` | `1` | Print the startup status report to the console. |

## What the startup does

The egg startup string runs on every boot:

1. Enters the container directory (`/home/container`, falls back to the current directory)
2. Resolves the workspace: `WORKSPACE_DIR` if set, otherwise `<container dir>/.picoclaw/workspace`, and creates `skills/ sessions/ state/ memory/ cron/`
3. Builds the Telegram `allow_from` list from `ALLOW_FROM` (or leaves it empty when `ALLOW_ALL=1`)
4. Writes `.picoclaw/config.json` from the variables, `chmod 600`, and prunes old `*.bak` rotations (keeps the newest per file)
5. Prints a status box (path, model, API base, whitelist, folders + permissions; keys are never printed) and saves a copy to `.picoclaw/logs/status.txt`
6. Fails fast if `./picoclaw` or `TELEGRAM_BOT_TOKEN` is missing
7. `exec ./picoclaw gateway`

Set `AUTO_CONFIG=0` (and `SHOW_STATUS=0` if you like) to fully manage `config.json` yourself.

## Layout in the container

```
/home/container
├── picoclaw                     # binary (installer)
└── .picoclaw
    ├── config.json              # generated at boot
    ├── .security.yml            # secrets written by PicoClaw
    ├── logs/
    │   ├── gateway.log
    │   └── status.txt           # copy of the startup report
    └── workspace/
        ├── AGENT.md  SOUL.md  USER.md
        ├── skills/  sessions/  state/  memory/  cron/
```

## Example providers

| Provider | `BASE_URL` | `MODEL_ID` |
|---|---|---|
| OpenAI | `https://api.openai.com/v1` | `gpt-4o-mini` |
| 9Router / gateway | `https://your-router.example/v1` | `provider/model-name` |
| OpenRouter | `https://openrouter.ai/api/v1` | `anthropic/claude-3.5-sonnet` |
| Ollama (LAN) | `http://10.0.0.5:11434/v1` | `llama3.1` |

## Troubleshooting

**Panel shows `starting` forever, console stays empty**
Wings does not always capture container stdout. Check the process instead: `.picoclaw/.picoclaw.pid` exists and `.picoclaw/logs/status.txt` is fresh, or look at panel CPU/RAM usage. The gateway usually runs fine.

**`409 Conflict: terminated by other getUpdates request`**
Another process polls the same bot token (a second server, a laptop, or a manual `getUpdates` probe). Stop the duplicate.

**`404 ... free period has ended` / `503` in `gateway.log`**
The configured model is no longer available on the provider. Change `MODEL_ID` (and `BASE_URL` if needed) and restart.

```
[egg] ERROR: TELEGRAM_BOT_TOKEN is empty
```

Set the token in the Startup tab, then restart.

**Config changes are ignored**
`AUTO_CONFIG` must be `1` (or you must edit `.picoclaw/config.json` yourself when it is `0`). PicoClaw also rewrites/normalizes its config on boot and keeps `.bak` copies; the egg prunes all but the newest.

**Bot ignores your messages**
Your Telegram user ID is not in `ALLOW_FROM`, or `ALLOW_ALL` is `0` with an empty whitelist (deny all).

**Reinstall fails downloading**
Check `PICOCLAW_VERSION`; `latest` needs the release asset `picoclaw_Linux_x86_64.tar.gz` (or `arm64`) to exist on the upstream releases page.

## Credits

- [PicoClaw](https://github.com/sipeed/picoclaw) by Sipeed — the agent runtime
- [Pterodactyl](https://pterodactyl.io) — panel and Wings
- Egg packaging and startup logic: Fik Project

## License

MIT — see [LICENSE](LICENSE).
