#!/usr/bin/env python3
"""Genera el sitio estático de la Historia Clínica de GNU Health.

Lee ``contenido.json``, copia las imágenes y el PDF, y escribe ``index.html``
y ``estilos.css``. Solo usa la biblioteca estándar de Python 3.
"""

from __future__ import annotations

import argparse
import html
import json
import shutil
import struct
import sys
import zlib
from pathlib import Path
from urllib.parse import quote

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent

CSS = """\
:root {
  --tinta: #1f2d3d;
  --tinta-suave: #52667a;
  --teal: #0b7285;
  --teal-oscuro: #075965;
  --teal-claro: #e6f4f6;
  --fondo: #f5f9fb;
  --blanco: #ffffff;
  --borde: #d9e2ec;
  --rojo: #c92a2a;
  --rojo-claro: #fff5f5;
  --verde: #2b8a3e;
  --verde-claro: #ebfbee;
  --ambar: #b7791f;
  --sombra: 0 18px 45px rgba(16, 42, 67, .10);
  --radio: 18px;
  --ancho: 1120px;
}

*,
*::before,
*::after {
  box-sizing: border-box;
}

html {
  scroll-behavior: smooth;
  scroll-padding-top: 5.5rem;
}

body {
  margin: 0;
  color: var(--tinta);
  background: var(--blanco);
  font-family: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue",
    Arial, "Noto Sans", sans-serif;
  font-size: 1.0625rem;
  line-height: 1.65;
  -webkit-font-smoothing: antialiased;
}

img {
  max-width: 100%;
  height: auto;
}

a {
  color: var(--teal-oscuro);
  text-decoration-thickness: .08em;
  text-underline-offset: .18em;
}

a:hover {
  color: var(--teal);
}

:focus-visible {
  outline: 3px solid #f59f00;
  outline-offset: 3px;
}

.contenedor {
  width: min(var(--ancho), calc(100% - 2.5rem));
  margin-inline: auto;
}

.saltar {
  position: absolute;
  left: 1rem;
  top: -4rem;
  z-index: 100;
  padding: .7rem 1rem;
  border-radius: .6rem;
  background: var(--blanco);
  color: var(--teal-oscuro);
  font-weight: 700;
  box-shadow: var(--sombra);
}

.saltar:focus {
  top: 1rem;
}

/* Cabecera */
.cabecera {
  position: relative;
  overflow: hidden;
  padding: clamp(3rem, 7vw, 5.5rem) 0 clamp(2.5rem, 5vw, 4rem);
  color: #fff;
  background:
    radial-gradient(circle at 88% 18%, rgba(255, 255, 255, .18), transparent 24rem),
    radial-gradient(circle at 8% 90%, rgba(99, 230, 190, .16), transparent 22rem),
    linear-gradient(135deg, #063d4a 0%, #0b7285 58%, #0f8a9e 100%);
}

.cabecera::after {
  content: "";
  position: absolute;
  right: -7rem;
  bottom: -12rem;
  width: 32rem;
  height: 32rem;
  border: 1px solid rgba(255, 255, 255, .16);
  border-radius: 50%;
  box-shadow: 0 0 0 4rem rgba(255, 255, 255, .035),
    0 0 0 8rem rgba(255, 255, 255, .025);
  pointer-events: none;
}

.cabecera .contenedor {
  position: relative;
  z-index: 1;
}

.eyebrow {
  margin: 0 0 .9rem;
  color: #b8f2e6;
  font-size: .78rem;
  font-weight: 800;
  letter-spacing: .16em;
  text-transform: uppercase;
}

.cabecera h1 {
  max-width: 18ch;
  margin: 0;
  font-size: clamp(2.2rem, 5.4vw, 4.2rem);
  line-height: 1.06;
  letter-spacing: -.035em;
}

.subtitulo {
  margin: 1.1rem 0 0;
  color: #d7f4f8;
  font-size: clamp(1.05rem, 2.1vw, 1.3rem);
  font-weight: 500;
}

.autoria {
  margin: .65rem 0 0;
  color: #b8f2e6;
  font-size: .98rem;
}

.acciones {
  display: flex;
  flex-wrap: wrap;
  gap: .8rem;
  margin-top: 2rem;
}

.boton {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  min-height: 2.9rem;
  padding: .72rem 1.25rem;
  border: 1px solid transparent;
  border-radius: .75rem;
  font-weight: 750;
  text-decoration: none;
  transition: transform .16s ease, background-color .16s ease,
    border-color .16s ease;
}

.boton:hover {
  transform: translateY(-1px);
}

.boton-primario {
  background: #fff;
  color: var(--teal-oscuro);
}

.boton-primario:hover {
  background: #e8fbff;
  color: var(--teal-oscuro);
}

.boton-secundario {
  border-color: rgba(255, 255, 255, .55);
  color: #fff;
}

.boton-secundario:hover {
  border-color: #fff;
  background: rgba(255, 255, 255, .10);
  color: #fff;
}

.aviso-cabecera {
  max-width: 52rem;
  margin: 1.7rem 0 0;
  padding: .7rem 1rem;
  border-left: 3px solid #f7c948;
  background: rgba(0, 0, 0, .14);
  color: #fff7db;
  font-size: .94rem;
}

/* Índice */
.indice {
  position: sticky;
  top: 0;
  z-index: 20;
  border-bottom: 1px solid var(--borde);
  background: rgba(255, 255, 255, .96);
  backdrop-filter: blur(8px);
}

.indice .contenedor {
  display: flex;
  gap: .25rem;
  overflow-x: auto;
  padding-block: .45rem;
  scrollbar-width: thin;
}

.indice a {
  flex: 0 0 auto;
  padding: .45rem .7rem;
  border-radius: .5rem;
  color: var(--tinta-suave);
  font-size: .88rem;
  font-weight: 650;
  text-decoration: none;
  white-space: nowrap;
}

.indice a:hover {
  background: var(--teal-claro);
  color: var(--teal-oscuro);
}

/* Secciones */
.seccion {
  padding: clamp(3rem, 6vw, 5rem) 0;
}

.seccion-alt {
  border-block: 1px solid var(--borde);
  background: var(--fondo);
}

.seccion h2 {
  margin: 0 0 1.5rem;
  color: var(--teal-oscuro);
  font-size: clamp(1.6rem, 3.2vw, 2.25rem);
  line-height: 1.15;
  letter-spacing: -.025em;
}

.seccion h2::after {
  content: "";
  display: block;
  width: 3.2rem;
  height: .25rem;
  margin-top: .7rem;
  border-radius: 99px;
  background: #63e6be;
}

.entradilla {
  max-width: 70ch;
  margin: 0;
  color: #34495e;
  font-size: clamp(1.1rem, 2.2vw, 1.3rem);
  line-height: 1.7;
}

.nota-datos {
  display: inline-block;
  margin: 1.5rem 0 0;
  padding: .55rem .9rem;
  border: 1px solid #ffe3a3;
  border-radius: .6rem;
  background: #fff9e6;
  color: #7a4f00;
  font-size: .92rem;
  font-weight: 650;
}

.rejilla {
  display: grid;
  gap: 1.4rem;
}

.rejilla-2 {
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 26rem), 1fr));
}

.rejilla-3 {
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 18rem), 1fr));
}

/* Tarjetas */
.tarjeta {
  position: relative;
  padding: 1.5rem;
  border: 1px solid var(--borde);
  border-top: 5px solid var(--teal);
  border-radius: var(--radio);
  background: var(--blanco);
  box-shadow: 0 8px 24px rgba(16, 42, 67, .055);
}

.tarjeta h3 {
  margin: 0 0 .65rem;
  color: var(--teal-oscuro);
  font-size: 1.15rem;
}

.tarjeta p {
  margin: 0;
  color: var(--tinta-suave);
}

.tarjeta-problema {
  border-top-color: var(--rojo);
}

.tarjeta-problema h3 {
  color: var(--rojo);
}

.tarjeta-beneficio {
  border-top-color: var(--verde);
}

.tarjeta-beneficio h3 {
  color: var(--verde);
}

/* Figuras */
.figura {
  margin: 0;
  overflow: hidden;
  border: 1px solid var(--borde);
  border-radius: var(--radio);
  background: var(--blanco);
  box-shadow: var(--sombra);
}

.figura img {
  display: block;
  width: 100%;
  height: auto;
  background: #f8fafc;
}

.enlace-imagen {
  display: block;
  background: #f8fafc;
}

.enlace-imagen:focus-visible {
  outline-offset: -3px;
}

.enlace-imagen img {
  transition: filter .16s ease;
}

.enlace-imagen:hover img {
  filter: brightness(.96);
}

.figura figcaption {
  padding: 1rem 1.2rem 1.1rem;
  border-top: 1px solid var(--borde);
  color: var(--tinta-suave);
  font-size: .95rem;
}

.figura-destacada figcaption {
  color: var(--teal-oscuro);
  font-weight: 750;
}

/* Módulos */
.modulo {
  display: flex;
  flex-direction: column;
  gap: .65rem;
}

.modulo h3 {
  margin: 0;
  font-size: 1.08rem;
  overflow-wrap: anywhere;
}

.modulo h3 a {
  color: var(--teal-oscuro);
  text-decoration: none;
}

.modulo h3 a:hover {
  text-decoration: underline;
}

.modulo p {
  margin: 0;
}

.modulo .ruta {
  display: block;
  margin-top: auto;
  padding: .55rem .7rem;
  overflow-x: auto;
  border: 1px solid #cfe0e6;
  border-radius: .55rem;
  background: #f2f9fa;
  color: #315c66;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: .8rem;
  white-space: nowrap;
}

/* Galería */
.galeria {
  display: grid;
  grid-template-columns: repeat(auto-fit, minmax(min(100%, 20rem), 1fr));
  gap: 1.2rem;
}

.galeria .figura img {
  height: 20rem;
  padding: .65rem;
  object-fit: contain;
}

.galeria .figura figcaption {
  min-height: 5.2rem;
}

/* Trabajo futuro */
.futuro {
  display: grid;
  grid-template-columns: minmax(0, 1.15fr) minmax(0, .85fr);
  gap: 1.5rem;
  align-items: start;
}

.maqueta {
  position: relative;
}

.etiqueta-maqueta {
  position: absolute;
  top: .9rem;
  left: .9rem;
  z-index: 1;
  padding: .3rem .6rem;
  border-radius: 99px;
  background: #fff3bf;
  color: #7a4f00;
  font-size: .72rem;
  font-weight: 800;
  letter-spacing: .08em;
  text-transform: uppercase;
}

.aviso-maqueta {
  margin: 0 0 1rem;
  padding: .8rem 1rem;
  border: 1px solid #ffe3a3;
  border-radius: .7rem;
  background: #fff9e6;
  color: #7a4f00;
  font-weight: 650;
}

.lista-ideas,
.lista-limites,
.pasos {
  margin: 0;
  padding-left: 1.25rem;
}

.lista-ideas li,
.lista-limites li,
.pasos li {
  margin: .55rem 0;
  padding-left: .3rem;
}

.lista-ideas li::marker {
  color: var(--teal);
}

/* Instalación y límites */
.instalacion {
  display: grid;
  grid-template-columns: minmax(0, 1.2fr) minmax(0, .8fr);
  gap: 2rem;
  align-items: start;
}

.panel-limites {
  padding: 1.5rem;
  border: 1px solid #ffd8a8;
  border-radius: var(--radio);
  background: #fff9f2;
}

.panel-limites h2 {
  margin-top: 0;
  color: #9c4a00;
}

.panel-limites h2::after {
  background: #ffa94d;
}

.panel-limites li::marker {
  color: #d9480f;
}

.pasos {
  counter-reset: paso;
  padding-left: 0;
  list-style: none;
}

.pasos li {
  position: relative;
  min-height: 2.2rem;
  margin: .8rem 0;
  padding-left: 3rem;
}

.pasos li::before {
  counter-increment: paso;
  content: counter(paso);
  position: absolute;
  left: 0;
  top: .05rem;
  display: grid;
  width: 2.1rem;
  height: 2.1rem;
  place-items: center;
  border-radius: 50%;
  background: var(--teal);
  color: #fff;
  font-size: .9rem;
  font-weight: 800;
}

/* Pie */
.pie {
  padding: 2.6rem 0;
  color: #cfe6ec;
  background: #102a43;
}

.pie p {
  margin: .45rem 0;
}

.pie strong {
  color: #fff;
}

.pie a {
  color: #99e9f2;
}

.pie a:hover {
  color: #fff;
}

.pie .meta {
  margin-top: 1.1rem;
  color: #9fb3c8;
  font-size: .9rem;
}

/* Impresión */
@media print {
  .indice,
  .saltar,
  .acciones {
    display: none;
  }

  body {
    color: #000;
    background: #fff;
    font-size: 11pt;
  }

  .cabecera,
  .pie {
    color: #000;
    background: #fff;
  }

  .cabecera h1,
  .subtitulo,
  .autoria,
  .eyebrow,
  .aviso-cabecera,
  .pie strong,
  .pie a {
    color: #000;
  }

  .seccion {
    padding: 1.2rem 0;
    break-inside: avoid;
  }

  .figura,
  .tarjeta,
  .panel-limites {
    box-shadow: none;
    break-inside: avoid;
  }

  a[href]::after {
    content: " (" attr(href) ")";
    font-size: .8em;
    font-weight: 400;
  }

  .enlace-imagen::after {
    content: none;
  }
}

@media (max-width: 760px) {
  .contenedor {
    width: min(100% - 1.5rem, var(--ancho));
  }

  .futuro,
  .instalacion {
    grid-template-columns: 1fr;
  }

  .galeria .figura img {
    height: 15rem;
  }

  .galeria .figura figcaption {
    min-height: 0;
  }
}

@media (prefers-reduced-motion: reduce) {
  html {
    scroll-behavior: auto;
  }

  *,
  *::before,
  *::after {
    transition-duration: .01ms !important;
  }
}
"""

FAVICON_SVG = """\
<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64" role="img">
  <title>Historia Clínica · GNU Health</title>
  <defs>
    <linearGradient id="fondo" x1="0" y1="0" x2="0" y2="64" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#0f8a9e"/>
      <stop offset="1" stop-color="#075965"/>
    </linearGradient>
  </defs>
  <rect width="64" height="64" rx="14" fill="url(#fondo)"/>
  <g fill="#ffffff">
    <rect x="26" y="13" width="12" height="38" rx="3.5"/>
    <rect x="13" y="26" width="38" height="12" rx="3.5"/>
  </g>
</svg>
"""

# Colores del icono, en el mismo orden que la cabecera del sitio.
FAVICON_ARRIBA = (15, 138, 158)
FAVICON_ABAJO = (7, 89, 101)


def _dentro_redondeado(
    x: float, y: float, x0: float, y0: float, x1: float, y1: float, radio: float
) -> bool:
    """Indica si un punto cae dentro de un rectángulo con esquinas redondeadas."""
    if x < x0 or x > x1 or y < y0 or y > y1:
        return False
    cx = min(max(x, x0 + radio), x1 - radio)
    cy = min(max(y, y0 + radio), y1 - radio)
    dx = x - cx
    dy = y - cy
    return dx * dx + dy * dy <= radio * radio


def _fragmento_png(tipo: bytes, datos: bytes) -> bytes:
    """Arma un chunk PNG con su longitud y CRC."""
    crc = zlib.crc32(tipo + datos) & 0xFFFFFFFF
    return struct.pack(">I", len(datos)) + tipo + datos + struct.pack(">I", crc)


def crear_favicon_png(tamano: int) -> bytes:
    """Dibuja el icono y devuelve un PNG RGBA sin dependencias externas."""
    muestras = 4  # supermuestreo por eje para bordes suaves
    # Coordenadas normalizadas sobre un lienzo de 64 x 64.
    cruz_vertical = (26 / 64, 13 / 64, 38 / 64, 51 / 64, 3.5 / 64)
    cruz_horizontal = (13 / 64, 26 / 64, 51 / 64, 38 / 64, 3.5 / 64)

    filas = bytearray()
    for fila in range(tamano):
        filas.append(0)  # filtro "none" de PNG
        for columna in range(tamano):
            r = g = b = 0
            cubiertos = 0
            for sub_y in range(muestras):
                y = (fila + (sub_y + 0.5) / muestras) / tamano
                mezcla = y
                fondo = tuple(
                    round(arriba + (abajo - arriba) * mezcla)
                    for arriba, abajo in zip(FAVICON_ARRIBA, FAVICON_ABAJO)
                )
                for sub_x in range(muestras):
                    x = (columna + (sub_x + 0.5) / muestras) / tamano
                    if not _dentro_redondeado(x, y, 0.0, 0.0, 1.0, 1.0, 14 / 64):
                        continue
                    if _dentro_redondeado(x, y, *cruz_vertical) or _dentro_redondeado(
                        x, y, *cruz_horizontal
                    ):
                        color = (255, 255, 255)
                    else:
                        color = fondo
                    r += color[0]
                    g += color[1]
                    b += color[2]
                    cubiertos += 1
            total = muestras * muestras
            if cubiertos:
                filas.extend((r // cubiertos, g // cubiertos, b // cubiertos))
            else:
                filas.extend((0, 0, 0))
            filas.append(round(255 * cubiertos / total))

    cabecera = struct.pack(">IIBBBBB", tamano, tamano, 8, 6, 0, 0, 0)
    return (
        b"\x89PNG\r\n\x1a\n"
        + _fragmento_png(b"IHDR", cabecera)
        + _fragmento_png(b"IDAT", zlib.compress(bytes(filas), 9))
        + _fragmento_png(b"IEND", b"")
    )


def esc(valor: object) -> str:
    """Escapa texto para usarlo en HTML."""
    return html.escape(str(valor), quote=True)


def leer_dimensiones_png(ruta: Path) -> tuple[int | None, int | None]:
    """Lee ancho y alto de un PNG sin dependencias externas."""
    try:
        with ruta.open("rb") as archivo:
            cabecera = archivo.read(24)
    except OSError:
        return None, None
    if len(cabecera) < 24 or cabecera[:8] != b"\x89PNG\r\n\x1a\n":
        return None, None
    ancho, alto = struct.unpack(">II", cabecera[16:24])
    return ancho, alto


def imagen_html(
    archivo: str,
    alt: str,
    *,
    pie: str | None = None,
    clase_figura: str = "figura",
    clase_img: str | None = None,
    etiqueta: str | None = None,
    ruta_assets: Path | None = None,
    enlazar: bool = True,
) -> str:
    """Construye una figura con imagen, texto alternativo y pie opcional."""
    ancho = alto = None
    if ruta_assets is not None:
        ancho, alto = leer_dimensiones_png(ruta_assets / archivo)

    atributos = [f'src="{esc(archivo)}"', f'alt="{esc(alt)}"']
    if ancho and alto:
        atributos.extend([f'width="{ancho}"', f'height="{alto}"'])
    atributos.extend(['loading="lazy"', 'decoding="async"'])
    if clase_img:
        atributos.append(f'class="{esc(clase_img)}"')

    imagen = f'<img {" ".join(atributos)}>'
    if enlazar:
        imagen = f'<a class="enlace-imagen" href="{esc(archivo)}">{imagen}</a>'

    partes = [f'<figure class="{esc(clase_figura)}">']
    if etiqueta:
        partes.append(f'<span class="etiqueta-maqueta">{esc(etiqueta)}</span>')
    partes.append(imagen)
    if pie:
        partes.append(f"<figcaption>{esc(pie)}</figcaption>")
    partes.append("</figure>")
    return "\n".join(partes)


def enlace_modulo(repositorio: str, ruta: str) -> str:
    """Devuelve la URL del módulo dentro del repositorio."""
    return f"{repositorio.rstrip('/')}/tree/main/{quote(ruta.strip('/'))}"


def construir_html(contenido: dict, ruta_assets: Path) -> str:
    titulo = contenido["titulo"]
    subtitulo = contenido["subtitulo"]
    repositorio = contenido["repositorio"]
    pdf = contenido["pdf"]
    autoria = contenido["autoria"]
    licencia = contenido["licencia"]
    aviso_datos = contenido["aviso_datos"]

    diagramas = "\n".join(
        imagen_html(
            diagrama["archivo"],
            diagrama["alt"],
            pie=diagrama["titulo"],
            clase_figura="figura figura-destacada",
            ruta_assets=ruta_assets,
        )
        for diagrama in contenido.get("diagramas", [])
    )

    modulos = "\n".join(
        f"""<article class="tarjeta modulo">
  <h3><a href="{esc(enlace_modulo(repositorio, modulo["ruta"]))}">{esc(modulo["nombre"])}</a></h3>
  <p>{esc(modulo["descripcion"])}</p>
  <code class="ruta">{esc(modulo["ruta"])}</code>
</article>"""
        for modulo in contenido.get("modulos", [])
    )

    capturas = "\n".join(
        imagen_html(
            captura["archivo"],
            captura["pie"],
            pie=captura["pie"],
            ruta_assets=ruta_assets,
        )
        for captura in contenido.get("capturas", [])
    )

    futuro = contenido.get("futuro", {})
    ideas = "\n".join(f"<li>{esc(idea)}</li>" for idea in futuro.get("ideas", []))
    maqueta = ""
    if futuro.get("imagen"):
        maqueta = imagen_html(
            futuro["imagen"],
            futuro["alt"],
            clase_figura="figura maqueta",
            etiqueta="Maqueta",
            ruta_assets=ruta_assets,
        )

    limites = "\n".join(f"<li>{esc(limite)}</li>" for limite in contenido.get("limites", []))
    instalacion = "\n".join(f"<li>{esc(paso)}</li>" for paso in contenido.get("instalacion", []))

    return f"""<!DOCTYPE html>
<html lang="es">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(titulo)}</title>
<meta name="description" content="{esc(contenido["resumen"])}">
<meta name="author" content="{esc(autoria)}">
<meta name="robots" content="index, follow">
<meta name="theme-color" content="#0b7285">
<link rel="icon" href="favicon.svg" type="image/svg+xml">
<link rel="icon" href="favicon.png" type="image/png" sizes="64x64">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="stylesheet" href="estilos.css">
</head>
<body>
<a class="saltar" href="#contenido">Saltar al contenido</a>

<header class="cabecera" id="inicio">
  <div class="contenedor">
    <p class="eyebrow">Historia Clínica · GNU Health</p>
    <h1>{esc(titulo)}</h1>
    <p class="subtitulo">{esc(subtitulo)}</p>
    <p class="autoria">Autoría: {esc(autoria)}</p>
    <div class="acciones">
      <a class="boton boton-primario" href="{esc(pdf)}">Leer el informe completo (PDF)</a>
      <a class="boton boton-secundario" href="{esc(repositorio)}">Ver el repositorio</a>
    </div>
    <p class="aviso-cabecera">{esc(aviso_datos)}</p>
  </div>
</header>

<nav class="indice" aria-label="Secciones del proyecto">
  <div class="contenedor">
    <a href="#resumen">Resumen</a>
    <a href="#problema">Problema y mejora</a>
    <a href="#diagramas">Diagramas</a>
    <a href="#modulos">Módulos</a>
    <a href="#capturas">Capturas</a>
    <a href="#futuro">Trabajo futuro</a>
    <a href="#instalacion">Instalación</a>
    <a href="#limites">Límites</a>
    <a href="{esc(pdf)}">Informe PDF</a>
  </div>
</nav>

<main id="contenido">
  <section class="seccion" id="resumen">
    <div class="contenedor">
      <h2>Resumen</h2>
      <p class="entradilla">{esc(contenido["resumen"])}</p>
      <p class="nota-datos">{esc(aviso_datos)}</p>
    </div>
  </section>

  <section class="seccion seccion-alt" id="problema">
    <div class="contenedor">
      <h2>Problema y mejora</h2>
      <div class="rejilla rejilla-3">
        <article class="tarjeta tarjeta-problema">
          <h3>Problema</h3>
          <p>{esc(contenido["problema"])}</p>
        </article>
        <article class="tarjeta">
          <h3>Mejora</h3>
          <p>{esc(contenido["mejora"])}</p>
        </article>
        <article class="tarjeta tarjeta-beneficio">
          <h3>Beneficio</h3>
          <p>{esc(contenido["beneficio"])}</p>
        </article>
      </div>
    </div>
  </section>

  <section class="seccion" id="diagramas">
    <div class="contenedor">
      <h2>Diagramas</h2>
      <div class="rejilla rejilla-2">
        {diagramas}
      </div>
    </div>
  </section>

  <section class="seccion seccion-alt" id="modulos">
    <div class="contenedor">
      <h2>Módulos</h2>
      <div class="rejilla rejilla-3">
        {modulos}
      </div>
    </div>
  </section>

  <section class="seccion" id="capturas">
    <div class="contenedor">
      <h2>Capturas</h2>
      <div class="galeria">
        {capturas}
      </div>
    </div>
  </section>

  <section class="seccion seccion-alt" id="futuro">
    <div class="contenedor">
      <h2>Trabajo futuro</h2>
      <div class="futuro">
        {maqueta}
        <div>
          <p class="aviso-maqueta">{esc(futuro.get("aviso", ""))}</p>
          <ul class="lista-ideas">
            {ideas}
          </ul>
        </div>
      </div>
    </div>
  </section>

  <section class="seccion" id="instalacion">
    <div class="contenedor">
      <div class="instalacion">
        <div>
          <h2>Instalación</h2>
          <ol class="pasos">
            {instalacion}
          </ol>
        </div>
        <aside class="panel-limites" id="limites">
          <h2>Límites</h2>
          <ul class="lista-limites">
            {limites}
          </ul>
        </aside>
      </div>
    </div>
  </section>
</main>

<footer class="pie">
  <div class="contenedor">
    <p><strong>{esc(titulo)}</strong> — {esc(subtitulo)}</p>
    <p>Autoría: {esc(autoria)}</p>
    <p>{esc(licencia)}</p>
    <p>{esc(aviso_datos)}</p>
    <p><a href="{esc(repositorio)}">Repositorio</a> · <a href="{esc(pdf)}">Informe PDF</a></p>
    <p class="meta">Sitio estático generado con Python a partir de <code>herramientas/contenido.json</code>. Sin JavaScript, sin CDN y sin fuentes externas.</p>
  </div>
</footer>
</body>
</html>
"""


def rutas_de_imagen(contenido: dict) -> list[str]:
    """Devuelve todas las rutas de imagen declaradas en el contenido."""
    rutas: list[str] = []
    for diagrama in contenido.get("diagramas", []):
        rutas.append(diagrama["archivo"])
    for captura in contenido.get("capturas", []):
        rutas.append(captura["archivo"])
    imagen_futuro = contenido.get("futuro", {}).get("imagen")
    if imagen_futuro:
        rutas.append(imagen_futuro)

    vistas: set[str] = set()
    unicas: list[str] = []
    for ruta in rutas:
        if ruta not in vistas:
            vistas.add(ruta)
            unicas.append(ruta)
    return unicas


def copiar_recurso(origen: Path, destino: Path) -> None:
    destino.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(origen, destino)


def generar(
    *,
    contenido_path: Path,
    assets_dir: Path,
    pdf_origen: Path,
    salida: Path,
) -> None:
    contenido = json.loads(contenido_path.read_text(encoding="utf-8"))

    faltantes: list[Path] = []
    for ruta in rutas_de_imagen(contenido):
        origen = assets_dir / ruta
        if not origen.is_file():
            faltantes.append(origen)
    if not pdf_origen.is_file():
        faltantes.append(pdf_origen)
    if faltantes:
        listado = "\n".join(f"  - {ruta}" for ruta in faltantes)
        raise FileNotFoundError(f"Faltan recursos necesarios:\n{listado}")

    salida.mkdir(parents=True, exist_ok=True)

    for ruta in rutas_de_imagen(contenido):
        copiar_recurso(assets_dir / ruta, salida / ruta)

    copiar_recurso(pdf_origen, salida / contenido["pdf"])

    (salida / "estilos.css").write_text(CSS, encoding="utf-8")
    (salida / "favicon.svg").write_text(FAVICON_SVG, encoding="utf-8")
    (salida / "favicon.png").write_bytes(crear_favicon_png(64))
    (salida / "apple-touch-icon.png").write_bytes(crear_favicon_png(180))
    (salida / "index.html").write_text(
        construir_html(contenido, assets_dir), encoding="utf-8"
    )

    print(f"Sitio generado en: {salida}")
    print(f"  - index.html")
    print(f"  - estilos.css")
    print(f"  - favicon.svg, favicon.png, apple-touch-icon.png")
    print(f"  - {contenido['pdf']}")
    print(f"  - {len(rutas_de_imagen(contenido))} imágenes")


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Genera el sitio estático de la Historia Clínica de GNU Health."
    )
    parser.add_argument(
        "--contenido",
        type=Path,
        default=AQUI / "contenido.json",
        help="Archivo JSON con los textos y rutas (por defecto: herramientas/contenido.json).",
    )
    parser.add_argument(
        "--assets",
        type=Path,
        default=AQUI / "assets",
        help="Carpeta con las imágenes de origen (por defecto: herramientas/assets).",
    )
    parser.add_argument(
        "--pdf-origen",
        type=Path,
        default=RAIZ
        / "gnu-health"
        / "historia-clinica"
        / "docs"
        / "historia-clinica-gnu-health.pdf.pdf",
        help="PDF que se copia al sitio.",
    )
    parser.add_argument(
        "--salida",
        type=Path,
        default=RAIZ / "sitio",
        help="Carpeta de salida del sitio (por defecto: sitio/).",
    )
    args = parser.parse_args(argv)

    try:
        generar(
            contenido_path=args.contenido,
            assets_dir=args.assets,
            pdf_origen=args.pdf_origen,
            salida=args.salida,
        )
    except (FileNotFoundError, KeyError, json.JSONDecodeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
