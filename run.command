#!/bin/bash
# Lanceur double-clic (macOS) du Studio de Clonage Vocal.
# Se place dans le dossier du script, active le venv et démarre le serveur web.

cd "$(dirname "$0")" || exit 1

VENV="./voice-clone"

if [ ! -x "$VENV/bin/python" ]; then
  echo "⚙️  Création de l'environnement Python (première fois)…"
  PY=$(command -v python3.10 || command -v python3.11 || command -v python3)
  "$PY" -m venv "$VENV"
  "$VENV/bin/pip" install --upgrade pip
  "$VENV/bin/pip" install -r requirements.txt
fi

echo "🎙️  Démarrage du Studio de Clonage Vocal…"
"$VENV/bin/python" server.py &
SERVER_PID=$!

# Ouvre le navigateur après un court délai
sleep 2
open "http://127.0.0.1:8000"

wait $SERVER_PID
