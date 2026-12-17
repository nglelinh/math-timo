#!/bin/bash
# usage: secrets.sh <project>   reads ~/.mezon-setup-tmp/{cid,cs}; new SESSION_SECRET per project
set -e
P="$1"; S=~/.mezon-setup-tmp
cat $S/cid | timeout 90 npx --yes wrangler@latest pages secret put MEZON_CLIENT_ID --project-name "$P" 2>&1 | grep -E "Success|rror" | tail -1
cat $S/cs | timeout 90 npx --yes wrangler@latest pages secret put MEZON_CLIENT_SECRET --project-name "$P" 2>&1 | grep -E "Success|rror" | tail -1
openssl rand -base64 48 | tr -d '\n' | timeout 90 npx --yes wrangler@latest pages secret put SESSION_SECRET --project-name "$P" 2>&1 | grep -E "Success|rror" | tail -1
