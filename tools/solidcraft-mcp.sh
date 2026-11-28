#!/bin/sh
# VoiceOS launches this over stdio. Its PATH is only /usr/bin:/bin.
CLI="/Users/zicongqu/.local/bin/solidcraft-cli"
PORT_FILE="/Users/zicongqu/Library/Application Support/SolidCraft/control/current.port"
PORT="27878"
if [ -f "$PORT_FILE" ]; then
  READ_PORT=$(tr -d '[:space:]' < "$PORT_FILE")
  if [ -n "$READ_PORT" ]; then
    PORT="$READ_PORT"
  fi
fi
exec "$CLI" mcp --connect "127.0.0.1:$PORT"
