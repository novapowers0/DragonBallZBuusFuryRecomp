# Dragon Ball Z: Buu's Fury Recomp — v0.1.0 (Release ejecutable · edición NovaPowers)

Copyright (c) 2026 **NovaPowers**. Fork de
[`mstan/DragonBallZBuusFuryRecomp`](https://github.com/mstan/DragonBallZBuusFuryRecomp),
bajo la [PolyForm Noncommercial License 1.0.0](LICENSE).

Este paquete contiene el ejecutable recompilado de *Dragon Ball Z: Buu's Fury*
(GBA) con el launcher, el mod Adaptive Widescreen y el fix de crash del
overworld. **NO incluye la ROM ni la BIOS** (copyright): debes aportar los
archivos de tu copia legal.

## Contenido

- `DragonBallZBuusFuryRecomp.exe` — recompilador + launcher + mods
- `SDL2.dll`, `SDL3.dll`, `libgcc_s_seh-1.dll`, `libstdc++-6.dll`, `libwinpthread-1.dll`, `zlib1.dll` — dependencias runtime
- `licenses/` — avisos de licencia de las dependencias
- `overlay_toolchain/` — compilador para self-heal de cobertura en runtime
- `assets/`, `mods/` — recursos y mods del launcher (se generan al primer arranque)
- `README.md` — guía rápida de instalación (en inglés, dentro del ZIP)
- `RELEASE_README.md` — este archivo

## Cómo instalar y jugar

1. **Aporta los archivos del juego** (no se incluyen, son de tu copia legal):
   - Crea junto al exe los dumps que quieras usar. Cualquiera de estos tres es
     válido (mismo cart `BG3E`):
     - **USA** (RA / GoodTools): `Dragon Ball Z - Buu's Fury (U) [!].gba`
     - **USA** (No-Intro): `Dragon Ball Z - Buu's Fury (USA).gba`
     - **Español** (traducción): `Dragon Ball Z - Buu's Fury (Spanish).gba`
   - Aporta también tu **BIOS GBA retail** (`gba_bios.bin`).
   - Verifica los checksums en [`baserom.md`](baserom.md).
2. **Ejecuta** `DragonBallZBuusFuryRecomp.exe`.
3. En el launcher elige la ROM, la BIOS, y (si hay dump español) el idioma
   **EN/ES**; pulsa **Play**.
4. El **Adaptive Widescreen** viene activado en perfiles nuevos; en **Mods**
   puedes apagarlo para la vista fiel 240x160. Hace falta una tarjeta
   gráfica con OpenGL ES 3.
5. Si el lanzador tarda en abrir (en algunos equipos Windows tarda en
   detectar los mandos), espera: no hace falta volver a abrirlo.

## Novedades de este release (v0.1.0)

Esta versión se pone al día con el proyecto original
([mstan/DragonBallZBuusFuryRecomp](https://github.com/mstan/DragonBallZBuusFuryRecomp)
v0.0.12, 5 dic 2026) y con su motor, sin perder nada de lo que añade este
fork. La versión salta a 0.1.0 para no confundirse con los números 0.0.x del
original.

**Del proyecto original**
- **Nuevo renderizado por tarjeta gráfica y motor actualizado** (gbarecomp /
  recomp-ui de diciembre de 2026). Ahora hace falta una tarjeta gráfica con
  OpenGL ES 3.
- **Barra de vida**: ya no se rompe en las zonas donde el juego la mueve a
  otros huecos de sprites (caminos del capítulo 3).
- **Transparencias de sprites** corregidas en los márgenes de pantalla ancha.
- **Calidad de audio**: la frecuencia elegida en el lanzador ya se aplica
  (48 kHz por defecto).
- **Diagnóstico de partida**: un registro corto de controles y estado que se
  puede adjuntar a un informe de fallo. Activado por defecto; se apaga en
  **Mods**.
- **Nuevo mod opcional "Progress Cheats"** (apagado): estadísticas al máximo,
  todos los objetos y todas las exposiciones. Se han quitado su "experiencia
  máxima" y "todos los personajes": el menú de trucos ya tiene EXP máxima y
  una versión más segura con los personajes de la historia, que deja las
  fusiones con su temporizador.
- **Pantalla ancha activada por defecto** en perfiles nuevos (la vista fiel
  240x160 está a un clic en **Mods**).

**Arreglado en este fork durante la actualización**
- La **traducción al español** y el **dump No-Intro** funcionan 100 %
  compilados con el motor nuevo (de serie solo se fiaba de la ROM USA exacta
  para el código que el juego copia a memoria y pasaba a modo lento).
- **Los estados guardados de la v0.0.7 y la v0.0.8 siguen cargando** (F1-F9 y
  autoguardado).

**Se mantiene de este fork**: texto rápido, avance con Select, turbo con L,
reproductor de música L+R, menús y HUD a los bordes, arte de portada
(opcional), menú de trucos con multiplicadores y editor, menú Start+Select,
arreglos de fusión y Semillas, lanzador EN/ES y cobertura estática al 100 %.

## Bugs conocidos

- Preview experimental: no se ha probado de forma exhaustiva todo el juego.
  Haz copia de tus partidas.
- Las cajas de texto de algunas cutscenes pueden presentar artefactos al
  ensanchar la vista (investigación en curso).
- Los personajes compuestos (Goku montado, vehículos, etc.) pueden verse
  ligeramente desplazados; también ocurre a 240 px.

## Legal

Proyecto no oficial, sin ánimo de lucro, de investigación y preservación. No
afiliado ni avalado por Nintendo, Atari, Webfoot Technologies, Shueisha, Toei
Animation ni ningún titular de los derechos de Dragon Ball. No se distribuye
ninguna ROM, BIOS, partida ni dato extraído del juego. Los archivos del juego
son de tu copia legal.

Repositorio: https://github.com/novapowers0/DragonBallZBuusFuryRecomp
