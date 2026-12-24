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
  ventana y siete secciones: Partida, Aventura, Pantalla, Imagen, Sonido,
  Trucos y Editor.
- Interruptores, barras con valor y una línea de ayuda por opción. Mantener
  pulsada una dirección acelera los valores grandes. Funciona igual con mando,
  teclado y ratón.
- **En español si juegas con la traducción**, y en inglés con las ROM USA.
- Las opciones que cambian la partida al guardar lo avisan. Salir del juego
  pide confirmarlo.

**Comodidad (nuevo)**
- **Trajes**: Goku, Goten, Trunks y Vegeta en seis colores; Gohan con ropa de
  instituto, túnica de Kaio, traje naranja o Gran Saiyaman, con y sin casco. El
  cambio se ve en cuanto el personaje se mueve y no toca la partida (Aventura →
  Trajes).
- **Vida de los enemigos** sobre su cabeza: siempre o solo al herirlos.
- **Correr siempre** sin mantener L, y **escenas rápidas** al mantener Select.
- **Progreso**: nivel y experiencia que falta para los cinco personajes, y qué
  piezas de la sala de exposiciones no llevas.
- **Volver a la entrada de la zona** y **deshacer la última carga**.
- **Guardado rápido**: el juego se acelera mientras escribe la partida.
- Teclas nuevas: **F11** guarda estado, **F12** lo carga y **F10** hace una foto.
  Se cambian en el lanzador.
- Avisos en pantalla al guardar, cargar, rebobinar o cambiar el volumen. Cada
  ranura dice cuándo se guardó.
- **Modo de vista** (original, 16:9 o adaptable) desde el menú, **relleno nítido**
  sin bordes negros y **rejilla de píxeles**.
- El avance rápido puede activarse con una sola pulsación.
- Lo que eliges en el menú **se recuerda** al volver a abrir. Los trucos no.
- **Preparar un aviso de fallo**: crea una carpeta con foto, estado y versión.
  No envía nada.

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
- Cargar una partida con un truco de «experiencia» encendido ya no multiplica la
  experiencia que ya tenías.
- Una escena muy larga en el modo de emergencia ya no cierra el juego.
- Elegir una opción del menú con Enter ya no pulsa Start en el juego.
- El avance con Select ya no se atasca en la escena de la colina ni en los
  primeros diálogos a 240x160.
- `GBARECOMP_BF_SHORTCUTS=0` apaga los atajos añadidos (texto con Select, turbo
  con L y música con L+R) para jugar como en el cartucho.

Los cambios de la v0.1.0 están en el [repositorio](https://github.com/novapowers0/DragonBallZBuusFuryRecomp#novedades).

## What's new (English)

**Rebuilt in-game menu (Start + Select)**
- Its own look in the game's colours, crisp text at any window size, and seven
  sections: Game, Adventure, Display, Graphics, Audio, Cheats and Editor.
- Switches, value bars and one line of help per option. Holding a direction
  speeds up large values. It works the same with a pad, keyboard or mouse.
- **In Spanish when you play the Spanish translation**, in English with the USA
  ROMs.
- Options that stay in your save say so. Quitting the game asks you to confirm.

**Comfort (new)**
- **Outfits**: Goku, Goten, Trunks and Vegeta in six colours; Gohan in school
  clothes, Kai robe, orange gi or as the Great Saiyaman, with or without helmet.
  The change shows as soon as the character moves and never touches the save
  (Adventure → Outfits).
- **Enemy health** over their heads: always, or only once hurt.
- **Always run** without holding L, and **fast scenes** while holding Select.
- **Progress**: level and experience to go for the five characters, and which
  Exhibit Hall pieces you do not carry.
- **Back to the area entrance** and **undo last load**.
- **Fast saving**: the game speeds up while it writes your save.
- New keys: **F11** saves a state, **F12** loads it and **F10** takes a picture.
  Change them in the launcher.
- On-screen notices when you save, load, rewind or change the volume. Each slot
  says when it was saved.
- **View mode** (native, 16:9 or adaptive) from the menu, **sharp fill** without
  black borders, and a **pixel grid**.
- Fast-forward can be a single press instead of a hold.
- Your menu choices **are remembered** next time. Cheats are not.
- **Prepare a problem report**: makes a folder with a picture, a state and the
  version. Nothing is sent.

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
- Loading a save with an "EXP" multiplier on no longer multiplies the experience
  you already had.
- A very long scene in the emergency mode no longer closes the game.
- Choosing a menu row with Enter no longer presses Start in the game.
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
(chapter 4), saving and reloading along the way. From there to the credits the
game runs on the same engine, but nobody has certified a complete playthrough
yet. **Save often and keep a copy of your `.sav`.** If something breaks, open an
issue with the newest file in `diagnostics/replays/`.

## Legal

Proyecto no oficial, sin ánimo de lucro, de investigación y preservación. No
afiliado ni avalado por Nintendo, Atari, Webfoot Technologies, Shueisha, Toei
Animation ni ningún titular de los derechos de Dragon Ball. No se distribuye
ninguna ROM, BIOS, partida ni dato extraído del juego. Los archivos del juego
son de tu copia legal.

Repositorio: https://github.com/novapowers0/DragonBallZBuusFuryRecomp
