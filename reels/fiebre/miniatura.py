#!/usr/bin/env python3
"""Miniatura (portada) del reel de fiebre: 1080x1920 y recorte 3:4 (1080x1440) para el feed."""
import importlib.util
import os

from PIL import ImageDraw, ImageFilter, Image

AQUI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("fiebre", os.path.join(AQUI, "generar.py"))
m = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(m)
g = m.g
F, mix, pildora, tarjeta = g.F, g.mix, g.pildora, g.tarjeta
W = g.W
BG, BLANCO, GRIS = g.BG, g.BLANCO, g.GRIS
VERDE, CIAN, CORAL, AMBAR, VIOLETA = g.VERDE, g.CIAN, g.CORAL, g.AMBAR, g.VIOLETA


def main():
    img = g.fondo()
    capa = Image.new("RGB", img.size, (0, 0, 0))
    ImageDraw.Draw(capa).ellipse([140, 640, W - 140, 1220], fill=(90, 20, 30))
    capa = capa.filter(ImageFilter.GaussianBlur(140))
    img = Image.blend(img, Image.composite(capa, img, capa.convert("L")), 0.7)
    d = ImageDraw.Draw(img)

    pildora(d, W / 2, 320, "FISIOPATOLOGÍA", CORAL, F(g.F_MONO, 34))
    d.text((W / 2, 455), "¿Cómo se produce", font=F(g.F_BLACK, 98), fill=BLANCO, anchor="mm")
    d.text((W / 2, 570), "la fiebre?", font=F(g.F_BLACK, 118), fill=CORAL, anchor="mm")

    # termómetro + termostato
    m.termometro(d, 250, 700, 470, 39.4, etiquetas=False)
    d.text((250, 1290), "39.4 °C", font=F(g.F_BLACK, 54), fill=CORAL, anchor="mm")
    m.dial(d, 680, 990, 250, 39.0, 37.0, grosor=34, etiqueta=False)
    pildora(d, 680, 1080, "↑ SET POINT", CORAL, F(g.F_MONO, 34), fill=mix(BG, CORAL, 0.14))
    d.text((680, 1160), "hipotálamo", font=F(g.F_SEMI, 34), fill=GRIS, anchor="mm")

    # cascada
    pasos = [("LPS", VERDE), ("IL-1β", AMBAR), ("PGE₂", CORAL), ("EP3", VIOLETA), ("↑SP", CIAN)]
    f = F(g.F_MONO, 32)
    anchos = [d.textlength(t, font=f) + 44 for t, _ in pasos]
    flecha = 46
    x = W / 2 - (sum(anchos) + flecha * (len(pasos) - 1)) / 2
    y = 1400
    for i, ((txt, col), a) in enumerate(zip(pasos, anchos)):
        pildora(d, x + a / 2, y, txt, col, f)
        x += a
        if i < len(pasos) - 1:
            d.text((x + flecha / 2, y), "→", font=F(g.F_BOLD, 34), fill=GRIS, anchor="mm")
            x += flecha

    pildora(d, W / 2, 1540, "LA CASCADA COMPLETA EN 5 PASOS", BLANCO, F(g.F_BLACK, 42), fill=mix(BG, CORAL, 0.16))

    img.save(os.path.join(AQUI, "miniatura.png"), optimize=True)
    img.crop((0, 240, W, 1680)).save(os.path.join(AQUI, "miniatura_feed.png"), optimize=True)
    print("Listo: miniatura.png y miniatura_feed.png")


if __name__ == "__main__":
    main()
