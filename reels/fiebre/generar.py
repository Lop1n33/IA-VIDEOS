#!/usr/bin/env python3
"""
Reel: FISIOPATOLOGÍA DE LA FIEBRE (para estudiantes de medicina).

Mismo formato que los reels de ECG v2 y gasometría: monitor clínico oscuro,
Inter + JetBrains Mono, subtítulos karaoke, efectos sobrios y guion fonético.
Reutiliza el motor de ../ecg_v2/generar.py y sustituye escenas, cabecera y
monitor inferior (aquí: temperatura central, set point, FC y fase).

Uso:
    python generar.py --modelo kokoro.onnx --voces voices.bin --out .   # sin voz (tiempos estimados)
    python generar.py --voz-dir audios_por_escena --out .               # con narración real
"""
import importlib.util
import math
import os
import sys

import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
_spec = importlib.util.spec_from_file_location("ecg_v2", os.path.join(AQUI, "..", "ecg_v2", "generar.py"))
g = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(g)
v1 = g.v2.v1

W, H = g.W, g.H
F, mix, lerp, clamp01, eo, ei, tpal = g.F, g.mix, g.lerp, g.clamp01, g.eo, g.ei, g.tpal
pildora, tarjeta, flecha, palomita = g.pildora, g.tarjeta, g.flecha, g.palomita
F_BLACK, F_BOLD, F_SEMI, F_MED, F_MONO, F_MONO_M = g.F_BLACK, g.F_BOLD, g.F_SEMI, g.F_MED, g.F_MONO, g.F_MONO_M
BG, PANEL, BORDE, BLANCO, GRIS = g.BG, g.PANEL, g.BORDE, g.BLANCO, g.GRIS
VERDE, CIAN, CORAL, AMBAR, VIOLETA = g.VERDE, g.CIAN, g.CORAL, g.AMBAR, g.VIOLETA
ROSA = (255, 120, 170)

ESTADO = {"T": 37.0, "SP": 37.0, "FC": 75, "fase": "—"}

# ----------------------------------------------------------------------------
# GUION  (texto = subtítulos; voz = versión fonética para la narración)
# ----------------------------------------------------------------------------
ESCENAS = [
    dict(id="intro", kicker="FISIOPATOLOGÍA", titulo="¿Cómo se produce la fiebre?", acento=CORAL,
         texto="Todos la hemos tenido, pero ¿sabes cómo se produce la fiebre? No es que el cuerpo se sobrecaliente: "
               "es el hipotálamo subiendo su termostato. Vamos paso a paso."),
    dict(id="definicion", kicker="CONCEPTO · 01", titulo="Fiebre vs hipertermia", acento=AMBAR,
         texto="La fiebre es una temperatura central de 38 °C o más por un aumento del punto de ajuste hipotalámico. "
               "En la hipertermia, el punto de ajuste es normal: falla la pérdida de calor y los antipiréticos no sirven.",
         voz="La fiebre es una temperatura central de treinta y ocho grados o más, por un aumento del punto de ajuste "
             "hipotalámico. En la hipertermia, el punto de ajuste es normal: falla la pérdida de calor y los "
             "antipiréticos no sirven."),
    dict(id="termostato", kicker="CONCEPTO · 02", titulo="El termostato hipotalámico", acento=CIAN,
         texto="El centro termorregulador está en el área preóptica del hipotálamo anterior. Fija un punto de ajuste "
               "cercano a 37 °C, equilibrando la producción y la pérdida de calor.",
         voz="El centro termorregulador está en el área preóptica del hipotálamo anterior. Fija un punto de ajuste "
             "cercano a treinta y siete grados, equilibrando la producción y la pérdida de calor."),
    dict(id="exogenos", kicker="PASO 1 DE 5", titulo="Pirógenos exógenos", acento=VERDE, paso=1,
         texto="Paso 1: todo empieza con un pirógeno exógeno, como el lipopolisacárido o LPS de las bacterias "
               "gramnegativas. Los macrófagos lo reconocen mediante el receptor TLR4, que activa a NF-κB.",
         voz="Paso uno: todo empieza con un pirógeno exógeno, como el lipopolisacárido de las bacterias "
             "gramnegativas. Los macrófagos lo reconocen mediante el receptor tipo Toll cuatro, que activa al factor "
             "de transcripción ene efe kappa be."),
    dict(id="endogenos", kicker="PASO 2 DE 5", titulo="Pirógenos endógenos", acento=AMBAR, paso=2,
         texto="Paso 2: el macrófago libera pirógenos endógenos: las citocinas IL-1β, IL-6 y TNF-α. Viajan por la "
               "sangre hasta el cerebro, pero no cruzan la barrera hematoencefálica.",
         voz="Paso dos: el macrófago libera pirógenos endógenos: las citocinas interleucina uno beta, interleucina "
             "seis y factor de necrosis tumoral alfa. Viajan por la sangre hasta el cerebro, pero no cruzan la "
             "barrera hematoencefálica."),
    dict(id="ovlt", kicker="PASO 3 DE 5", titulo="OVLT y prostaglandina E₂", acento=CORAL, paso=3,
         texto="Paso 3: actúan en el OVLT, una zona sin barrera hematoencefálica. Ahí, el endotelio activa la "
               "fosfolipasa A2 y la COX-2, que convierten el ácido araquidónico en prostaglandina E2.",
         voz="Paso tres: actúan en el órgano vascular de la lámina terminal, una zona sin barrera hematoencefálica. "
             "Ahí, el endotelio activa la fosfolipasa A dos y la ciclooxigenasa dos, que convierten el ácido "
             "araquidónico en prostaglandina E dos."),
    dict(id="ep3", kicker="PASO 4 DE 5", titulo="Sube el set point", acento=VIOLETA, paso=4,
         texto="Paso 4: la PGE2 se une a receptores EP3 en las neuronas preópticas, disminuye el AMPc y eleva el "
               "punto de ajuste. Ahora, para el hipotálamo, 37 °C es demasiado frío.",
         voz="Paso cuatro: la prostaglandina E dos se une a los receptores E P tres de las neuronas preópticas, "
             "disminuye el AMP cíclico y eleva el punto de ajuste. Ahora, para el hipotálamo, treinta y siete grados "
             "es demasiado frío."),
    dict(id="efectora", kicker="PASO 5 DE 5", titulo="Producir y conservar calor", acento=CORAL, paso=5,
         texto="Paso 5: el cuerpo responde como si tuviera frío: vasoconstricción periférica, escalofríos, "
               "termogénesis en la grasa parda y conductas como buscar abrigo. La temperatura sube hasta el nuevo "
               "punto de ajuste.",
         voz="Paso cinco: el cuerpo responde como si tuviera frío: vasoconstricción periférica, escalofríos, "
             "termogénesis en la grasa parda y conductas como buscar abrigo. La temperatura sube hasta el nuevo "
             "punto de ajuste."),
    dict(id="fases", kicker="CLÍNICA · 01", titulo="Las 3 fases de la fiebre", acento=AMBAR,
         texto="Por eso la fiebre tiene tres fases: escalofrío, cuando la temperatura está por debajo del punto de "
               "ajuste; meseta, cuando lo alcanza; y defervescencia, cuando el punto de ajuste baja y aparecen "
               "sudoración y vasodilatación."),
    dict(id="antipireticos", kicker="TRATAMIENTO", titulo="¿Cómo actúan los antipiréticos?", acento=VERDE,
         texto="Los AINEs y el paracetamol inhiben la COX y bajan la PGE2; los glucocorticoides inhiben la "
               "fosfolipasa A2 y las citocinas. Así se normaliza el punto de ajuste. En la hipertermia no sirven: "
               "se usan medios físicos.",
         voz="Los antiinflamatorios no esteroideos y el paracetamol inhiben la ciclooxigenasa y bajan la "
             "prostaglandina E dos; los glucocorticoides inhiben la fosfolipasa A dos y las citocinas. Así se "
             "normaliza el punto de ajuste. En la hipertermia no sirven: se usan medios físicos."),
    dict(id="perlas", kicker="CLÍNICA · 02", titulo="Perlas clínicas", acento=VIOLETA,
         texto="Por cada grado, la frecuencia cardiaca sube unos 10 lpm y el consumo de oxígeno, cerca de 10 %. "
               "Fiebre sin taquicardia: piensa en el signo de Faget, como en la tifoidea. Y arriba de 41.5 °C es "
               "hiperpirexia: una urgencia.",
         voz="Por cada grado, la frecuencia cardiaca sube unos diez latidos por minuto, y el consumo de oxígeno, cerca "
             "de un diez por ciento. Fiebre sin taquicardia: piensa en el signo de Faget, como en la tifoidea. Y "
             "arriba de cuarenta y uno punto cinco grados es hiperpirexia: una urgencia."),
    dict(id="resumen", kicker="RESUMEN", titulo="La cascada de la fiebre", acento=CORAL,
         texto="En resumen: LPS, citocinas, OVLT, COX-2, PGE2, receptor EP3 y aumento del punto de ajuste; "
               "luego el cuerpo produce y conserva calor.",
         voz="En resumen: lipopolisacárido, citocinas, órgano vascular de la lámina terminal, ciclooxigenasa dos, "
             "prostaglandina E dos, receptor E P tres, y aumento del punto de ajuste; luego el cuerpo produce y "
             "conserva calor."),
    dict(id="outro", kicker="FIEBRE · FISIOPATOLOGÍA", titulo="¿Te sirvió?", acento=VERDE,
         texto="Guarda este video para tu próximo examen. ¿Qué fisiopatología quieres que explique después? "
               "Déjalo en los comentarios y sígueme para más."),
]


# ----------------------------------------------------------------------------
# PRIMITIVAS PROPIAS
# ----------------------------------------------------------------------------
def color_temp(t):
    if t < 37.5:
        return VERDE
    if t < 38.0:
        return AMBAR
    if t < 41.0:
        return CORAL
    return (255, 50, 70)


def termometro(d, x, ytop, h, temp, tmin=35.0, tmax=42.0, w=46, etiquetas=True):
    r = w * 0.95
    yb = ytop + h + r * 0.55
    d.rounded_rectangle([x - w / 2, ytop, x + w / 2, ytop + h + 12], radius=int(w / 2), fill=(18, 30, 48),
                        outline=BORDE, width=3)
    d.ellipse([x - r, yb - r, x + r, yb + r], fill=(18, 30, 48), outline=BORDE, width=3)
    col = color_temp(temp)
    frac = clamp01((temp - tmin) / (tmax - tmin))
    yl = ytop + h - frac * h
    d.rounded_rectangle([x - w / 2 + 10, yl, x + w / 2 - 10, ytop + h + 16], radius=int(w / 2 - 10), fill=col)
    d.ellipse([x - r + 10, yb - r + 10, x + r - 10, yb + r - 10], fill=col)
    if etiquetas:
        for v in range(int(tmin), int(tmax) + 1):
            y = ytop + h - (v - tmin) / (tmax - tmin) * h
            d.line([(x - w / 2 - 22, y), (x - w / 2 - 6, y)], fill=GRIS, width=2)
            d.text((x - w / 2 - 30, y), f"{v}", font=F(F_MONO_M, 24), fill=CORAL if v == 38 else GRIS, anchor="rm")
        y38 = ytop + h - (38 - tmin) / (tmax - tmin) * h
        for xx in range(int(x + w / 2 + 6), int(x + w / 2 + 70), 14):
            d.line([(xx, y38), (xx + 7, y38)], fill=CORAL, width=2)


def dial(d, cx, cy, R, sp, temp=None, tmin=35.0, tmax=42.0, grosor=34, etiqueta=True):
    """Termostato semicircular: aguja blanca = set point; triángulo cian = temperatura actual."""
    ang = lambda v: 180 + 180 * (v - tmin) / (tmax - tmin)
    pasos = 70
    for i in range(pasos):
        a0 = tmin + (tmax - tmin) * i / pasos
        a1 = tmin + (tmax - tmin) * (i + 1) / pasos
        d.arc([cx - R, cy - R, cx + R, cy + R], ang(a0), ang(a1) + 0.6, fill=mix(BG, color_temp((a0 + a1) / 2), 0.8),
              width=grosor)
    for v in range(int(tmin), int(tmax) + 1):
        if R < 200 and v % 2 == 0 and v != 38:
            continue
        a = math.radians(ang(v))
        d.text((cx + (R - grosor - 26) * math.cos(a), cy + (R - grosor - 26) * math.sin(a)), str(v),
               font=F(F_MONO, 22 if R < 200 else 26), fill=BLANCO if v in (37, 38) else GRIS, anchor="mm")
    a = math.radians(ang(sp))
    tip = (cx + (R - 8) * math.cos(a), cy + (R - 8) * math.sin(a))
    d.line([(cx, cy), tip], fill=BLANCO, width=7)
    d.ellipse([cx - 16, cy - 16, cx + 16, cy + 16], fill=BLANCO)
    if temp is not None:
        a = math.radians(ang(temp))
        px, py = cx + (R + 14) * math.cos(a), cy + (R + 14) * math.sin(a)
        n = (math.cos(a), math.sin(a))
        d.polygon([(px - n[0] * 4, py - n[1] * 4), (px + n[0] * 26 - n[1] * 14, py + n[1] * 26 + n[0] * 14),
                   (px + n[0] * 26 + n[1] * 14, py + n[1] * 26 - n[0] * 14)], fill=CIAN)
    if etiqueta:
        d.text((cx, cy + 50), f"SET POINT {sp:.1f} °C", font=F(F_MONO, 26 if R < 200 else 30), fill=BLANCO, anchor="mm")


def macrofago(d, cx, cy, r, t, col=AMBAR, nucleo=True):
    pts = v1.blob(cx, cy, r, t * 1.5, 0.07, 5, 90)
    d.polygon(pts, fill=mix(PANEL, col, 0.22))
    d.line(pts + [pts[0]], fill=col, width=4)
    if nucleo:
        d.ellipse([cx - r * 0.38, cy - r * 0.26, cx + r * 0.38, cy + r * 0.3], fill=mix(PANEL, col, 0.45),
                  outline=mix(PANEL, col, 0.8), width=3)


def bacteria(d, cx, cy, s, t, col=CIAN):
    w, h = 150 * s, 66 * s
    for k in range(14):  # flecos de LPS
        a = 2 * math.pi * k / 14
        x0, y0 = cx + w / 2 * math.cos(a), cy + h / 2 * math.sin(a)
        x1, y1 = cx + (w / 2 + 22 * s) * math.cos(a), cy + (h / 2 + 22 * s) * math.sin(a)
        d.line([(x0, y0), (x1, y1)], fill=mix(BG, VERDE, 0.8), width=3)
    d.rounded_rectangle([cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2], radius=int(h / 2),
                        fill=mix(PANEL, col, 0.3), outline=col, width=4)


def vaso(d, x0, x1, y, alto, t, flujo=True):
    d.rounded_rectangle([x0, y - alto / 2, x1, y + alto / 2], radius=int(alto / 2), fill=mix(BG, CORAL, 0.12),
                        outline=mix(BG, CORAL, 0.6), width=3)
    if flujo:
        for k in range(9):
            u = (t * 0.18 + k / 9) % 1
            x = x0 + 40 + u * (x1 - x0 - 80)
            yy = y + 18 * math.sin(k * 2.1)
            d.ellipse([x - 22, yy - 12, x + 22, yy + 12], fill=mix(BG, CORAL, 0.45))


def nodo(d, cx, cy, txt, col, w=560, h=96, activo=True, f=None):
    box = [cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2]
    tarjeta(d, box, borde=col if activo else BORDE, fill=mix(PANEL, col, 0.1 if activo else 0), r=24)
    d.text((cx, cy), txt, font=f or F(F_BOLD, 38), fill=BLANCO if activo else GRIS, anchor="mm")
    return box


def flecha_v(d, x, y0, y1, col, w=5):
    flecha(d, (x, y0), (x, y1), col, w, 20)


def particula(d, x, y, col, forma="o", r=13):
    if forma == "o":
        d.ellipse([x - r, y - r, x + r, y + r], fill=col)
    elif forma == "tri":
        d.polygon([(x, y - r), (x - r, y + r * 0.8), (x + r, y + r * 0.8)], fill=col)
    elif forma == "hex":
        d.polygon([(x + r * math.cos(a), y + r * math.sin(a)) for a in np.linspace(0, 2 * math.pi, 7)[:-1]], fill=col)
    elif forma == "rombo":
        d.polygon([(x, y - r), (x + r, y), (x, y + r), (x - r, y)], fill=col)


# ----------------------------------------------------------------------------
# ESCENAS
# ----------------------------------------------------------------------------
def fijar(T=None, SP=None, FC=None, fase=None):
    if T is not None:
        ESTADO["T"] = T
        ESTADO["FC"] = int(round(75 + 10 * max(0.0, T - 37.0)))
    if SP is not None:
        ESTADO["SP"] = SP
    if FC is not None:
        ESTADO["FC"] = FC
    if fase is not None:
        ESTADO["fase"] = fase


def esc_intro(fr, d, fx, t, dur, esc):
    t_sob = tpal(esc, "sobrecaliente:")
    t_term = tpal(esc, "termostato.")
    t_paso = tpal(esc, "paso.")
    sp = lerp(37.0, 39.0, ei(t, t_term - 0.2, 0.8))
    temp = lerp(36.8, 39.0, ei(t, t_term + 0.2, 1.6))
    fijar(T=temp, SP=sp, fase="ASCENSO" if temp < sp - 0.1 else ("—" if sp < 37.1 else "MESETA"))
    q = eo(t, 0.1, 0.5)
    if q > 0:
        termometro(d, 230, 520, 700, temp)
        d.text((230, 1365), f"{temp:.1f} °C", font=F(F_BLACK, 56), fill=color_temp(temp), anchor="mm")
    fx.en(0.3, "tic")
    q = eo(t, 0.4, 0.5)
    if q > 0:
        dial(d, 690, 880, 280, sp, temp)
        d.text((690, 540), "HIPOTÁLAMO", font=F(F_MONO, 30), fill=CIAN, anchor="mm")
    fx.en(t_sob, "alerta", vol=0.5)
    if t > t_sob:
        box = pildora(d, 690, 1060, "¿SOBRECALENTAMIENTO?", GRIS, F(F_MONO, 28))
        if t > t_sob + 0.4:
            d.line([(box[0], (box[1] + box[3]) / 2), (box[2], (box[1] + box[3]) / 2)], fill=CORAL, width=5)
    fx.en(t_term, "ok")
    if t > t_term:
        pildora(d, 690, 1160, "↑ SET POINT HIPOTALÁMICO", CORAL, F(F_MONO, 30), fill=mix(BG, CORAL, 0.12))
    fx.en(t_paso, "tic")
    if t > t_paso:
        pildora(d, W / 2, 1420, "LA CASCADA COMPLETA EN 5 PASOS", VERDE, F(F_MONO, 28))


def tarjeta_def(d, y0, titulo, col, sp, temp, lineas, t, tiempos, t_ent):
    q = eo(t, t_ent, 0.45)
    if q <= 0:
        return
    xo = (1 - min(1, q)) * 300
    tarjeta(d, [60 + xo, y0, W - 60 + xo, y0 + 400], borde=col)
    d.text((100 + xo, y0 + 52), titulo, font=F(F_BLACK, 50), fill=col, anchor="lm")
    dial(d, 250 + xo, y0 + 270, 150, sp, temp, grosor=26, etiqueta=False)
    d.text((250 + xo, y0 + 330), f"SP {sp:.0f} · T {temp:.0f} °C", font=F(F_MONO, 24), fill=GRIS, anchor="mm")
    for i, (txt, tz) in enumerate(zip(lineas, tiempos)):
        if t > tz:
            y = y0 + 140 + i * 74
            d.ellipse([462 + xo, y - 9, 480 + xo, y + 9], fill=col)
            d.text((500 + xo, y), txt, font=F(F_SEMI, 34), fill=BLANCO, anchor="lm")


def esc_definicion(fr, d, fx, t, dur, esc):
    t_38 = tpal(esc, "38")
    t_punto = tpal(esc, "punto")
    t_hip = tpal(esc, "hipertermia,")
    t_norm = tpal(esc, "normal:")
    t_falla = tpal(esc, "falla")
    t_anti = tpal(esc, "antipiréticos")
    fijar(T=39.0, SP=39.0, fase="FIEBRE")
    if t > t_hip:
        fijar(T=40.0, SP=37.0, fase="HIPERTERMIA")
    fx.en(t_38, "tic")
    fx.en(t_hip, "alerta", vol=0.6)
    fx.en(t_anti, "alerta", vol=0.5)
    tarjeta_def(d, 470, "FIEBRE", CORAL, 39, 39, ["T central ≥ 38.0 °C", "↑ punto de ajuste", "Regulada"],
                t, [t_38, t_punto, t_punto + 0.5], 0.1)
    tarjeta_def(d, 905, "HIPERTERMIA", AMBAR, 37, 40, ["Punto de ajuste normal", "Falla pérdida de calor",
                                                       "Antipiréticos: no"],
                t, [t_norm, t_falla, t_anti], t_hip - 0.2)


def cerebro(d, cx, cy, s, t, brillo=0.0):
    """Corte sagital esquemático con el hipotálamo marcado."""
    pts = []
    for k in range(80):
        a = math.pi + math.pi * k / 79
        rx, ry = 330 * s, 230 * s
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a) * (1 + 0.05 * math.sin(6 * a))))
    pts += [(cx + 330 * s, cy + 40 * s), (cx + 240 * s, cy + 120 * s), (cx + 60 * s, cy + 140 * s),
            (cx - 120 * s, cy + 120 * s), (cx - 300 * s, cy + 60 * s)]
    d.polygon(pts, fill=mix(PANEL, ROSA, 0.12))
    d.line(pts + [pts[0]], fill=mix(BG, ROSA, 0.7), width=4)
    for k in range(5):  # surcos
        a0 = 200 + k * 30
        d.arc([cx - (250 - k * 25) * s, cy - (170 - k * 10) * s, cx + (250 - k * 25) * s, cy + (90 + k * 4) * s],
              a0, a0 + 40, fill=mix(BG, ROSA, 0.4), width=3)
    # cerebelo
    ccx, ccy = cx + 245 * s, cy + 95 * s
    d.ellipse([ccx - 95 * s, ccy - 62 * s, ccx + 95 * s, ccy + 62 * s], fill=mix(PANEL, ROSA, 0.18),
              outline=mix(BG, ROSA, 0.7), width=3)
    for k in range(4):
        d.arc([ccx - (80 - k * 16) * s, ccy - (50 - k * 10) * s, ccx + (80 - k * 16) * s, ccy + (50 - k * 10) * s],
              200, 340, fill=mix(BG, ROSA, 0.45), width=2)
    # tronco encefálico
    d.rounded_rectangle([cx + 40 * s, cy + 120 * s, cx + 110 * s, cy + 300 * s], radius=int(30 * s),
                        fill=mix(PANEL, ROSA, 0.1), outline=mix(BG, ROSA, 0.6), width=3)
    hx, hy = cx - 20 * s, cy + 105 * s
    r = (18 + 10 * brillo) * s
    d.ellipse([hx - r * 2.4, hy - r * 2.4, hx + r * 2.4, hy + r * 2.4], fill=mix(PANEL, CIAN, 0.25 * brillo))
    d.ellipse([hx - r, hy - r, hx + r, hy + r], fill=CIAN)
    return hx, hy


def esc_termostato(fr, d, fx, t, dur, esc):
    t_pre = tpal(esc, "preóptica")
    t_hip = tpal(esc, "hipotálamo")
    t_37 = tpal(esc, "37")
    t_prod = tpal(esc, "producción")
    t_perd = tpal(esc, "pérdida")
    fijar(T=37.0, SP=37.0, fase="NORMAL")
    q = ei(t, 0, 0.6)
    brillo = 0.5 + 0.5 * math.sin(t * 4) if t > t_pre else 0.0
    hx, hy = cerebro(d, W / 2, 690, 0.95 * q + 0.05, t, brillo)
    fx.en(t_pre, "ok", vol=0.7)
    if t > t_pre:
        box = pildora(d, 300, 905, "ÁREA PREÓPTICA", CIAN, F(F_MONO, 28), fill=BG)
        d.line([(box[2], 905), (hx - 30, hy + 10)], fill=CIAN, width=3)
    if t > t_hip:
        d.text((300, 960), "hipotálamo anterior", font=F(F_MED, 28), fill=GRIS, anchor="mm")
    fx.en(t_37, "tic")
    if t > t_37:
        dial(d, W / 2, 1210, 150, 37.0, 37.0, grosor=26)
    # balance producción / pérdida
    inc = 4 * math.sin(t * 2.2) if t > t_perd else 0
    for txt, sub, col, tz, x in [("PRODUCCIÓN", "metabolismo · músculo", CORAL, t_prod, 190),
                                  ("PÉRDIDA", "radiación · sudor · vasodilatación", CIAN, t_perd, W - 190)]:
        fx.en(tz, "pop", vol=0.6)
        qq = eo(t, tz, 0.45)
        if qq > 0:
            y = 1150 + (inc if col == CORAL else -inc)
            tarjeta(d, [x - 165, y - 75, x + 165, y + 75], borde=col, r=22)
            d.text((x, y - 24), txt, font=F(F_BLACK, 34), fill=col, anchor="mm")
            d.text((x, y + 26), sub, font=F(F_MED, 20 if len(sub) > 24 else 24), fill=GRIS, anchor="mm")


def esc_exogenos(fr, d, fx, t, dur, esc):
    t_exo = tpal(esc, "exógeno,")
    t_lps = tpal(esc, "LPS")
    t_mac = tpal(esc, "macrófagos")
    t_tlr = tpal(esc, "TLR4,")
    t_nf = tpal(esc, "NF-κB.")
    fijar(T=37.0, SP=37.0, fase="INFECCIÓN")
    mx, my, mr = W / 2, 1090, 250
    fx.en(t_exo, "pop")
    q = eo(t, t_exo - 0.3, 0.5)
    if q > 0:
        bacteria(d, W / 2 + 10 * math.sin(t * 2), 560, 1.15 * min(1, q), t)
        pildora(d, W / 2 + 270, 560, "GRAMNEGATIVA", CIAN, F(F_MONO, 26), fill=BG)
    fx.en(t_lps, "tic")
    if t > t_lps:
        pildora(d, W / 2 - 280, 560, "LPS · endotoxina", VERDE, F(F_MONO, 26), fill=BG)
    fx.en(t_mac, "pop")
    q = eo(t, t_mac - 0.2, 0.5)
    receptores = [(mx + mr * 0.98 * math.cos(a), my + mr * 0.98 * math.sin(a)) for a in
                  [math.radians(v) for v in (-150, -120, -90, -60, -30)]]
    if q > 0:
        macrofago(d, mx, my, mr * min(1, q), t)
        d.text((mx, my + mr + 46), "MACRÓFAGO", font=F(F_MONO, 28), fill=AMBAR, anchor="mm")
        for (rx, ry) in receptores:
            on = t > t_tlr
            a = math.atan2(ry - my, rx - mx)
            col = VERDE if on else GRIS
            bx, by = rx + 30 * math.cos(a), ry + 30 * math.sin(a)
            d.line([(rx, ry), (bx, by)], fill=col, width=6)
            for s in (-1, 1):
                d.line([(bx, by), (bx + 18 * math.cos(a + s * 0.6), by + 18 * math.sin(a + s * 0.6))], fill=col,
                       width=6)
    # LPS cayendo hacia los receptores
    if t > t_lps:
        for k, (rx, ry) in enumerate(receptores):
            u = clamp01((t - t_lps - k * 0.15) / 1.2)
            a = math.atan2(ry - my, rx - mx)
            x = lerp(W / 2 + (k - 2) * 50, rx + 58 * math.cos(a), ei(u, 0, 1))
            y = lerp(610, ry + 58 * math.sin(a), ei(u, 0, 1))
            particula(d, x, y, VERDE, "tri", 13)
    if t > t_tlr:
        pildora(d, mx + 330, my - 220, "TLR4", VERDE, F(F_MONO, 30), fill=BG)
    fx.en(t_tlr, "ok", vol=0.7)
    fx.en(t_nf, "beep")
    if t > t_nf:
        u = ei(t, t_nf, 0.6)
        flecha(d, (mx, my - mr * 0.85), (mx, lerp(my - mr * 0.85, my - mr * 0.32, u)), VIOLETA, 6, 22)
        d.ellipse([mx - mr * 0.38, my - mr * 0.26, mx + mr * 0.38, my + mr * 0.3],
                  outline=VIOLETA, width=int(4 + 4 * (0.5 + 0.5 * math.sin(t * 6))))
        d.text((mx, my + 4), "NF-κB", font=F(F_BLACK, 44), fill=VIOLETA, anchor="mm")
        d.text((mx, my + 125), "transcripción de citocinas", font=F(F_SEMI, 28), fill=BLANCO, anchor="mm")


CITOCINAS = [("IL-1β", CORAL, "o"), ("IL-6", AMBAR, "rombo"), ("TNF-α", VIOLETA, "hex")]


def esc_endogenos(fr, d, fx, t, dur, esc):
    claves = [tpal(esc, "IL-1β,"), tpal(esc, "IL-6"), tpal(esc, "TNF-α.")]
    t_san = tpal(esc, "sangre")
    t_bhe = tpal(esc, "barrera")
    fijar(T=37.0, SP=37.0, fase="INFLAMACIÓN")
    mx, my, mr = 250, 690, 170
    macrofago(d, mx, my, mr, t)
    d.text((mx, my + mr + 40), "MACRÓFAGO", font=F(F_MONO, 26), fill=AMBAR, anchor="mm")
    vy, vx0, vx1 = 1150, 60, W - 60
    vaso(d, vx0, vx1, vy, 150, t)
    d.text((vx0 + 30, vy - 105), "TORRENTE SANGUÍNEO", font=F(F_MONO_M, 24), fill=mix(BG, CORAL, 0.9), anchor="lm")
    xb = W - 210
    fx.en(t_bhe, "alerta", vol=0.6)
    if t > t_bhe:
        for y in range(int(vy - 200), int(vy + 120), 26):
            d.line([(xb, y), (xb, y + 13)], fill=CIAN, width=5)
        pildora(d, xb + 70, vy - 200, "BHE", CIAN, F(F_MONO, 28), fill=BG)
    # leyenda
    for i, ((nom, col, forma), tz) in enumerate(zip(CITOCINAS, claves)):
        fx.en(tz, "pop", vol=0.7)
        q = eo(t, tz, 0.4)
        if q > 0:
            y = 560 + i * 92
            particula(d, 560, y, col, forma, 18 * min(1, q))
            d.text((600, y), nom, font=F(F_BLACK, 50), fill=col, anchor="lm")
    d.text((560, 850), "pirógenos endógenos", font=F(F_MED, 28), fill=GRIS, anchor="lm") if t > claves[0] else None
    # partículas: salen del macrófago, bajan al vaso y viajan a la derecha
    for k in range(18):
        nom, col, forma = CITOCINAS[k % 3]
        t0 = claves[k % 3] + (k // 3) * 0.35
        if t < t0:
            continue
        u = (t - t0) / 3.2
        if u < 0.3:
            v = u / 0.3
            x, y = lerp(mx + 80, mx + 140, v), lerp(my + 120, vy, ei(v, 0, 1))
        else:
            v = (u - 0.3) / 0.7
            x = lerp(mx + 140, xb - 30 if t > t_bhe else vx1 - 60, min(1, v)) if t_san < t or v < 0.4 else mx + 140
            x = lerp(mx + 140, (xb - 30) if t > t_bhe else (vx1 - 60), min(1.0, v))
            y = vy + 40 * math.sin(k * 1.7 + t)
        if u < 1.4:
            particula(d, x, y, col, forma, 13)
    if t > t_bhe + 0.5:
        pildora(d, W / 2, 1330, "NO CRUZAN LA BARRERA HEMATOENCEFÁLICA", CIAN, F(F_MONO, 26))


def esc_ovlt(fr, d, fx, t, dur, esc):
    t_ovlt = tpal(esc, "OVLT,")
    t_pla = tpal(esc, "fosfolipasa")
    t_cox = tpal(esc, "COX-2,")
    t_ara = tpal(esc, "araquidónico")
    t_pge = tpal(esc, "E2.")
    fijar(T=37.0, SP=37.0, fase="SEÑAL")
    # endotelio del OVLT (sin BHE): células con huecos
    q = ei(t, 0, 0.5)
    y0 = 560
    vaso(d, 60, W - 60, y0 - 50, 70, t)
    for k in range(7):
        x = 90 + k * 135
        d.rounded_rectangle([x, y0, x + 110, y0 + 50], radius=16, fill=mix(PANEL, CORAL, 0.25 * q),
                            outline=mix(BG, CORAL, 0.7 * q), width=3)
    fx.en(t_ovlt, "ok", vol=0.7)
    if t > t_ovlt:
        pildora(d, W / 2, y0 + 105, "OVLT · ENDOTELIO SIN BHE", CORAL, F(F_MONO, 28), fill=BG)
        for k in range(6):
            nom, col, forma = CITOCINAS[k % 3]
            u = ((t - t_ovlt) * 0.6 + k / 6) % 1
            particula(d, 150 + k * 150, lerp(y0 - 70, y0 - 6, u), col, forma, 11)
    # cascada bioquímica
    filas = [("Fosfolípidos de membrana", t_pla - 0.3, GRIS, None),
             ("Ácido araquidónico", t_ara - 0.6, AMBAR, ("FOSFOLIPASA A₂", t_pla)),
             ("Prostaglandina E₂", t_pge - 0.3, CORAL, ("COX-2", t_cox))]
    for i, (txt, tz, col, enz) in enumerate(filas):
        fx.en(tz, "tic")
        q = eo(t, tz, 0.45)
        if q <= 0:
            continue
        y = 800 + i * 230
        nodo(d, W / 2, y, txt, col, w=640, h=100, f=F(F_BOLD, 40))
        if enz:
            nom, te = enz
            if t > te - 0.1:
                flecha_v(d, W / 2, y - 180, y - 56, VERDE if i == 1 else VIOLETA)
                pildora(d, W / 2 + 230, y - 115, nom, VERDE if i == 1 else VIOLETA, F(F_MONO, 28), fill=BG)
    fx.en(t_pge, "ok")
    if t > t_pge + 0.2:
        pildora(d, W / 2, 1365, "PGE₂ → difunde a las neuronas preópticas", CORAL, F(F_SEMI, 30), fill=BG)


def neurona(d, cx, cy, r, t, col=VIOLETA):
    for k in range(7):
        a = 2 * math.pi * k / 7 + 0.3
        L = r * (1.6 + 0.3 * math.sin(k * 2))
        x1, y1 = cx + L * math.cos(a), cy + L * math.sin(a)
        d.line([(cx, cy), (x1, y1)], fill=mix(BG, col, 0.7), width=6)
        for s in (-1, 1):
            d.line([(x1, y1), (x1 + 34 * math.cos(a + s * 0.5), y1 + 34 * math.sin(a + s * 0.5))],
                   fill=mix(BG, col, 0.6), width=4)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=mix(PANEL, col, 0.3), outline=col, width=4)
    d.ellipse([cx - r * 0.42, cy - r * 0.42, cx + r * 0.42, cy + r * 0.42], fill=mix(PANEL, col, 0.6))


def esc_ep3(fr, d, fx, t, dur, esc):
    t_ep3 = tpal(esc, "EP3")
    t_amp = tpal(esc, "AMPc")
    t_ele = tpal(esc, "eleva")
    t_37 = tpal(esc, "37")
    t_frio = tpal(esc, "frío.")
    sp = lerp(37.0, 39.0, ei(t, t_ele, 1.0))
    fijar(T=37.0, SP=sp, fase="SP ↑")
    cx, cy, r = 300, 760, 110
    neurona(d, cx, cy, r, t)
    d.text((cx, cy + 250), "NEURONA PREÓPTICA", font=F(F_MONO, 24), fill=VIOLETA, anchor="mm")
    # receptor EP3 en la membrana (lado derecho)
    rx, ry = cx + r, cy - 10
    d.rectangle([rx - 6, ry - 30, rx + 22, ry + 30], fill=VIOLETA if t > t_ep3 else GRIS)
    u = ei(t, 0.2, max(0.6, t_ep3 - 0.2))
    px = lerp(W - 140, rx + 44, u)
    particula(d, px, ry, CORAL, "hex", 22)
    d.text((px, ry - 44), "PGE₂", font=F(F_MONO, 26), fill=CORAL, anchor="mm")
    fx.en(t_ep3, "ok", vol=0.7)
    if t > t_ep3:
        pildora(d, rx + 70, ry + 80, "EP3", VIOLETA, F(F_MONO, 30), fill=BG)
    fx.en(t_amp, "tic")
    if t > t_amp:
        d.text((cx, cy), "↓AMPc", font=F(F_BLACK, 34), fill=BLANCO, anchor="mm")
    fx.en(t_ele, "swoosh", vol=0.7)
    if t > t_ele - 0.3:
        dial(d, 780, 900, 220, sp, 37.0, grosor=30)
    fx.en(t_frio, "alerta", vol=0.6)
    if t > t_37:
        tarjeta(d, [80, 1110, W - 80, 1320], borde=CIAN)
        d.text((W / 2, 1165), "T actual  <  nuevo set point", font=F(F_MONO, 30), fill=GRIS, anchor="mm")
        d.text((W / 2, 1240), f"37.0 °C  <  {sp:.1f} °C", font=F(F_BLACK, 62), fill=BLANCO, anchor="mm")
        if t > t_frio:
            pildora(d, W / 2, 1375, "EL HIPOTÁLAMO \"SIENTE FRÍO\"", CIAN, F(F_MONO, 30), fill=mix(BG, CIAN, 0.12))


def icono_vaso(d, cx, cy, t, act):
    k = 0.45 * ei(t, act, 0.8) if act is not None else 0
    for s in (-1, 1):
        y = cy + s * (40 - 26 * k)
        d.line([(cx - 110, cy + s * 40), (cx - 40, y), (cx + 40, y), (cx + 110, cy + s * 40)], fill=CORAL, width=7)


def icono_escalofrio(d, cx, cy, t):
    for j in range(3):
        pts = []
        for i in range(12):
            x = cx - 110 + i * 20
            pts.append((x + 3 * math.sin(t * 40 + j), cy - 40 + j * 40 + (12 if i % 2 else -12)))
        d.line(pts, fill=AMBAR, width=5)


def icono_grasa(d, cx, cy, t):
    for i in range(3):
        for j in range(2):
            x, y = cx - 80 + i * 80, cy - 30 + j * 60
            d.ellipse([x - 32, y - 26, x + 32, y + 26], fill=mix(PANEL, (200, 120, 60), 0.6),
                      outline=(220, 140, 70), width=3)
            for m in range(3):
                d.ellipse([x - 16 + m * 12, y - 4, x - 10 + m * 12, y + 2], fill=(255, 210, 120))
    fl = 1 + 0.15 * math.sin(t * 8)
    d.polygon([(cx + 120, cy - 50 * fl), (cx + 100, cy + 10), (cx + 140, cy + 10)], fill=CORAL)


def icono_cobija(d, cx, cy, t):
    d.ellipse([cx - 40, cy - 70, cx + 40, cy + 10], fill=mix(PANEL, BLANCO, 0.5))
    d.rounded_rectangle([cx - 120, cy - 10, cx + 120, cy + 70], radius=30, fill=mix(PANEL, VIOLETA, 0.6),
                        outline=VIOLETA, width=4)
    for k in range(4):
        d.line([(cx - 90 + k * 60, cy), (cx - 90 + k * 60, cy + 60)], fill=mix(PANEL, VIOLETA, 0.9), width=3)


def esc_efectora(fr, d, fx, t, dur, esc):
    t_vc = tpal(esc, "vasoconstricción")
    t_esc = tpal(esc, "escalofríos,")
    t_gra = tpal(esc, "grasa")
    t_abr = tpal(esc, "abrigo.")
    t_sube = tpal(esc, "sube")
    temp = lerp(37.0, 39.0, ei(t, t_sube - 0.2, max(0.8, dur - t_sube - 0.6)))
    fijar(T=temp, SP=39.0, fase="ESCALOFRÍO" if temp < 38.9 else "MESETA")
    items = [("Vasoconstricción", "periférica · piel fría", CORAL, t_vc, icono_vaso),
             ("Escalofríos", "termogénesis tiritante", AMBAR, t_esc, icono_escalofrio),
             ("Grasa parda", "UCP1 · no tiritante", (230, 150, 80), t_gra, icono_grasa),
             ("Conducta", "buscar abrigo", VIOLETA, t_abr, icono_cobija)]
    for i, (tit, sub, col, tz, ic) in enumerate(items):
        fx.en(tz, "pop", vol=0.7)
        q = eo(t, tz, 0.45)
        if q <= 0:
            continue
        r_, c_ = divmod(i, 2)
        x0, y0 = 60 + c_ * 490, 470 + r_ * 340
        tarjeta(d, [x0, y0, x0 + 470, y0 + 320], borde=col)
        cx = x0 + 235
        if ic is icono_vaso:
            ic(d, cx, y0 + 125, t, tz)
        else:
            ic(d, cx, y0 + 125, t)
        d.text((cx, y0 + 235), tit, font=F(F_BLACK, 40), fill=BLANCO, anchor="mm")
        d.text((cx, y0 + 285), sub, font=F(F_MED, 26), fill=GRIS, anchor="mm")
    fx.en(t_sube, "ok")
    if t > t_sube - 0.3:
        x0, x1, y = 110, W - 110, 1270
        esc_ = lambda v: x0 + (v - 36.0) / (40.0 - 36.0) * (x1 - x0)
        d.rounded_rectangle([x0, y - 18, x1, y + 18], radius=18, fill=(30, 44, 64))
        d.rounded_rectangle([x0, y - 18, esc_(temp), y + 18], radius=18, fill=color_temp(temp))
        xs = esc_(39.0)
        d.line([(xs, y - 44), (xs, y + 44)], fill=BLANCO, width=4)
        d.text((xs, y - 66), "SP 39 °C", font=F(F_MONO, 26), fill=BLANCO, anchor="mm")
        d.text((x0, y + 60), f"T {temp:.1f} °C", font=F(F_BLACK, 42), fill=color_temp(temp), anchor="lm")


def esc_fases(fr, d, fx, t, dur, esc):
    t_e = tpal(esc, "escalofrío,")
    t_m = tpal(esc, "meseta,")
    t_d = tpal(esc, "defervescencia,")
    t_s = tpal(esc, "sudoración")
    box = [60, 470, W - 60, 1150]
    tarjeta(d, box, r=24)
    gx0, gx1, gy0, gy1 = box[0] + 110, box[2] - 40, box[1] + 60, box[3] - 90
    Y = lambda v: gy1 - (v - 36.5) / (40.0 - 36.5) * (gy1 - gy0)
    for v in (37, 38, 39, 40):
        d.line([(gx0, Y(v)), (gx1, Y(v))], fill=(30, 44, 64), width=2)
        d.text((gx0 - 16, Y(v)), f"{v} °C", font=F(F_MONO_M, 22), fill=GRIS, anchor="rm")
    d.text(((gx0 + gx1) / 2, gy1 + 50), "tiempo →", font=F(F_MONO_M, 24), fill=GRIS, anchor="mm")
    # set point (escalón) y temperatura (con retraso)
    xs = np.linspace(0, 1, 400)

    def sp(u):
        return 39.0 if 0.12 <= u < 0.72 else 37.0

    temps, T = [], 37.0
    for u in xs:
        T += (sp(u) - T) * 0.022
        temps.append(T)
    X = lambda u: gx0 + u * (gx1 - gx0)
    prog = ei(t, 0.2, max(1.0, t_s - 0.2))
    n = max(2, int(len(xs) * prog))
    zonas = [(0.12, 0.32, CIAN, "1 · ESCALOFRÍO", "T < SP", t_e), (0.32, 0.72, AMBAR, "2 · MESETA", "T = SP", t_m),
             (0.72, 0.98, CORAL, "3 · DEFERVESCENCIA", "T > SP", t_d)]
    for a, b, col, nom, sub, tz in zonas:
        if t > tz:
            d.rectangle([X(a), gy0, X(b), gy1], fill=mix(PANEL, col, 0.12))
    sp_pts = [(X(u), Y(sp(u))) for u in xs[:n]]
    for i in range(0, len(sp_pts) - 1, 2):
        d.line([sp_pts[i], sp_pts[i + 1]], fill=BLANCO, width=3)
    t_pts = [(X(u), Y(v)) for u, v in zip(xs[:n], temps[:n])]
    g.trazo(d, t_pts, CORAL, 5)
    if t_pts:
        g.cabeza(d, *t_pts[-1], CORAL, 7)
    d.text((gx1, gy0 - 22), "— T central    - - set point", font=F(F_MONO_M, 22), fill=GRIS, anchor="rm")
    k = min(n - 1, len(temps) - 1)
    fijar(T=temps[k], SP=sp(xs[k]))
    for i, (a, b, col, nom, sub, tz) in enumerate(zonas):
        fx.en(tz, "ok" if i == 1 else "tic")
        q = eo(t, tz, 0.4)
        if q <= 0:
            continue
        ESTADO["fase"] = nom.split("· ")[1]
        y = 1205 + i * 70
        pildora(d, 300, y, nom, col, F(F_MONO, 28), fill=BG)
        txt = {0: "vasoconstricción · tiritona", 1: "piel caliente · equilibrio",
               2: "sudoración · vasodilatación"}[i]
        d.text((540, y), f"{sub}: {txt}", font=F(F_SEMI, 28), fill=BLANCO, anchor="lm")


def bloqueo(d, x, y, col=CORAL):
    d.line([(x - 22, y - 22), (x + 22, y + 22)], fill=col, width=8)
    d.line([(x - 22, y + 22), (x + 22, y - 22)], fill=col, width=8)


def esc_antipireticos(fr, d, fx, t, dur, esc):
    t_aine = tpal(esc, "AINEs")
    t_pge = tpal(esc, "PGE2;")
    t_gc = tpal(esc, "glucocorticoides")
    t_reg = tpal(esc, "normaliza")
    t_fis = tpal(esc, "físicos.")
    sp = 39.0 - 2.0 * ei(t, t_reg, 1.0)
    fijar(T=lerp(39.0, 37.4, ei(t, t_reg + 0.3, 1.6)), SP=sp, fase="DEFERVESCENCIA" if t > t_reg else "MESETA")
    cx = 380
    nodos = [("Citocinas", AMBAR), ("Fosfolipasa A₂", VIOLETA), ("Ác. araquidónico", AMBAR), ("COX-2", VIOLETA),
             ("PGE₂", CORAL), ("↑ Set point", CORAL)]
    ys = [500 + i * 140 for i in range(len(nodos))]
    for i, ((txt, col), y) in enumerate(zip(nodos, ys)):
        q = eo(t, 0.1 + i * 0.12, 0.4)
        if q <= 0:
            continue
        apagado = (t > t_gc and i in (0, 1)) or (t > t_aine and i in (3, 4, 5))
        nodo(d, cx, y, txt, col, w=520, h=92, activo=not apagado)
        if i < len(nodos) - 1:
            flecha_v(d, cx, y + 48, y + 92, mix(BG, GRIS, 0.8), 4)
    # fármacos
    farmacos = [("AINEs · paracetamol", ys[3], t_aine, VERDE), ("Glucocorticoides", (ys[0] + ys[1]) / 2, t_gc, CIAN)]
    for txt, y, tz, col in farmacos:
        fx.en(tz, "alerta", vol=0.5)
        if t > tz:
            box = pildora(d, 860, y, txt, col, F(F_MONO, 26), fill=BG)
            d.line([(box[0], y), (cx + 270, y)], fill=col, width=4)
            bloqueo(d, cx + 290, y, col)
    if t > t_pge:
        bloqueo(d, cx + 290, ys[4], VERDE)
    fx.en(t_reg, "ok")
    if t > t_reg:
        pildora(d, 860, ys[5], f"SP {sp:.1f} °C ↓", VERDE, F(F_MONO, 30), fill=mix(BG, VERDE, 0.12))
    fx.en(t_fis, "tic")
    if t > t_fis - 0.4:
        tarjeta(d, [60, 1330, W - 60, 1420], borde=AMBAR, r=22)
        d.text((W / 2, 1375), "Hipertermia: medios físicos (no antipiréticos)", font=F(F_SEMI, 32), fill=AMBAR,
               anchor="mm")


def esc_perlas(fr, d, fx, t, dur, esc):
    t_g = tpal(esc, "grado")
    t_10 = tpal(esc, "10")
    t_o2 = tpal(esc, "oxígeno,")
    t_fa = tpal(esc, "Faget,")
    t_ti = tpal(esc, "tifoidea")
    t_41 = tpal(esc, "41.5")
    t_urg = tpal(esc, "urgencia.")
    fijar(T=38.0, SP=38.0, fase="CLÍNICA")
    if t > t_41:
        fijar(T=41.6, SP=41.6, fase="HIPERPIREXIA")
    tarjetas = [
        (t_g - 0.2, CORAL, "+1 °C", [("FC  +10 lpm", t_10), ("VO₂  ≈ +10 %", t_o2)]),
        (t_fa - 0.2, VIOLETA, "Faget", [("Fiebre SIN taquicardia", t_fa), ("Tifoidea · Legionella", t_ti)]),
        (t_41 - 0.2, (255, 50, 70), "> 41.5", [("Hiperpirexia", t_41), ("URGENCIA", t_urg)]),
    ]
    for i, (tz, col, grande, lineas) in enumerate(tarjetas):
        fx.en(tz + 0.2, "alerta" if i == 2 else "ok", vol=0.6)
        q = eo(t, tz, 0.45)
        if q <= 0:
            continue
        y0 = 480 + i * 300
        xo = (1 - min(1, q)) * 300
        tarjeta(d, [60 + xo, y0, W - 60 + xo, y0 + 270], borde=col)
        d.text((230 + xo, y0 + 135), grande, font=F(F_BLACK, 76 if len(grande) < 6 else 64), fill=col, anchor="mm")
        d.line([(410 + xo, y0 + 40), (410 + xo, y0 + 230)], fill=mix(BG, col, 0.5), width=3)
        for j, (txt, tl) in enumerate(lineas):
            if t > tl:
                d.text((450 + xo, y0 + 95 + j * 80), txt, font=F(F_BOLD, 40), fill=BLANCO if j == 0 else GRIS,
                       anchor="lm")


def esc_resumen(fr, d, fx, t, dur, esc):
    pasos = [("Pirógeno exógeno", "LPS → TLR4", "LPS,", VERDE),
             ("Citocinas", "IL-1β · IL-6 · TNF-α", "citocinas,", AMBAR),
             ("OVLT", "sin barrera hematoencefálica", "OVLT,", CORAL),
             ("COX-2 → PGE₂", "fosfolipasa A₂ · ác. araquidónico", "COX-2,", CORAL),
             ("Receptor EP3", "↓ AMPc en neuronas preópticas", "EP3", VIOLETA),
             ("↑ Set point", "el hipotálamo \"siente frío\"", "aumento", CIAN),
             ("Producir y conservar calor", "vasoconstricción · escalofríos", "calor", CORAL)]
    fijar(T=39.0, SP=39.0, fase="MESETA")
    for i, (tit, sub, clave, col) in enumerate(pasos):
        tz = tpal(esc, clave)
        fx.en(tz, "ok", vol=0.6)
        q = eo(t, tz - 0.15, 0.45)
        if q <= 0:
            continue
        y = 470 + i * 132
        xo = (1 - min(1, q)) * 400
        tarjeta(d, [60 + xo, y, W - 60 + xo, y + 116], borde=mix(BG, col, 0.7), r=22)
        d.ellipse([84 + xo, y + 26, 148 + xo, y + 90], fill=mix(BG, col, 0.2), outline=col, width=3)
        d.text((116 + xo, y + 58), str(i + 1), font=F(F_MONO, 32), fill=col, anchor="mm")
        d.text((175 + xo, y + 40), tit, font=F(F_BLACK, 38), fill=BLANCO, anchor="lm")
        d.text((175 + xo, y + 85), sub, font=F(F_MED, 25), fill=GRIS, anchor="lm")
        palomita(d, W - 115 + xo, y + 58, 1.1, col, clamp01((t - tz) / 0.4))


def esc_outro(fr, d, fx, t, dur, esc):
    fijar(T=37.0, SP=37.0, fase="NORMAL")
    t_g = tpal(esc, "Guarda")
    t_com = tpal(esc, "comentarios")
    t_s = tpal(esc, "sígueme")
    for i, (nom, col) in enumerate([("LPS", VERDE), ("IL-1β", AMBAR), ("PGE₂", CORAL), ("EP3", VIOLETA)]):
        q = eo(t, 0.1 + i * 0.12, 0.4)
        if q <= 0:
            continue
        x = 60 + (W - 120) * (i + 0.5) / 4
        tarjeta(d, [x - 112, 520, x + 112, 690], borde=mix(BG, col, 0.6), r=24)
        d.text((x, 605), nom, font=F(F_BLACK, int(50 * (1 + 0.04 * math.sin(t * 4 + i)))), fill=col, anchor="mm")
    taps = [t_g + 0.3, t_s + 0.1]
    fx.en(taps[0], "click")
    fx.en(taps[0] + 0.05, "ok", vol=0.6)
    fx.en(taps[1], "click")
    fx.en(taps[1] + 0.05, "ok", vol=0.8)
    q = eo(t, 0.2, 0.45)
    if q > 0:
        g.boton(d, W / 2, 900, 560 * min(1, q), 120, "GUARDADO" if t > taps[0] else "GUARDAR", CIAN, t > taps[0],
                "guardar")
    q = eo(t, 0.4, 0.45)
    if q > 0:
        g.boton(d, W / 2, 1060, 560 * min(1, q), 120, "SIGUIENDO" if t > taps[1] else "SEGUIR", VERDE, t > taps[1],
                "seguir")
    fx.en(t_com, "pop")
    if t > t_com:
        tarjeta(d, [120, 1170, W - 120, 1300], borde=VIOLETA, r=30)
        temas = ["Fisiopatología del choque", "Edema", "Insuficiencia cardiaca"]
        u = t - t_com
        tema = temas[int(u / 1.8) % 3]
        n = min(len(tema), int((u % 1.8) * 22))
        d.text((160, 1235), tema[:n] + ("|" if int(t * 3) % 2 == 0 else ""), font=F(F_MED, 40), fill=BLANCO,
               anchor="lm")
    objetivos = [(W / 2 + 220, 900), (W / 2 + 220, 1060)]
    pos = None
    if taps[0] - 0.8 < t < taps[1] + 0.6:
        if t < taps[0]:
            u = ei(t, taps[0] - 0.8, 0.8)
            pos = (lerp(W - 80, objetivos[0][0], u), lerp(H - 420, objetivos[0][1], u))
        elif t < taps[1] - 0.6:
            pos = objetivos[0]
        else:
            u = ei(t, taps[1] - 0.6, 0.6)
            pos = (objetivos[0][0], lerp(objetivos[0][1], objetivos[1][1], u))
    if pos:
        for tt in taps:
            if 0 <= t - tt < 0.4:
                r = 30 + (t - tt) * 160
                d.ellipse([pos[0] - r, pos[1] - r, pos[0] + r, pos[1] + r], outline=BLANCO, width=3)
        d.ellipse([pos[0] - 24, pos[1] - 24, pos[0] + 24, pos[1] + 24], fill=mix(BG, BLANCO, 0.85))


ANIM = {"intro": esc_intro, "definicion": esc_definicion, "termostato": esc_termostato, "exogenos": esc_exogenos,
        "endogenos": esc_endogenos, "ovlt": esc_ovlt, "ep3": esc_ep3, "efectora": esc_efectora, "fases": esc_fases,
        "antipireticos": esc_antipireticos, "perlas": esc_perlas, "resumen": esc_resumen, "outro": esc_outro}


# ----------------------------------------------------------------------------
# CABECERA Y MONITOR INFERIOR
# ----------------------------------------------------------------------------
def cabecera(d, idx, t_esc, dur, esc, total):
    m = 50
    d.rounded_rectangle([m, 58, W - m, 64], radius=3, fill=(30, 44, 64))
    prog = (idx + clamp01(t_esc / dur)) / total
    d.rounded_rectangle([m, 58, m + (W - 2 * m) * prog, 64], radius=3, fill=esc["acento"])
    d.text((m, 108), "FIEBRE · FISIOPATOLOGÍA", font=F(F_MONO_M, 24), fill=GRIS, anchor="lm")
    d.text((W - m, 108), f"{idx + 1:02d} / {total:02d}", font=F(F_MONO_M, 24), fill=GRIS, anchor="rm")
    p = eo(t_esc, 0.05, 0.5)
    if p > 0:
        a = min(1, p)
        yo = 30 * (1 - a)
        d.text((W / 2, 205 + yo), esc["kicker"], font=F(F_MONO, 30), fill=mix(BG, esc["acento"], a), anchor="mm")
        tam = 84
        while d.textlength(esc["titulo"], font=F(F_BLACK, tam)) > W - 110 and tam > 48:
            tam -= 2
        d.text((W / 2, 290 + yo), esc["titulo"], font=F(F_BLACK, tam), fill=mix(BG, BLANCO, a), anchor="mm")
        w = d.textlength(esc["titulo"], font=F(F_BLACK, tam))
        lw = w * ei(t_esc, 0.3, 0.5)
        d.rounded_rectangle([W / 2 - lw / 2, 352 + yo, W / 2 + lw / 2, 358 + yo], radius=3, fill=esc["acento"])
    if esc.get("paso"):
        for i in range(5):
            x = W / 2 + (i - 2) * 48
            d.ellipse([x - 9, 391, x + 9, 409], fill=esc["acento"] if i < esc["paso"] else (36, 52, 76))


def monitor(d, t, acento):
    d.line([(50, 1720), (W - 50, 1720)], fill=(24, 38, 58), width=2)
    T, SP, FC, fase = ESTADO["T"], ESTADO["SP"], ESTADO["FC"], ESTADO["fase"]
    celdas = [("T° CENTRAL", f"{T:.1f}", color_temp(T)), ("SET POINT", f"{SP:.1f}", color_temp(SP)),
              ("FC", f"{FC}", CORAL if FC > 100 else VERDE), ("FASE", fase, BLANCO)]
    for i, (nom, val, col) in enumerate(celdas):
        x = 50 + (W - 100) * (i + 0.5) / 4
        d.text((x, 1764), nom, font=F(F_MONO_M, 22), fill=GRIS, anchor="mm")
        f = F(F_BLACK, 50) if i < 3 else F(F_BOLD, 26 if len(val) > 9 else 32)
        d.text((x, 1818), val, font=f, fill=col, anchor="mm")
    a = 0.5 + 0.5 * math.sin(t * 4)
    d.ellipse([W - 62, 1748, W - 50, 1760], fill=mix(BG, CORAL, a))


# ----------------------------------------------------------------------------
if __name__ == "__main__":
    g.ESCENAS = ESCENAS
    g.ANIM = ANIM
    g.NOMBRE = "reel_fiebre"
    g.PAD = 0.65
    g.cabecera = cabecera
    g.monitor = monitor
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "."
    g.main()
    ruta = os.path.join(out, "guion_elevenlabs.txt")
    txt = open(ruta, encoding="utf-8").read()
    ini = txt.index("[ESCENA 01")
    cab = ("GUION PARA ELEVENLABS — FISIOPATOLOGÍA DE LA FIEBRE\n"
           "Las siglas están escritas como se pronuncian en español (interleucina uno beta, ciclooxigenasa dos,\n"
           "prostaglandina E dos, receptores E P tres, ene efe kappa be...) para que la voz no las lea en inglés.\n"
           "Los subtítulos del video las muestran en su forma escrita (IL-1β, COX-2, PGE2, EP3, NF-κB).\n"
           f"Genera un audio por escena (escena_01 ... escena_{len(ESCENAS):02d}) y colócalo en el tiempo indicado.\n\n")
    open(ruta, "w", encoding="utf-8").write(cab + txt[ini:])
