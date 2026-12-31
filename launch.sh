#!/usr/bin/env bash
DIR="/home/missari/Missari's Work Schedule"
cd "$DIR"

# start Flask main app (serves everything on port 5000) if not already running
if ! curl -s http://localhost:5000/ >/dev/null 2>&1; then
  nohup "$DIR/venv/bin/python" "$DIR/app.py" > "$DIR/server.log" 2>&1 &
  for i in $(seq 1 50); do
    if curl -s http://localhost:5000/ >/dev/null 2>&1; then break; fi
    sleep 0.2
  done
fi

# open browser
xdg-open http://localhost:5000/ >/dev/null 2>&1 &
