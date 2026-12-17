#!/bin/bash
# usage: dl.sh name url   (saves into downloads/)
D="$(dirname "$0")/../downloads"
curl -sSL --ssl-no-revoke -m 240 -A "Mozilla/5.0 (Windows NT 10.0; Win64; x64)" -o "$D/$1" -w "%{http_code} %{size_download} %{content_type} $1\n" "$2"
