#!/usr/bin/env bash
set -e
DIR="/home/missari/Missari's Work Schedule"
cd "$DIR"

# start server if not already running
if ! curl -s http://localhost:5000/ >/dev/null 2>&1; then
  nohup "$DIR/venv/bin/python" "$DIR/app.py" > "$DIR/server.log" 2>&1 &
  # wait for server to be ready
  for i in $(seq 1 50); do
    if curl -s http://localhost:5000/ >/dev/null 2>&1; then break; fi
    sleep 0.2
  done
fi

# open browser
xdg-open http://localhost:5000/ >/dev/null 2>&1 &
