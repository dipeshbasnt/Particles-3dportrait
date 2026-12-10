#!/bin/sh
# Optional: serves this folder at http://localhost:8000 (double-clicking index.html also works).
cd "$(dirname "$0")" || exit 1
echo "Smoke Portrait: open http://localhost:8000 in your browser. Press Ctrl+C to stop."
exec python3 -m http.server 8000 --bind 127.0.0.1
