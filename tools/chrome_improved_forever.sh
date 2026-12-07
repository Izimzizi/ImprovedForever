#!/bin/sh
# Real Chrome (no automation flags, so Google sign-in works) with its own profile and a debug port.
# The chrome-improved-forever MCP attaches to it (--browserUrl). Sign in once; the profile keeps it.
PORT=9333
PROFILE="$HOME/.chrome-profiles/improved-forever"
if curl -s "http://127.0.0.1:$PORT/json/version" >/dev/null; then echo "already running on $PORT"; exit 0; fi
open -na "Google Chrome" --args --remote-debugging-port=$PORT --user-data-dir="$PROFILE" \
  --no-first-run --no-default-browser-check "https://www.curseforge.com/wow/addons/improved-forever/comments"
