# -*- coding: utf-8 -*-
"""Renova o token do Instagram (vale 60 dias) e imprime o novo token.

O workflow guarda o novo token no segredo IG_TOKEN usando o GH_PAT.
"""
import json
import os
import urllib.parse
import urllib.request

token = os.environ.get("IG_TOKEN", "").strip()
if not token:
    raise SystemExit("IG_TOKEN vazio.")
url = "https://graph.instagram.com/refresh_access_token?" + urllib.parse.urlencode(
    {"grant_type": "ig_refresh_token", "access_token": token})
with urllib.request.urlopen(url, timeout=60) as r:
    novo = json.loads(r.read().decode())["access_token"]
print(novo)
