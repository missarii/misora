#!/usr/bin/env bash
DIR="/home/missari/Missari's Work Schedule"
cd "$DIR"

# start Flask main app if not already running
if ! curl -s http://localhost:5000/ >/dev/null 2>&1; then
  nohup "$DIR/venv/bin/python" "$DIR/app.py" > "$DIR/server.log" 2>&1 &
  for i in $(seq 1 50); do
    if curl -s http://localhost:5000/ >/dev/null 2>&1; then break; fi
    sleep 0.2
  done
fi

# start Map-Planner backend (Koa) on port 5001 if not already running
if ! curl -s http://localhost:5001/api/projects >/dev/null 2>&1; then
  cd "$DIR/Map-Planner/backend"
  PORT=5001 nohup node server.js > "$DIR/Map-Planner/backend/server.log" 2>&1 &
  cd "$DIR"
  for i in $(seq 1 50); do
    if curl -s http://localhost:5001/api/projects >/dev/null 2>&1; then break; fi
    sleep 0.2
  done
fi

# start Map-Planner frontend (Vite) on port 3000 if not already running
if ! curl -s http://localhost:3000/ >/dev/null 2>&1; then
  cd "$DIR/Map-Planner/frontend"
  nohup npm run dev > "$DIR/Map-Planner/frontend/dev.log" 2>&1 &
  cd "$DIR"
  for i in $(seq 1 100); do
    if curl -s http://localhost:3000/ >/dev/null 2>&1; then break; fi
    sleep 0.2
  done
fi

# open main app
xdg-open http://localhost:5000/ >/dev/null 2>&1 &
