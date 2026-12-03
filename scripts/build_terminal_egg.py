#!/usr/bin/env python3
"""Build the Pterodactyl-safe, single-line terminal egg startup."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EGG_PATH = ROOT / "egg-debian-ubuntu-terminal.json"

ESC = "\x1b"
startup = f'''CONTAINER_DIR="${{CONTAINER_DIR:-/home/container}}"; [ -d "$CONTAINER_DIR" ] || CONTAINER_DIR="$(pwd)"; cd "$CONTAINER_DIR" || {{ echo "FATAL: cannot enter container directory"; exit 1; }}; export HOME="$CONTAINER_DIR"; export TERM="${{TERM:-xterm-256color}}"; export PATH="$HOME/.local/bin:$PATH"; chmod 700 "$HOME" 2>/dev/null || true; [ -f "$HOME/.bashrc" ] || printf '%s\\n' 'export PS1="\\[\\e[1;32m\\]\\u@\\[\\e[1;36m\\]\\h\\[\\e[0m\\]:\\[\\e[1;34m\\]\\w\\[\\e[0m\\]\\$ "' >> "$HOME/.bashrc" 2>/dev/null; motd() {{ OS_NAME=$( . /etc/os-release 2>/dev/null; echo "$PRETTY_NAME" ); [ -n "$OS_NAME" ] || OS_NAME=Linux; KERNEL=$(uname -r); CORES=$(nproc 2>/dev/null || echo 1); MEM_MB=$(awk '/MemTotal/{{printf "%d", $2/1024}}' /proc/meminfo 2>/dev/null || echo 0); printf '\\n{ESC}[1;36m+--------------------------------------------------------------+{ESC}[0m\\n'; printf '{ESC}[1;36m| {ESC}[1;37m%-60.60s{ESC}[1;36m |{ESC}[0m\\n' " Linux Terminal - $OS_NAME"; printf '{ESC}[1;36m+--------------------------------------------------------------+{ESC}[0m\\n'; printf '{ESC}[1;36m| {ESC}[0m%-60.60s{ESC}[1;36m |{ESC}[0m\\n' " kernel   : $KERNEL"; printf '{ESC}[1;36m| {ESC}[0m%-60.60s{ESC}[1;36m |{ESC}[0m\\n' " user      : uid=$(id -u) gid=$(id -g)"; printf '{ESC}[1;36m| {ESC}[0m%-60.60s{ESC}[1;36m |{ESC}[0m\\n' " cores/ram : $CORES vCPU / $MEM_MB MB"; printf '{ESC}[1;36m| {ESC}[0m%-60.60s{ESC}[1;36m |{ESC}[0m\\n' " home      : $HOME"; printf '{ESC}[1;36m| {ESC}[0m%-60.60s{ESC}[1;36m |{ESC}[0m\\n' " disk      : $(df -h "$HOME" | awk 'NR==2{{print $2" total, "$4" free"}}')"; printf '{ESC}[1;36m+--------------------------------------------------------------+{ESC}[0m\\n'; printf ' Type commands directly in this console. "exit" stops the server.\\n\\n'; }}; [ "${{SHOW_MOTD:-1}}" = "1" ] && motd; [ "${{RUN_STARTUP_SCRIPT:-1}}" = "1" ] && [ -f "$HOME/startup.sh" ] && {{ echo "[egg] running $HOME/startup.sh"; bash "$HOME/startup.sh"; }}; exec "${{SHELL_BIN:-bash}}" -i'''

if "\n" in startup or "}}" in startup or "\\033" in startup:
    raise ValueError("unsafe startup string")

egg = json.loads(EGG_PATH.read_text())
egg["startup"] = startup
egg["exported_at"] = "2026-12-03T12:09:38+00:00"
EGG_PATH.write_text(json.dumps(egg, ensure_ascii=True, indent=2) + "\n")
print(f"wrote {EGG_PATH.name}: {len(startup)} chars, {startup.count(chr(10))} newlines")
