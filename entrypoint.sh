#!/bin/sh
python3 render.py
(cd public && python3 -m http.server 8080) &
while true; do
  sleep 3600
  python3 render.py || true
done
