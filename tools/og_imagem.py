"""Gera brand/petala/og-home.jpg (1200 × 630): a imagem de compartilhamento do site (prévia do link no WhatsApp, redes
e buscadores). À esquerda, a assinatura TaMa e a frase; à direita, quatro arcos com as fotos das frentes (brindes,
kits, confecções e eventos, com a marca TaMa) atravessados pela linha bordô da home ("uma linguagem").

Uso:  pip install fonttools brotli   (só para esta ferramenta; resvg-py já está em requirements.txt)
      python tools/og_imagem.py

O build copia o arquivo para /og-default.jpg, usado pela home e pelas páginas sem foto própria.
"""
import base64
import io
import os
import sys

import resvg_py
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from marca_assets import BORDO_P, CORAL_P, GRAFITE, SORA, lockup_petala, texto  # noqa: E402

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'brand', 'petala', 'og-home.jpg')
FOTOS = ['home-frente-brindes-v4', 'home-frente-kits-v4', 'home-frente-confeccoes-v4', 'home-frente-eventos-v4']
W, H = 1200, 630
FUNDO, GELO, APOIO = '#FFFFFF', '#F4F6F8', '#59616C'


def foto_uri(nome, largura):
    im = Image.open(os.path.join(ROOT, 'img', 'v2', nome + '.webp')).convert('RGB')
    im = im.resize((largura * 2, round(im.height * largura * 2 / im.width)), Image.LANCZOS)
    b = io.BytesIO()
    im.save(b, 'JPEG', quality=90)
    return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode(), im.height / 2


def main():
    partes = [f'<rect width="{W}" height="{H}" fill="{FUNDO}"/>', f'<rect x="560" width="{W - 560}" height="{H}" fill="{GELO}"/>']
    # assinatura e frase
    g, lw, lh = lockup_petala(GRAFITE, BORDO_P, GRAFITE, CORAL_P, tam=96)
    partes.append(f'<g transform="translate(64 156)">{g}</g>')
    y = 156 + lh + 78
    for linha, cor in [('Brindes, uniformes, kits', GRAFITE), ('e eventos corporativos', GRAFITE), ('com a sua marca.', BORDO_P)]:
        d, _ = texto(linha, 600, 36, 64, y, -0.03, SORA)
        partes.append(f'<path d="{d}" fill="{cor}"/>')
        y += 46
    partes.append(f'<rect x="64" y="{y - 6}" width="34" height="2" fill="{BORDO_P}"/>')
    d, _ = texto('tamacreative.com.br', 500, 19, 112, y + 1, 0.01, SORA)
    partes.append(f'<path d="{d}" fill="{APOIO}"/>')
    # quatro arcos com as fotos das frentes, em alturas alternadas, e a linha bordô que passa pelos quatro
    lado, gap, desnivel = 146, 12, 40
    x0 = 560 + (W - 560 - (len(FOTOS) * lado + (len(FOTOS) - 1) * gap)) / 2
    alto = round(lado * 5 / 3)
    topo = (H - alto - desnivel) / 2
    ys = [topo + (desnivel if i % 2 else 0) for i in range(len(FOTOS))]
    linha_y = topo + desnivel + alto * 0.62
    defs = []
    for i, nome in enumerate(FOTOS):
        x, yy = x0 + i * (lado + gap), ys[i]
        uri, ih = foto_uri(nome, lado)
        r = lado / 2
        defs.append(f'<clipPath id="a{i}"><path d="M{x} {yy + r}A{r} {r} 0 0 1 {x + lado} {yy + r}V{yy + alto - 12}Q{x + lado} {yy + alto} {x + lado - 12} {yy + alto}'
                    f'H{x + 12}Q{x} {yy + alto} {x} {yy + alto - 12}Z"/></clipPath>')
        partes.append(f'<image href="{uri}" x="{x}" y="{yy + (alto - ih) / 2:.1f}" width="{lado}" height="{ih:.1f}" preserveAspectRatio="none" clip-path="url(#a{i})"/>')
    partes.append(f'<rect x="560" y="{linha_y:.1f}" width="{W - 560}" height="2" fill="{BORDO_P}"/>')
    for i in range(len(FOTOS)):
        cx = x0 + i * (lado + gap) + lado / 2
        partes.append(f'<circle cx="{cx}" cy="{linha_y + 1:.1f}" r="7" fill="{FUNDO}" stroke="{BORDO_P}" stroke-width="2"/>')
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" viewBox="0 0 {W} {H}" width="{W}" height="{H}">'
           f'<defs>{"".join(defs)}</defs>{"".join(partes)}</svg>')
    png = bytes(resvg_py.svg_to_bytes(svg_string=svg, width=W))
    Image.open(io.BytesIO(png)).convert('RGB').save(OUT, 'JPEG', quality=88, optimize=True, progressive=True)
    print(os.path.relpath(OUT, ROOT), os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__':
    main()
