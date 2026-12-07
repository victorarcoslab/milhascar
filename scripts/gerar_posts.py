# -*- coding: utf-8 -*-
"""Gera as imagens (1080x1350) e o arquivo fila.json a partir de conteudo.py.

Uso:  python scripts/gerar_posts.py
Saída: site/posts/img/NNN.jpg  e  site/posts/fila.json
"""
import json
import math
import os
import sys

from PIL import Image, ImageDraw, ImageFilter, ImageFont

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from conteudo import CHAMADA, HASHTAGS, POSTS  # noqa: E402

RAIZ = os.path.dirname(AQUI)
SAIDA_IMG = os.path.join(RAIZ, "site", "posts", "img")
SAIDA_FILA = os.path.join(RAIZ, "site", "posts", "fila.json")
F = os.path.join(AQUI, "fonts")

W, H = 1080, 1350
M = 90  # margem
BG = (17, 18, 20)
CARD = (32, 35, 41)
RED = (230, 51, 35)
WHITE = (242, 243, 245)
MUTED = (163, 168, 179)

ROTULO = {
    "dica": "DICA MILHASCAR",
    "mito": "MITO OU VERDADE?",
    "servico": "SERVIÇO",
    "frase": "",
    "checklist": "CHECKLIST",
    "pergunta": "VOCÊ SABIA?",
}


def fonte(nome, tam):
    return ImageFont.truetype(os.path.join(F, nome), tam)


def quebrar(draw, texto, f, largura):
    linhas, atual = [], ""
    for p in texto.split():
        teste = (atual + " " + p).strip()
        if draw.textlength(teste, font=f) <= largura:
            atual = teste
        else:
            if atual:
                linhas.append(atual)
            atual = p
    if atual:
        linhas.append(atual)
    return linhas


def caber(draw, texto, nome, largura, tam_max, tam_min, max_linhas):
    for tam in range(tam_max, tam_min - 1, -4):
        f = fonte(nome, tam)
        linhas = quebrar(draw, texto, f, largura)
        if len(linhas) <= max_linhas:
            return f, linhas, tam
    f = fonte(nome, tam_min)
    return f, quebrar(draw, texto, f, largura), tam_min


def fundo(variante):
    img = Image.new("RGB", (W, H), BG)
    glow = Image.new("RGB", (W, H), BG)
    g = ImageDraw.Draw(glow)
    cx, cy = [(W - 60, 120), (80, H - 200), (W - 100, H - 160), (120, 160)][variante % 4]
    for r in range(700, 0, -20):
        a = (1 - r / 700) ** 2
        cor = tuple(int(BG[i] + (RED[i] - BG[i]) * a * 0.45) for i in range(3))
        g.ellipse([cx - r, cy - r, cx + r, cy + r], fill=cor)
    img = Image.blend(img, glow.filter(ImageFilter.GaussianBlur(60)), 1.0)
    d = ImageDraw.Draw(img)
    # listras diagonais sutis
    for x in range(-H, W, 46):
        d.line([(x, H), (x + H, 0)], fill=(22, 23, 26), width=2)
    return img


def logo(d, x, y, escala=1.0, cor=RED):
    b = [int(36 * escala), int(26 * escala), int(16 * escala)]
    h = max(5, int(7 * escala))
    gap = int(6 * escala)
    for i, w in enumerate(b):
        x0 = x + b[0] - w
        yy = y + i * (h + gap)
        d.rounded_rectangle([x0, yy, x0 + w, yy + h], radius=h // 2, fill=cor)
    f = fonte("InterDisplay-Black.otf", int(44 * escala))
    tx = x + b[0] + int(12 * escala)
    ty = y - int(10 * escala)
    d.text((tx, ty), "MILHAS", font=f, fill=WHITE)
    d.text((tx + d.textlength("MILHAS", font=f), ty), "CAR", font=f, fill=cor)


def rodape(d, fundo_vermelho=False):
    y = H - 110
    d.line([(M, y), (W - M, y)], fill=(255, 255, 255) if fundo_vermelho else (46, 50, 58), width=2)
    f = fonte("Inter-SemiBold.otf", 30)
    d.text((M, y + 28), "@milhascar", font=f, fill=WHITE)
    t = "Orçamento pelo WhatsApp"
    d.text((W - M - d.textlength(t, font=f), y + 28), t, font=f, fill=WHITE if fundo_vermelho else MUTED)


def pilula(d, x, y, texto, cor_fundo=RED, cor_txt=WHITE):
    f = fonte("Inter-SemiBold.otf", 26)
    w = d.textlength(texto, font=f)
    d.rounded_rectangle([x, y, x + w + 44, y + 54], radius=27, fill=cor_fundo)
    d.text((x + 22, y + 11), texto, font=f, fill=cor_txt)
    return y + 54


def check(d, x, y, n, tam=56):
    d.ellipse([x, y, x + tam, y + tam], fill=RED)
    f = fonte("InterDisplay-Black.otf", 30)
    s = str(n)
    d.text((x + tam / 2 - d.textlength(s, font=f) / 2, y + 9), s, font=f, fill=WHITE)


def desenhar(post, i):
    tipo = post["tipo"]
    largura = W - 2 * M

    if tipo == "frase":
        vermelho = True
        img = Image.new("RGB", (W, H), RED)
        d = ImageDraw.Draw(img)
        if vermelho:
            for x in range(-H, W, 46):
                d.line([(x, H), (x + H, 0)], fill=(222, 46, 31), width=3)
        logo(d, M, M, cor=BG if vermelho else RED)
        f, linhas, tam = caber(d, post["titulo"], "InterDisplay-Black.otf", largura, 130, 80, 5)
        alt = len(linhas) * int(tam * 1.08)
        y = (H - alt) // 2 - 40
        for ln in linhas:
            d.text((M, y), ln, font=f, fill=WHITE)
            y += int(tam * 1.08)
        y += 30
        d.rectangle([M, y, M + 140, y + 10], fill=WHITE if vermelho else RED)
        f2 = fonte("Inter-SemiBold.otf", 38)
        d.text((M, y + 40), post["corpo"], font=f2, fill=WHITE if not vermelho else (255, 225, 220))
        rodape(d, vermelho)
        return img

    img = fundo(i)
    logo(ImageDraw.Draw(img), M, M)
    camada = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(camada)
    y = 0
    rot = ROTULO[tipo]

    corpo = post["corpo"]
    veredito = None
    if tipo == "mito" and isinstance(corpo, str):
        primeira, _, resto = corpo.partition(" ")
        if primeira.rstrip(".").upper() in ("MITO", "VERDADE", "DEPENDE"):
            veredito, corpo = primeira.rstrip(".").upper(), resto

    y = pilula(d, M, y, rot) + 40

    titulo = post["titulo"]
    if tipo == "mito":
        titulo = "“" + titulo + "”"
    max_l = 4 if isinstance(corpo, list) else 5
    f, linhas, tam = caber(d, titulo, "InterDisplay-ExtraBold.otf", largura, 96, 60, max_l)
    for ln in linhas:
        d.text((M, y), ln, font=f, fill=WHITE)
        y += int(tam * 1.12)
    y += 40

    if veredito:
        cor = {"MITO": RED, "VERDADE": (34, 170, 90), "DEPENDE": (240, 160, 30)}[veredito]
        fv = fonte("InterDisplay-Black.otf", 64)
        wv = d.textlength(veredito, font=fv)
        d.rounded_rectangle([M, y, M + wv + 60, y + 100], radius=18, fill=cor)
        d.text((M + 30, y + 12), veredito, font=fv, fill=WHITE)
        y += 140

    if isinstance(corpo, list):
        fi = fonte("Inter-SemiBold.otf", 44)
        for n, item in enumerate(corpo, 1):
            ls = quebrar(d, item, fi, largura - 100)
            bloco = len(ls) * 54 + 44
            d.rounded_rectangle([M, y, W - M, y + bloco], radius=20, fill=CARD)
            check(d, M + 24, y + bloco // 2 - 28, n)
            ty = y + 22
            for ln in ls:
                d.text((M + 104, ty), ln, font=fi, fill=WHITE)
                ty += 54
            y += bloco + 18
    else:
        espaco = H - 420 - y
        for tam_c in range(48, 30, -2):
            fc = fonte("Inter-Medium.otf", tam_c)
            ls = quebrar(d, corpo, fc, largura)
            if len(ls) * tam_c * 1.4 <= espaco:
                break
        d.rectangle([M, y + 6, M + 8, y + 6 + int(len(ls) * tam_c * 1.4) - 16], fill=RED)
        for ln in ls:
            d.text((M + 36, y), ln, font=fc, fill=(220, 222, 226))
            y += int(tam_c * 1.4)

    topo, base = M + 120, H - 140
    oy = topo + max(0, int((base - topo - y) * 0.42))
    img.paste(camada, (0, oy), camada)
    rodape(ImageDraw.Draw(img))
    return img


def main():
    os.makedirs(SAIDA_IMG, exist_ok=True)
    fila = []
    for i, post in enumerate(POSTS):
        nome = f"{i + 1:03d}.jpg"
        desenhar(post, i).save(os.path.join(SAIDA_IMG, nome), "JPEG", quality=90, optimize=True)
        legenda = post["legenda"] + "\n\n" + CHAMADA + "\n\n" + HASHTAGS[i % len(HASHTAGS)]
        fila.append({"n": i + 1, "imagem": "posts/img/" + nome, "legenda": legenda})
    with open(SAIDA_FILA, "w", encoding="utf-8") as fh:
        json.dump(fila, fh, ensure_ascii=False, indent=1)
    print(f"{len(fila)} posts gerados em {SAIDA_IMG}")


if __name__ == "__main__":
    main()
