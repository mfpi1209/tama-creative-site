"""Gera brand/petala/og-home.jpg (1200 × 630): a imagem de compartilhamento do site (prévia do link no WhatsApp, redes
e buscadores). Uma natureza-morta de peças reais com a marca TaMa (polo, ecobag, garrafa e caneca: confecções, eventos e brindes), grande e centrada,
sobre fundo gelo, sem texto: o WhatsApp mostra a imagem pequena e cortada no centro, e o título e a descrição já vêm
logo ao lado. Tudo o que importa fica no quadrado central (x de 285 a 915), que sobrevive a qualquer corte.

Uso:  python tools/og_imagem.py

O build publica o arquivo como /og-<hash>.jpg (e /og-default.jpg), usado pela home e pelas páginas sem foto própria.
"""
import os

from PIL import Image, ImageDraw, ImageFilter

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'brand', 'petala', 'og-home.jpg')
RECORTES = os.path.join(ROOT, 'img', 'recortes')
W, H = 1200, 630
CHAO = 572   # linha do chão onde as peças se apoiam

# (recorte, altura em px, centro x, base y): de trás para a frente. Uma frente por peça: confecções (polo), eventos
# (ecobag) e brindes (garrafa e caneca), como o título da prévia (pedido de 22/12/2026)
PECAS = [
    ('polo~vermelho', 330, 470, 470),
    ('ecobag~verde', 360, 790, CHAO - 4),
    ('garrafa-termica~azul-royal', 430, 618, CHAO),
    ('caneca~laranja', 196, 440, CHAO + 8),
]


def gradiente():
    """Fundo gelo com luz suave vindo de cima e um círculo claro atrás do grupo (o palco da abertura do site)."""
    base = Image.new('RGB', (W, H), (244, 246, 248))
    luz = Image.new('L', (W, H), 0)
    ImageDraw.Draw(luz).ellipse((W / 2 - 520, -380, W / 2 + 520, 520), fill=255)
    luz = luz.filter(ImageFilter.GaussianBlur(120))
    base = Image.composite(Image.new('RGB', (W, H), (255, 255, 255)), base, luz)
    disco = Image.new('L', (W, H), 0)
    ImageDraw.Draw(disco).ellipse((W / 2 - 270, 50, W / 2 + 270, 590), fill=255)
    disco = disco.filter(ImageFilter.GaussianBlur(2))
    return Image.composite(Image.new('RGB', (W, H), (234, 237, 242)), base, disco)


def sombra(img, cx, base_y, largura):
    """Sombra de chão: elipse desfocada sob a peça."""
    s = Image.new('L', (W, H), 0)
    ImageDraw.Draw(s).ellipse((cx - largura / 2, base_y - 10, cx + largura / 2, base_y + 12), fill=120)
    s = s.filter(ImageFilter.GaussianBlur(10))
    escuro = Image.new('RGB', (W, H), (31, 35, 40))
    return Image.composite(escuro, img, s.point(lambda v: v * 0.55))


def main():
    img = gradiente()
    for nome, alt, cx, base_y in PECAS:
        p = Image.open(os.path.join(RECORTES, nome + '.webp')).convert('RGBA')
        p = p.crop(p.getchannel('A').point(lambda a: 255 if a > 8 else 0).getbbox())
        p = p.resize((round(p.width * alt / p.height), alt), Image.LANCZOS)
        img = sombra(img, cx, base_y, p.width * 0.86)
        img.paste(p, (round(cx - p.width / 2), base_y - p.height), p)
    img.save(OUT, 'JPEG', quality=88, optimize=True, progressive=True)
    print(os.path.relpath(OUT, ROOT), os.path.getsize(OUT) // 1024, 'KB')


if __name__ == '__main__':
    main()
