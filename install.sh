#!/usr/bin/env bash
# Instala a skill para Claude Code, Codex e OpenCode. Uso: ./install.sh [claude|codex|opencode|all]
set -e
SRC="$(cd "$(dirname "$0")" && pwd)/skills/desfocar-dados-em-video"
alvo="${1:-all}"
inst() { mkdir -p "$1"; rm -rf "$1/desfocar-dados-em-video"; cp -r "$SRC" "$1/"; echo "Instalado em $1"; }
case "$alvo" in claude|all) inst "$HOME/.claude/skills";; esac
case "$alvo" in codex|all) inst "${CODEX_HOME:-$HOME/.codex}/skills";; esac
case "$alvo" in opencode|all) inst "${XDG_CONFIG_HOME:-$HOME/.config}/opencode/skills";; esac
