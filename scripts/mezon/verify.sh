#!/bin/bash
# usage: verify.sh <project> <lesson_path> [legacy_base]
# Pages come straight from the CDN (no Pages Function); only /auth/* runs a function.
P="$1"; L="$2"; LB="$3"; B="https://$P.pages.dev"
curl -s -o /dev/null -w "/ -> %{http_code}\n" "$B/"
curl -s -o /dev/null -w "lesson -> %{http_code} (expect 200; the gate is client-side)\n" -H "Accept: text/html" "$B$L"
curl -s "$B$L" | grep -q 'MEZON_GATED' && echo "lesson: gate script present" || echo "lesson: gate script MISSING"
curl -s -D - -o /dev/null "$B$L" | grep -qi '^set-cookie' && echo "lesson: unexpected Set-Cookie (function involved?)" || echo "lesson: no Set-Cookie"
if [ -n "$LB" ]; then curl -s -o /dev/null -w "legacy $LB$L -> %{http_code} %{redirect_url}\n" "$B$LB$L"; fi
loc=$(curl -s -o /dev/null -w "%{redirect_url}" "$B/auth/login?return=/")
python3 -c "import sys,urllib.parse as u;p=u.urlparse(sys.argv[1]);q=u.parse_qs(p.query);print('auth ->',p.netloc+p.path,q.get('redirect_uri'))" "$loc"
m=$(curl -s -o /dev/null -w "%{redirect_url}" "$loc")
case "$m" in *account.mezon.ai*) echo "mezon: redirect_uri ACCEPTED";; *redirect_uri*) echo "mezon: redirect_uri NOT REGISTERED";; *) echo "mezon: other -> ${m:0:120}";; esac
