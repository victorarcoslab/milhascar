# -*- coding: utf-8 -*-
"""Robô de postagem diária da Milhascar (roda no GitHub Actions, sem custo).

Escolhe o post do dia em site/posts/fila.json e publica pela API oficial do
Instagram. Não usa nenhuma IA: só lê a fila que já está pronta.

Variáveis de ambiente:
  IG_TOKEN    (obrigatório) token de acesso do Instagram (segredo do repositório)
  SITE_URL    endereço público do site, ex.: https://usuario.github.io/milhascar/
              (se vazio, é montado a partir do nome do repositório)
  FORCAR=1    publica mesmo se já houve post hoje
  POST_N      publica um post específico (número da fila), para testes
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FILA = os.path.join(RAIZ, "site", "posts", "fila.json")
CONFIG = os.path.join(RAIZ, "robo.json")
BRT = dt.timezone(dt.timedelta(hours=-3))
API = "https://graph.instagram.com"


def chamar(metodo, caminho, **params):
    url = API + caminho
    dados = urllib.parse.urlencode(params).encode()
    if metodo == "GET":
        req = urllib.request.Request(url + "?" + dados.decode())
    else:
        req = urllib.request.Request(url, data=dados, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=60) as r:
            return json.loads(r.read().decode())
    except urllib.error.HTTPError as e:
        corpo = e.read().decode(errors="replace")
        corpo = corpo.replace(params.get("access_token", "") or "§", "***")
        raise SystemExit(f"Erro da API do Instagram ({e.code}) em {caminho}: {corpo}")


def site_url():
    url = os.environ.get("SITE_URL", "").strip()
    if not url:
        repo = os.environ.get("GITHUB_REPOSITORY", "")
        if "/" not in repo:
            raise SystemExit("Defina SITE_URL.")
        dono, nome = repo.split("/", 1)
        url = f"https://{dono.lower()}.github.io/{nome}/"
    return url if url.endswith("/") else url + "/"


def main():
    token = os.environ.get("IG_TOKEN", "").strip()
    if not token:
        print("IG_TOKEN ainda não configurado. Nada foi postado.")
        return

    with open(FILA, encoding="utf-8") as fh:
        fila = json.load(fh)
    with open(CONFIG, encoding="utf-8") as fh:
        cfg = json.load(fh)

    hoje = dt.datetime.now(BRT).date()
    inicio = dt.date.fromisoformat(cfg["inicio"])
    if os.environ.get("POST_N"):
        idx = int(os.environ["POST_N"]) - 1
    else:
        if hoje < inicio:
            print(f"Postagens começam em {inicio}. Hoje é {hoje}.")
            return
        idx = (hoje - inicio).days % len(fila)
    post = fila[idx]

    eu = chamar("GET", "/me", fields="user_id,username", access_token=token)
    ig_id = eu["user_id"]
    print(f"Conta: @{eu.get('username')} | post nº {post['n']}")

    if os.environ.get("FORCAR") != "1" and not os.environ.get("POST_N"):
        ult = chamar("GET", f"/{ig_id}/media", fields="timestamp", limit=1, access_token=token)
        if ult.get("data"):
            ts = dt.datetime.strptime(ult["data"][0]["timestamp"], "%Y-%m-%dT%H:%M:%S%z")
            if ts.astimezone(BRT).date() == hoje:
                print("Já existe post hoje. Pulando para não repetir.")
                return

    imagem = site_url() + post["imagem"]
    print("Imagem:", imagem)
    cont = chamar("POST", f"/{ig_id}/media", image_url=imagem,
                  caption=post["legenda"], access_token=token)["id"]

    for _ in range(30):
        st = chamar("GET", f"/{cont}", fields="status_code", access_token=token).get("status_code")
        if st == "FINISHED":
            break
        if st in ("ERROR", "EXPIRED"):
            raise SystemExit(f"Instagram recusou a imagem (status {st}).")
        time.sleep(5)

    pub = chamar("POST", f"/{ig_id}/media_publish", creation_id=cont, access_token=token)
    print("Publicado! id:", pub.get("id"))


if __name__ == "__main__":
    sys.exit(main())
