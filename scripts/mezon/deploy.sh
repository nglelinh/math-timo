#!/bin/bash
# usage: deploy.sh <repo_dir> <project>   build from a clean git export and direct-upload to Cloudflare Pages
set -e
R="$1"; P="$2"; B="/tmp/mzb/$P"
rm -rf "$B"; mkdir -p "$B"
git -C "$R" archive HEAD | tar -x -C "$B"
[ -f "$R/Gemfile.lock" ] && [ ! -f "$B/Gemfile.lock" ] && cp "$R/Gemfile.lock" "$B/"
cd "$B"
JEKYLL_ENV=production nice -n 15 bundle exec jekyll build --config _config.yml,_config.cloudflare.yml --quiet 2>&1 | grep -v "^\s*$" | tail -5
[ -f _site/index.html ] || { echo "BUILD FAILED"; exit 1; }
for p in 2026 students student-data grades private functions tests .dev.vars; do [ -e "_site/$p" ] && { echo "PRIVATE PATH IN _site: $p"; exit 1; }; done
# anything in _site that is gitignored in the real repo?
ign=$(cd "$R" && git ls-files --others --ignored --exclude-standard --directory | grep -vE "^(_site|\.jekyll-cache|\.sass-cache|vendor|node_modules|\.bundle|\.wrangler)/" | sed 's#/$##' || true)
for i in $ign; do [ -e "_site/$i" ] && { echo "GITIGNORED PATH IN _site: $i"; exit 1; }; done
echo "files: $(find _site -type f | wc -l | tr -d ' ')  size: $(du -sh _site | cut -f1)  big(>25MiB): $(find _site -type f -size +25M | wc -l | tr -d ' ')"
timeout 900 nice -n 10 npx --yes wrangler@latest pages deploy _site --project-name "$P" --branch main --commit-hash "$(git -C "$R" rev-parse HEAD)" --commit-message "deploy $(git -C "$R" rev-parse --short HEAD)" 2>&1 | grep -E "Success|Functions|routes|complete|rror|✘" | tail -6
