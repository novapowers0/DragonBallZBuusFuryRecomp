[![Dragon Ball Z: Buu's Fury Recomp](docs/logo.png)](docs/logo.png)

[![Apoya el proyecto en Ko-fi](https://img.shields.io/badge/Ko--fi-Apoya%20el%20proyecto-FF5E5B?logo=ko-fi&logoColor=white)](https://ko-fi.com/novapowers)

# Dragon Ball Z: Buu's Fury Recomp

[English](README.md) · **Español**

Recompilación nativa para Windows de *Dragon Ball Z: Buu's Fury* (Game Boy
Advance) sobre el motor [gbarecomp](https://github.com/mstan/gbarecomp). El
código ARM original del juego se recompila estáticamente y se enlaza en un
ejecutable autónomo con su propio launcher y sistema de mods. Es un port real,
no un emulador.

[![Versión](https://img.shields.io/badge/version-v1.0.0-blue?style=flat-square)](../../releases)
[![Plataforma](https://img.shields.io/badge/Plataforma-Windows%20x64-0078D6?style=flat-square)](../../releases)
[![Licencia](https://img.shields.io/badge/licencia-PolyForm%20Noncommercial%201.0.0-lightgrey?style=flat-square)](LICENSE)
[![Estrellas](https://img.shields.io/github/stars/novapowers0/DragonBallZBuusFuryRecomp?style=flat-square&color=yellow)](https://github.com/novapowers0/DragonBallZBuusFuryRecomp)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-Ap%C3%B3yame-FF5E5B?style=flat-square&logo=ko-fi&logoColor=white)](https://ko-fi.com/novapowers)
[![Hecho con](https://img.shields.io/badge/hecho%20con-gbarecomp-8A2BE2?style=flat-square)](https://github.com/mstan/gbarecomp)

| | |
|---|---|
| **Jugadores** | 1 (un jugador) |
| **Plataforma** | Windows x64 |
| **Motor** | Game Boy Advance (gbarecomp) |
| **Género** | Action RPG |
| **Versión** | v1.0.0 |

Copyright (c) 2026 **NovaPowers**. Publicado bajo la PolyForm Noncommercial
License 1.0.0 (ver [`LICENSE`](LICENSE)).

**[⬇ Última compilación](../../releases)** · [Novedades](#novedades) ·
[Inicio rápido](#inicio-rápido) · [Mod de pantalla ancha](#mod-de-pantalla-ancha) ·
[Compilar desde el código](#compilar-desde-el-código)

---

## Novedades (v1.0.0 · edición NovaPowers)

![Menú del juego](docs/menu-es.png)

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

<details>
<summary>Novedades de la v0.1.0</summary>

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

</details>

## Lo más destacado

- **Pantalla ancha adaptativa** (mod opcional): revela mundo autoría real en los
  márgenes al ensanchar la ventana, sin estirar la imagen ni tocar la cámara.
- **Autosave con recuperación**: guarda una instantánea cada 30 s y reanuda la
  partida tras un cierre inesperado.
- **Herramientas de partida**: estados de guardado, avance rápido y rebobinado.
- **Cheats dentro del juego**: presets de CodeBreaker Advance (dinero, HP/EP,
  EXP, tiempo de fusión, Bolas de Dragón) más multiplicadores de ganancia/pérdida,
  todos apagados por defecto.
- **Editor de partida**: lee y cambia valores en vivo (dinero, HP/EP y sus
  máximos, EXP, Ataque y Bolas de Dragón).
- **Menú in-game con Start + Select**: abre herramientas, cheats y editor sin
  salir del juego.
- **Arranque rápido**: salta la intro del BIOS (reversible).
- **Dos modos de color**: Emulador (vivo) y GBA original (más gris).
- **Launcher EN/ES** con carátula española cuando se detecta la traducción.
- **Audio corregido** (el crujido constante del mezclador original) y audio
  multijugador a la frecuencia real del mezclador.

## Novedades de este fork

| Cambio | Detalle |
|---|---|
| **Arranque rápido** | Salta la intro del BIOS por defecto (presentación; el BIOS real sigue ejecutándose para IRQ/SWI). Reversible con `--no-bios-skip-intro`. |
| **Arranque más rápido** | Los logos iniciales corren bajo el avance rápido de Assist Tools hasta el título, sin tocar la secuencia de fotogramas. `GBARECOMP_TURBO_BOOT` ajusta el número de fotogramas. |
| **Estado de arranque fiel** | El traspaso del BIOS ahora deja `DISPCNT` en *forced blank* (`0x0080`) y `POSTFLG=1`, y el PPU arranca en la fase skipBios de mGBA (`set_scanline_phase`), igual que el BIOS real y el oráculo. |
| **Autosave + recuperación** | Instantánea periódica junto a la ROM; si el proceso muere sin salir limpiamente, el siguiente arranque reanuda. Una salida normal no reanuda. |
| **Herramientas en el menú** | Estados (F1–F9 / Shift+F1–F9), avance rápido y rebobinado de 8 s, conmutables desde el menú del juego. |
| **Audio arreglado** | El motor mezcla a 32.768 Hz pero se reproducía como si fueran 65.536; el búfer quedaba siempre vacío y sonaba "petardeado". Ahora suena limpio. Suavizado opcional de un polo: `GBARECOMP_AUDIO_SMOOTH=1`. |
| **Fix de crash en el overworld** | Un *bridge runaway* en la zona inicial se resolvió ampliando la cobertura estática. |
| **Cobertura estática ampliada** | La zona inicial del overworld valida **FULLY STATIC** (0 misses, 0 interpretadas). |
| **Tres dumps equivalentes** | GoodTools/RA (`f1c4…`), No-Intro (`e657…`) y traducción al español (`ee667…`); un único código generado los sirve. |
| **Launcher EN/ES** | Selector de idioma cuando hay dump español, etiqueta de región "USA + Mod SPA" y carátula española. |
| **Cheats (in-game)** | Motor genérico de códigos **CodeBreaker Advance** con menú propio, presets de este cart y una herramienta de prueba *Walk Anywhere*; agrupados en secciones, todos apagados por defecto. |
| **Multiplicadores de cheats** | Vigilan un valor vivo y escalan cada cambio del juego: EXP ×2/×4, Zenie ×2/×4, daño recibido ×2/×0.5 y una curva de XP lenta. Ganancias, pérdidas y divisores se configuran por separado, y cada preset se auto-inicializa al activarse. |
| **Editor de partida** | Sección **Editor** en el menú del juego: lee y escribe valores vivos de la RAM (dinero, HP/EP, EXP, Ataque, Bolas de Dragón). |
| **Start + Select** | Atajo del anfitrión que abre el menú in-game (herramientas, cheats, editor) sin filtrarse al juego; A + B + Start + Select sigue reiniciando. Se indica en el launcher. |
| **Audio multijugador** | El modo link cable usaba 65.536 Hz fijos; ahora publica la frecuencia real del mezclador, igual que en un jugador. |
| **Fork sincronizado** | Al día con `mstan/DragonBallZBuusFuryRecomp`, incluido su escritor de ZIP portable (nombres con `/` para Linux/Steam Deck). |

## Estado

**Hasta dónde está comprobado.** La historia se ha recorrido de forma
automática, por tramos y en versiones de prueba, desde el principio hasta el
interior de la nave de Babidi (capítulo 4), con guardados y recargas por el
camino. De ahí a los créditos el juego usa
el mismo motor, pero nadie ha certificado todavía una partida completa.
**Guarda a menudo y conserva copia de tu `.sav`.** Si algo falla, abre una
incidencia con el archivo más reciente de `diagnostics/replays/`.

## Inicio rápido

1. Descarga el ZIP de Windows desde la pestaña **Releases** y extráelo.
2. Ejecuta `DragonBallZBuusFuryRecomp.exe`.
3. En el launcher elige tu ROM (USA, No-Intro o la traducción española) y la
   BIOS GBA retail.
4. Ajusta pantalla, audio, controles y mods, y pulsa **Play**.

Si está presente la traducción española, aparece un selector **EN/ES** junto a
*Mods*. El launcher recuerda los archivos válidos; marca **Skip launcher on
boot** para ir directo al juego en los siguientes arranques.

## Mod de pantalla ancha

**Buu's Fury Adaptive Widescreen** es opcional y está **activado por
defecto** en perfiles nuevos. Al ensanchar la ventana, la vista lógica crece de 240×160 hasta
480×160 revelando mundo autoría real en los márgenes (no es un estirado ni un
recorte), con streaming de los chunks de campo y visibilidad de actores
ampliada. La imagen fiel **240×160 permanece idéntica** con el mod apagado.
Se activa o desactiva en la página **Mods** del lanzador.

## Controles y atajos

| Control GBA | Teclado |
|---|---|
| D-Pad | Flechas |
| A / B | X / Z |
| Start | Enter |
| Select | Right Shift |
| L / R | C / V |

- **F11**: guardar estado · **F12**: cargar estado · **F10**: hacer una foto.
- **Shift+F1–F9** / **F1–F9**: guardar o cargar una ranura concreta.
- **Avance rápido** y **rebobinado**: desde el menú de herramientas del juego.
- **Start + Select**: abre el menú in-game (herramientas, cheats y editor).
- **Autosave**: automático cada 30 s mientras juegas en ventana.

Los controles se cambian desde el launcher.

## Compilar desde el código

Requisitos en Windows: CMake, Ninja, MSYS2 MinGW64 y SDL2.

```powershell
git clone --recurse-submodules `
  https://github.com/novapowers0/DragonBallZBuusFuryRecomp.git
cd DragonBallZBuusFuryRecomp

python gbarecomp/tools/consumer_build.py --project-root . `
  --rom roms/dragon_ball_z_buus_fury_usa.gba --bios ruta/a/gba_bios.bin `
  --build-dir build --profile quick
```

La generación requiere la revisión de ROM soportada y una BIOS GBA retail; sus
identidades y rutas locales están en [`baserom.md`](baserom.md) y
[`game.toml`](game.toml). El código derivado de la ROM, los inputs con
copyright, las partidas y el output de build quedan **locales y nunca se suben**.

> **Carátula española**: el exe de release la lleva embebida. En un checkout de
> fuente, `gbarecomp/src/runtime/cover_embedded.h` no se distribuye (arte con
> copyright); el launcher compila igual sin ella.

## Verificación

La [guía de pruebas](tools/PRUEBAS.md) explica cómo validar los márgenes, el HUD y el guardado. Las cifras siguientes son históricas y describen solo los recorridos ensayados.

`tools/regression_check.ps1` activa el mod de pantalla ancha, ejecuta el juego
sin ventana a 480 px y a 240 px desde los mismos estados, y comprueba que la
franja central de la imagen ancha coincide con la nativa (la mejora debe ser un
superconjunto exacto). Exige además que el fotograma realmente se ensanche. La
v0.1.0 se comprobó igual con la captura desatendida del motor: **88 fotogramas
de 5 escenarios** (los estados del jugador y dos partidas avanzadas en West
City, recorridas con entradas grabadas) al **0,0000 %**, todo compilado, en los
dos anchos.

## Legal

Proyecto no oficial, sin ánimo de lucro, de investigación y preservación. No
está afiliado ni avalado por Nintendo, Atari, Webfoot Technologies, Shueisha,
Toei Animation ni ningún titular de los derechos de Dragon Ball. Dragon Ball y
los nombres, personajes, arte y datos del juego relacionados son marcas o
copyright de sus respectivos dueños.

**No se distribuye** ninguna ROM, BIOS GBA de Nintendo, partida ni dato extraído
del juego. La carátula del launcher se incluye con fines de identificación.
Consulta [`baserom.md`](baserom.md) para los checksums y cómo aportar tus
propios archivos legales.

## Apoya el proyecto

[![Apóyame en Ko-fi](https://ko-fi.com/img/githubbutton_sm.svg)](https://ko-fi.com/novapowers)

Si te gusta mi trabajo de código abierto en recompilación estática y
preservación de software, considera apoyarlo. El juego y todo su contenido
siguen siendo gratis; apoyar es totalmente opcional.

## Licencia

El código original de este proyecto se distribuye bajo la
[PolyForm Noncommercial License 1.0.0](LICENSE) (autoría de mstan para el
proyecto original; este fork la conserva). Las aportaciones de NovaPowers se
publican bajo esa misma licencia.

## Créditos

- **Matthew Stanley (mstan)** — recompilador `gbarecomp`, launcher `recomp-ui` y
  estructura del proyecto original.
- **R.A.I.D. — Retro AI Development** — comunidad de recompilación estática.
- **NovaPowers** — este fork: fix de crash, cobertura ampliada, soporte de tres
  dumps, launcher EN/ES, arreglo de audio, arranque fiel, arranque rápido,
  autosave, herramientas de partida, cheats y multiplicadores, editor de partida
  y actualización del mod Adaptive Widescreen.

---

Parte de la comunidad **R.A.I.D. — Retro AI Development**.
