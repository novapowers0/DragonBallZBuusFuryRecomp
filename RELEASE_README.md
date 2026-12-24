# Dragon Ball Z: Buu's Fury Recomp — v1.0.0 (Release ejecutable · edición NovaPowers)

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

## Novedades de este release (v1.0.0)

**Menú del juego rehecho (Start + Select)**
- Diseño propio con los colores del juego, letra nítida a cualquier tamaño de
  ventana y siete secciones: Partida, Pantalla, Imagen, Sonido, Dificultad,
  Trucos y Editor.
- Interruptores, barras con valor y una línea de ayuda por opción. Mantener
  pulsada una dirección acelera los valores grandes. Funciona igual con mando,
  teclado y ratón.
- **En español si juegas con la traducción**, y en inglés con las ROM USA.
- Las opciones que cambian la partida al guardar lo avisan. Salir del juego
  pide confirmarlo.

**Lanzador y ventana**
- Lanzador en español al elegir **ES**, ahora también en los mods y los
  controles.
- **Arranque rápido** en los equipos donde Windows tardaba 40 segundos o más en
  buscar mandos. Si tu mando genérico deja de aparecer, define la variable
  `SDL_DIRECTINPUT_ENABLED=1`.
- Imagen y letra nítidas con Windows al 125 %, 150 % o más. Antes se veían
  borrosas.
- El botón **ES** del idioma ya no queda cortado en el borde.
- Si la ROM y `gba_bios.bin` están junto al juego, el lanzador las usa desde el
  primer arranque.
- El juego arranca desde carpetas con acentos, eñes u otros alfabetos, como
  `C:\Users\José`. Antes se cerraba al abrirlo.

**Imagen**
- **Dos modos de color**, en el lanzador y en el menú del juego (Imagen →
  Colores): **Emulador**, vivo, es el de serie; **GBA original** es más gris,
  como la pantalla de la consola. El cambio es inmediato y se recuerda.

**Pantalla ancha**
- El paisaje continúa en los márgenes donde antes había negro: Camino de la
  Serpiente, palacio de Enma, Ciudad del Oeste, instituto, Distrito Este 439,
  campos de entrenamiento e Isla Papaya, entre otros. Se usan solo piezas del
  propio mapa y la imagen 240x160 no cambia. `GBARECOMP_BF_SCENERY=0` lo apaga.
- Al mover la vista ya no quedan casillas de un mapa anterior en los bordes.

**Partida**
- Más código del juego compilado de antemano, con lo encontrado al recorrer la
  historia hasta la nave de Babidi.
- El avance con Select ya no se atasca en la escena de la colina ni en los
  primeros diálogos a 240x160.
- `GBARECOMP_BF_SHORTCUTS=0` apaga los atajos añadidos (texto con Select, turbo
  con L y música con L+R) para jugar como en el cartucho.

Los cambios de la v0.1.0 están en el [repositorio](https://github.com/novapowers0/DragonBallZBuusFuryRecomp#novedades).

## What's new (English)

**Rebuilt in-game menu (Start + Select)**
- Its own look in the game's colours, crisp text at any window size, and seven
  sections: Game, Display, Graphics, Audio, Difficulty, Cheats and Editor.
- Switches, value bars and one line of help per option. Holding a direction
  speeds up large values. It works the same with a pad, keyboard or mouse.
- **In Spanish when you play the Spanish translation**, in English with the USA
  ROMs.
- Options that stay in your save say so. Quitting the game asks you to confirm.

**Launcher and window**
- The launcher is in Spanish when you pick **ES**, now including mods and
  controls.
- **Fast start** on PCs where Windows took 40 seconds or more to look for
  controllers. If a generic pad stops showing up, set the variable
  `SDL_DIRECTINPUT_ENABLED=1`.
- Sharp picture and text with Windows scaling at 125 %, 150 % or more. They used
  to look blurry.
- The **ES** language button is no longer cut off at the edge.
- If the ROM and `gba_bios.bin` are beside the game, the launcher uses them from
  the first start.
- The game starts from folders with accents or other alphabets, such as
  `C:\Users\José`. It used to close at once.

**Picture**
- **Two colour modes**, in the launcher and in the in-game menu (Graphics →
  Colors): **Emulator**, vivid, is the default; **Original GBA** is greyer, like
  the console's own screen. The change is instant and remembered.

**Widescreen**
- Scenery now continues into margins that used to be black: Snake Way, King
  Yemma's palace, West City, the high school, East District 439, the training
  fields and Papaya Island, among others. It only borrows pieces of the same
  map, and the 240x160 image does not change. `GBARECOMP_BF_SCENERY=0` turns it
  off.
- Tiles from a previous map no longer linger at the edges while the view moves.

**Playing**
- More of the game's code is compiled ahead of time, from walking the story up
  to Babidi's ship.
- Select auto-advance no longer gets stuck on the hillside scene or in the
  first dialogues at 240x160.
- `GBARECOMP_BF_SHORTCUTS=0` turns off the added shortcuts (Select text, L
  turbo, L+R music) to play as on the cartridge.

## Alcance y fallos conocidos

**Hasta dónde está comprobado.** La historia se ha recorrido de forma
automática, por tramos y en versiones de prueba, desde el principio hasta el
interior de la nave de Babidi (capítulo 4), con guardados y recargas por el
camino. De ahí a los créditos el juego usa
el mismo motor, pero nadie ha certificado todavía una partida completa.
**Guarda a menudo y conserva copia de tu `.sav`.** Si algo falla, abre una
incidencia con el archivo más reciente de `diagnostics/replays/`.

- Las cajas de texto de algunas cutscenes pueden presentar artefactos al
  ensanchar la vista (investigación en curso).
- Los personajes compuestos (Goku montado, vehículos, etc.) pueden verse
  ligeramente desplazados; también ocurre a 240 px.

**How far it has been checked.** The story has been played automatically, in
stretches and on test builds, from the start to the inside of Babidi's ship
(chapter 4), saving and reloading along the way. From there to the credits the game runs on the same engine, but nobody
has certified a complete playthrough yet. **Save often and keep a copy of your
`.sav`.** If something breaks, open an issue with the newest file in
`diagnostics/replays/`.

## Legal

Proyecto no oficial, sin ánimo de lucro, de investigación y preservación. No
afiliado ni avalado por Nintendo, Atari, Webfoot Technologies, Shueisha, Toei
Animation ni ningún titular de los derechos de Dragon Ball. No se distribuye
ninguna ROM, BIOS, partida ni dato extraído del juego. Los archivos del juego
son de tu copia legal.

Repositorio: https://github.com/novapowers0/DragonBallZBuusFuryRecomp
