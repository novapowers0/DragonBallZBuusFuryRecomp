# Pruebas de campaña en Windows

Ejecutar desde el repositorio. Reservar una sola instancia del juego. Los datos del jugador quedan fuera de Git.

## Comprobación entre los dos motores

Desde la carpeta compartida, ejecutar `python -B github/tools/check_release.py --peer-config recomp-src/game.toml`. Compara las direcciones y los modos de las funciones adicionales. La BIOS, las notas y el formato de las tablas de salto se revisan aparte porque los motores tienen diferencias. Si se detectan entradas ausentes hay que comprobarlas antes de incorporarlas. La comprobación no modifica archivos.

Tras regenerar el juego, añadir `--dispatch-table` con la ruta al dispatch_table.cpp de ese motor. El control comprueba que cada dirección declarada esté en la tabla con el modo de CPU adecuado. Todavía hace falta la reproducción para descubrir funciones que faltan en ambas configuraciones.

## Guardados consecutivos en castellano

campaign_chain.py acepta los mismos parámetros de entorno que satan_route.py. Indicar --exe, --rom, --bios, --config, --overlay, --save y --output. La entrada puede ser el guardado del primer rescate, del instituto, de la vuelta del circo o del Distrito Este antes o después de empezar el capítulo 3, o de la vuelta del bosque en el nivel 65. El programa reconoce el punto de partida por su huella. No se debe usar una partida personal para esta regresión.

Cada tramo recibe exclusivamente la partida recargada por el anterior. El programa se detiene ante un cambio de imagen, guardado, idioma, duración o cobertura. progress.json solo recoge tramos completos. Puede iniciarse otra ejecución en una carpeta nueva con el último restart/run.sav verificado. Con `--through-prelims` continúa hasta la sala de espera y también permite empezar desde el parque. El último tramo se registra con resultado nulo porque no crea un guardado. La rama corta del alcalde se comprueba por separado porque todavía no incluye la vuelta del circo.

Ejemplo desde la carpeta compartida con copias privadas y una carpeta de salida nueva. El guardado debe tener una de las huellas registradas. El ejecutable de prueba debe ser el de SDL2 con el paquete de castellano.

```powershell
python -B github/tools/campaign_chain.py --exe DragonBallZBuusFuryRecomp-Panorama.exe --config recomp-src/game.toml --rom copia-es.gba --bios gba_bios.bin --overlay QA-100/idiomas/es-ES.v5.bftext --save copia-capitulo3.sav --output ensayo-capitulo3 --through-junior
```

### Subida de nivel en el bosque oriental

Con `satan_route.py --forest`, se parte del guardado de `--tournament`. La secuencia `routes/forest-level65.txt` lleva a Son Gohan del nivel 61 al 65, vuelve al círculo del distrito y guarda. Son 16 434 fotogramas de juego. Se verifican la partida, el reinicio desde el título y el diario. El objetivo sigue siendo entrenar con Goten.

Para explorar desde un estado del puente, `gamebot_training.py` requiere los parámetros de entorno anteriores y sustituye `--save` por `--start` (carpeta de una reproducción verificada) y `--bot` (archivo local buu_167.py). Utilizar `--batch 1` para comprobar cada vuelta, y `--rounds` para limitar los intentos. El bot comprueba posición, vida, enemigos y aviso de nivel entre lotes. Con lotes más largos puede aparecer un aviso en mitad de la secuencia. Revisar la captura y training.json antes de encadenar la ruta con gamebot_trace.py. Los controles se reproducen sin modificar la experiencia ni la memoria de juego.

### Entrenamiento con Goten

Usar `satan_route.py --goten` con la partida recargada de `--forest`. Tras cargar desde el título, la ruta de 10 551 fotogramas cruza la puerta de nivel 65, esquiva las piedras y combate con Goten. El control final muestra a Trunks y Vegeta. Al no pasar por un círculo de guardado, se exige que no se escriba una nueva partida. Para comprobar evidencias existentes, pasar a `--audit` solo las dos carpetas de carga y combate. Los tramos que guardan y reinician siguen necesitando cuatro carpetas.

La variante `--gravity` comienza en el mismo guardado de nivel 65. En una única secuencia de 21 740 fotogramas se completan el combate de Goten y el reto de Vegeta. Se exige el nuevo guardado de Trunks en el parque de Ciudad del Oeste, la recarga desde el título y el diario con la misión de reunirse con Bulma. Esta es la variante que ejecuta `campaign_chain.py`.

Para explorar la sala de gravedad se puede ejecutar `gamebot_gravity.py` con los mismos parámetros que `gamebot_training.py`, sin `--batch` ni `--rounds`. Partir de un estado de Trunks con Vegeta en movimiento. El límite es `--steps` y la salida incluye posiciones y tiempos en pursuit.json. En esa sala no aparece la barra de vida. El bot se detiene si pierde al objetivo, cambia el personaje o dejan de moverse los dos. La parada requiere revisión visual y no demuestra una victoria.

### Vuelo al recinto del Torneo Mundial

Ejecutar `satan_route.py --venue` a partir de la partida recargada de `--gravity`. Desde el parque, Trunks cruza la ciudad, habla con Bulma fuera de la Corporación Cápsula y acepta el viaje. La prueba comprueba la imagen de llegada tras 6104 fotogramas. No se guarda durante el vuelo. Para verificar una ejecución anterior se necesitan las carpetas de carga y llegada.

### Inscripciones y preliminares

Con el mismo guardado del parque se puede usar `--prelims` para reproducir el vuelo, las dos inscripciones y la prueba de fuerza hasta la conversación en la sala de espera. Son 14 304 fotogramas después de la carga. El control de llegada al recinto sigue disponible por separado. Estas dos escenas no escriben una partida nueva.

### División infantil

`satan_route.py --junior` añade a las preliminares 24 232 fotogramas de combate y diálogo hasta que vuelve el control a Son Gohan. A continuación se recorren 789 fotogramas hasta guardar en la sala, se reinicia desde el título y se abre el diario. El modo `--audit` necesita seis carpetas en orden de juego, correspondientes a la carga del parque, las preliminares, la división infantil, el guardado, el reinicio y el diario. Para añadir este tramo al recorrido de varios guardados, usar `campaign_chain.py --through-junior`.

`gamebot_junior.py` acepta los mismos argumentos que el bot de gravedad. Sigue al rival, reconoce el anuncio de combate y las subidas de nivel y espera durante los fundidos. Solo debe arrancarse en el cuadrilátero con Trunks. Los diálogos especiales y las transformaciones pueden requerir una secuencia aparte. Revisar la imagen final y bouts.json. No se identifica una victoria por la mera desaparición de un rival.

### Videl y el Templo de Kamisama

Desde el guardado de Son Gohan en el estadio, `satan_route.py --lookout` comprueba el primer derribo, la segunda fase de Spopovich, el vuelo con Goku y el guardado del templo. Después del reinicio se comprueba la misión de buscar la semilla. Con `--videl-loss` se deja perder a Videl tras el primer derribo y se comprueba que aparece la derrota y se vuelve al título sin escribir una partida. Con `--karin` se viaja a la torre de Karin, se obtiene la semilla y se vuelve a Isla Papaya. Con `--gohan-loss` se comprueba la derrota de Gohan ante los dos rivales y la vuelta a la isla. El tiempo de partida cambia incluso si no avanza la historia. Esta rama no forma parte del recorrido de campaña.

Para enlazar los tramos del torneo usar `campaign_chain.py` con `--through-lookout` o `--through-karin`. Desde la sala de adultos hasta el regreso de Goku a Isla Papaya se comprueban 25 473 fotogramas con v5 y 25 689 con v6. Para v6 partir de la partida verificada de la sala de adultos y usar el recurso es-ES.v6.bftext. La duración del segundo asalto y las huellas de los guardados dependen de la versión del texto.

Con v6, `--through-babidi` continúa tras el regreso de Goku. La ruta `satan_route.py --babidi` comienza en Isla Papaya con la semilla. Hay que derrotar a los dos rivales, comprobar el diálogo sobre Majin Buu, aterrizar, guardar y reiniciar en el Bosque del Suroeste. El diario debe pedir que se localice la nave de Babidi. Son 22 500 fotogramas desde la isla. El recorrido completo desde el estadio suma 48 189. La derrota vuelve al aeropuerto y nunca debe contar como llegada al bosque.

El paquete v7 se genera con el catálogo de v6. Además de los 4200 textos, el compilador localiza 98 usos repetidos de diálogos que deben apuntar a la misma traducción. Para evitar coincidencias accidentales se comprueban las referencias de las dos versiones. Desde el guardado del Bosque del Suroeste, `satan_route.py --gate-gohan` comprueba el rechazo por personaje y `--gate-goku` cambia a Goku antes de probar el requisito de nivel. Ambas rutas usan v7 y no escriben partida.

Con v7, `--goku-east` parte del mismo guardado, cambia a Goku, vuela al Distrito Este 439 y comprueba la llegada al puente tras los primeros combates. En total son 5516 fotogramas. Para entrenar usar `gamebot_bridge.py` con los mismos datos, `--bot` apuntando a buu_167.py, `--start` apuntando a la carpeta bridge, `--output` en una carpeta nueva y `--rounds` entre 1 y 60. El programa prueba intervalos de golpe y tiempos de espera. Conserva los intentos en training.json y se detiene si no logra despejar la zona, hay un aviso de nivel o se termina el presupuesto. Verificar el nivel real en el menú de estado antes de dar por superada la puerta.

Con `campaign_chain.py --through-gate` y v7 se entrena desde la partida del Bosque del Suroeste, se guarda en el Distrito Este 439 y se comprueba el nivel 70 tras reiniciar. Desde esa nueva partida se vuelve al bosque y se cruza la puerta. El último tramo no guarda y se puede repetir por separado con `satan_route.py --open-forest`. El estado al otro lado solo sirve para continuar con los mismos archivos de juego. Para cambiar de compilación utilizar la partida del distrito.

Con el paquete v8, `campaign_chain.py --through-ship` desde el guardado del distrito recorre 29 256 fotogramas. Cambian los tiempos de la conversación sobre la nave. Tras la escena, el bot vuelve al círculo del bosque, guarda con Son Gohan y comprueba la misión de derrotar a Dabura en el diario después de reiniciar. El último guardado queda en `ship/restart/run.sav`. La prueba con `satan_route.py --ship` y v8 parte del círculo de la montaña y comprueba solo esos 12 008 fotogramas finales.

Con `campaign_chain.py --through-ship` y v7 se puede comenzar con la misma partida del bosque o directamente con la del distrito a nivel 70. Desde el distrito son 26 175 fotogramas. El recorrido comprueba el cruce de la puerta, el combate en el bosque, la subida a la montaña y el guardado al este. El bot gasta 27 puntos en Fuerza en su copia. Tras reiniciar y comprobar los atributos de Goku, vuelve a cargar esa misma partida, cambia a Son Gohan y sigue hasta el objetivo de entrar en la nave de Babidi. El último objetivo se comprueba por imagen y no genera otra partida.

Para aislar errores, usar `satan_route.py` con el guardado del distrito y una opción por ejecución. `--forest-map` abre el mapa después del primer grupo, `--north` termina tras el segundo y `--mountain` llega a las escaleras. `--summit` añade el círculo del este y la recarga. Pasar su `restart/run.sav` a `--ship` para repetir solo la escena de la nave. Cada tramo comprueba cuántas veces escribe el juego. Solo se permite una escritura en el paso de guardado y ninguna en los demás.

Desde el guardado de Son Gohan tras descubrir la nave, `satan_route.py --ship-gate` con v8 verifica que el personaje por debajo del nivel 85 no puede entrar. La ruta incluye el salto desde la marca circular que queda al oeste. La comprobación de la puerta no escribe en la partida.

Con el mismo guardado y `--gohan70` el bot sube de 65 a 70 en la montaña, vuelve al círculo y guarda. Después de reiniciar se comprueba la pantalla de Estado. Son 11 873 fotogramas. Se han usado puntos de Fuerza en la partida del bot.

La opción `--gohan77` sube del nivel 70 al 77. La opción `--gohan85` completa el entrenamiento con el gi de algodón, el cinturón verde y la comida recogida durante la campaña. Cada ruta parte del archivo `restart/run.sav` de la anterior. Con el nivel 85, `--inside` comprueba la apertura, el primer círculo interior y la misión del diario tras reiniciar.

Para repetir la secuencia completa con el paquete v8, usar `campaign_chain.py --through-hill`. Desde la partida del distrito de Goku al nivel 70 son 122 093 fotogramas, con seis guardados y otras tantas recargas. Se puede partir de cualquiera de esos guardados intermedios. El juego original y los paquetes privados se proporcionan localmente.

A partir del primer guardado interior, el piloto 36 ofrece tres comprobaciones independientes en `satan_route.py`. La opción `--inventory` cancela la ficha de un objeto y abre otra. Con `--crystal` se comprueba la primera sala y con `--corridor` se recorre el pasillo hasta la siguiente. Ninguna escribe en la partida.

El entrenador `gamebot_hill.py` usa el módulo externo indicado mediante `--bot` para leer la posición de cada intento. Se inicia con `--start` en la salida este de la zona de combate, al pie del camino hacia el círculo. Recibe los mismos archivos de juego que el recorrido y guarda las pruebas fuera del repositorio. Rechaza una retirada con enemigos cerca o con la barra de vida casi vacía. Reutiliza el ritmo del último ataque que consiguió una baja y una retirada segura. Una ventana detectada durante el combate es solo un indicio. Confirmar el nivel en Estado después de guardar y reiniciar.

La prueba de derrota de Videl corresponde a v5. La victoria en el segundo asalto con v6 usa `lookout-v6.txt`. Los controles se han ajustado al tiempo de lectura. Las huellas de las entradas incluyen los saltos de línea, por lo que se debe reproducir el archivo que está en `tools/routes` antes de auditar una grabación externa.


`gamebot_arena.py` explora combates individuales con el marcador de vida del rival en la parte superior derecha. Usa los mismos argumentos que el bot de gravedad, con `--learn` opcional para cargar las puntuaciones de learning.json. Prueba cinco intervalos entre golpes, compara las dos barras y registra la opción elegida. Una barra sin píxeles rojos puede ocultar un último punto de vida. Si desaparece el marco se detiene para revisar la escena. La puntuación no certifica el resultado. Revisar la captura y reproducir los controles seleccionados desde el guardado anterior.

## Español de España y regreso al instituto

El selector privado admite en-US, es-419 y es-ES en el reproductor MinGW. La importación de la base latina se hace una vez. Mantener es-ES.v7.bftext junto a es-419.bflang. Conservar también v5 y v6 para repetir las pruebas previas. Una huella incorrecta detiene la carga. No incluir estos archivos en el repositorio ni en el paquete.

En SDL2, first_save.py con --overlay usa chapter1-spain.txt y comprueba la primera partida y la recarga. satan_route.py recibe --exe, --rom (base española autenticada), --bios, --config, --overlay, --save (guardado de Gran Saiyaman) y --output (directorio nuevo). Comprueba los combates, el cambio de misión y la recarga desde el título. Con --rescue, usar como --save el guardado del instituto. En esa copia el recorrido asigna nueve puntos a fuerza, supera la banda del Tiburón Rojo y guarda en Ciudad Satán. Verifica los 11 106 fotogramas de la ruta, reinicia y compara el objetivo de Chobi. Las rutas requieren la revisión local exacta de los textos.

Con --circus y el guardado del instituto, satan_route.py comprueba el recorrido largo de 26 793 fotogramas, la recarga y el diario tras el circo. Usa puntos de fuerza de la partida de prueba y no requiere ediciones de memoria.

Con --flight, usar la partida de Ciudad Satán obtenida en --circus. Se comprueba el vuelo, el guardado en el Distrito Este 439, la recarga y el título del capítulo 3. La ruta va directamente a casa sin visitar a todos los amigos de Goku.

Con --tournament, usar el guardado del distrito creado por --flight. Se controlan 9650 fotogramas, el guardado con Son Gohan en el tercer capítulo, una nueva carga y el diario. Usar un directorio de salida distinto en cada caso.

La alternativa routes/musaka-tank.txt parte del estado guardado tras 1050 fotogramas de load-slot-one.txt desde el instituto. Reproducir con replay_route.py --resume y --frames 19258. Toma el desvío al circo tras el encuentro con Chobi, sube por la izquierda, abre la jaula y destruye el tanque con ataques de energía. Incluye decisiones de combate del bot y acciones guiadas. Comprobar la cobertura estática en el informe y el objetivo al volver a guardar.

Para explorar desde un estado privado, gamebot_route.py necesita el módulo buu_167.py mediante --bot, el directorio del estado mediante --start y las coordenadas mediante --target X Y. gamebot_fight.py prueba acciones desde el mismo estado, conserva la mejor opción y admite --learn con el informe learning.json de un ensayo anterior. Ambos usan --steps para limitar el recorrido y requieren la misma compilación, configuración, ROM y recurso que el estado. El indicador de vida se mide en la vista 240 × 160. El detector se ha probado en las calles de Ciudad Satán, el encuentro con Videl y el lateral izquierdo del circo. --defend añade bloqueo y golpes sin desplazamiento. Cuando hay un ataque de energía seleccionado, --beam prueba a mantener B sin moverse. Para reutilizar un historial con esas acciones, volver a indicar las opciones correspondientes. gamebot_trace.py permite reunir las entradas elegidas con --start, --end, --folders y --output. Reproducir la secuencia completa antes de aceptar un avance. Confirmar objetivos con el diario y una recarga independiente.


## Control rápido

Con Python 3.11 o posterior, ejecutar `python -B tools/check_release.py`. Comprueba los nombres, versiones y funciones de los paquetes, las identidades de la vista adaptativa, archivos locales en el índice y fallos sintéticos a 320 y 480. La comprobación de archivos por nombre complementa el control de contenido que realiza el empaquetador.

## Capturas reales con el motor de diciembre

Usar una extracción limpia de confianza con SDL3 y sin configuración personal. El ejecutable de noviembre utiliza otro protocolo de captura. Para ese ejecutable usar el script PowerShell de su propio árbol. El lector de imágenes necesita Pillow. Cada ejecución crea una carpeta local nueva con las entradas, registros y capturas. Requiere espacio libre en esa unidad y permisos de escritura. El proceso de prueba desactiva el sonido y la detección de mandos solo en su entorno.

```powershell
python -B tools/capture_checkpoint.py --package D:\pruebas\paquete --rom D:\privado\es.gba --bios D:\privado\gba_bios.bin --output D:\pruebas\ciudad-01 --save D:\privado\ciudad.sav --inputs tools/routes/west-city-save.txt --first 0 --last 1200 --step 30 --moved-hud
```

- Para cargar un estado usar `--state` en lugar de `--save`. Para arrancar desde cero omitir ambos. El script hace copias privadas y el juego se ejecuta en una carpeta temporal. Escoger una ubicación de salida fuera del repositorio. Los registros pueden incluir rutas personales.
- `--inputs` usa líneas con número de fotograma emulado, espacio y botones como `A`, `UP+RIGHT` o `-` para soltar. El motor mantiene el último valor. Las capturas cuentan imágenes presentadas y pueden ir desfasadas respecto al reloj de entradas.
- `west-city-save.txt` usa una partida ES con Ciudad del Oeste en la primera ranura, entra en el menú de guardado y acepta. En el caso de referencia se ve la ciudad en la imagen 630 y la confirmación en la 900. Verificarlo visualmente antes de contar el caso como aprobado.
- `west-city-walk.txt` usa la primera partida avanzada de nivel 200 y sale del círculo. Capturar de 600 a 1000 cada 25 imágenes. Comprobar movimiento, desplazamiento de árboles y personaje en primer plano.
- `new-game-usa.txt` parte de una ROM USA sin partida. En las imágenes 480 y 600 se esperan la selección de ranura y el resumen inicial. El recorrido cubre el inicio, sin completar el capítulo.
- El informe automático exige tres anchuras, el mismo resultado de guardado, cobertura sin compilación al vuelo y coincidencia del centro y de las franjas compartidas con 320. Usar `--moved-hud` solo en escenas con barra desplazada. Para transiciones, repetir la auditoría sin la máscara en los intervalos sin barra.

## Revisión visual

La comparación entre anchuras no cubre los 80 píxeles más externos de cada lado a 480 ni garantiza que el terreno sea correcto cuando falla igual en las dos vistas. Revisar los márgenes con una captura nativa desplazada o con una imagen completa validada. Comparar una regresión posterior con `python -B tools/check_release.py --frames nativa.png ancha.png --width 480 --moved-hud --reference revisada.png`. La referencia completa cubre incluso la zona enmascarada del centro.

Para repetir la auditoría de una ejecución existente, usar `python -B tools/audit_checkpoint.py D:\pruebas\ciudad-01 run --first 0 --last 1200 --step 30 --moved-hud`. El archivo de informe registra huellas de los píxeles y el primer fallo detiene la prueba.

## Lanzador opcional

En una copia de prueba de Windows colocar los dos archivos de `tools/portable` junto al ejecutable y la BIOS con nombre `gba_bios.bin`. Con una ROM admitida al lado se puede ejecutar `.\Jugar.ps1 -SelfTest`. El autotest usa partidas ficticias y configuración temporal. El menú permite seleccionar ROM y perfil, consultar controles, importar partidas de 8192 bytes y decidir sobre una recuperación pendiente. Los respaldos se guardan bajo `_backup_artifacts`. Para cambiar las asignaciones utilizar el lanzador gráfico.

## Cortes de mapa y esquinas

Con el menú, comparar 1 y 8 en la misma zona. En la herramienta de capturas, repetir el mismo caso con otra salida y añadir `--original-edges` para obtener la referencia. La variable equivalente es `GBARECOMP_BF_SCENERY=0`. La vista clásica conserva 240 píxeles. La ampliación solo afecta al dibujo en los márgenes de campo.

```powershell
python -B tools/test_measure_field_edges.py
python -B tools/measure_field_edges.py antes/run-480 despues/run-480 --width 480
python -B tools/measure_field_edges.py despues/run-480 --min-area 64
```

La comparación exige pares de capturas iguales en el centro y rechaza cambios de color en los laterales salvo en el fondo RGB (48, 48, 48). Para una sola carpeta busca el mayor rectángulo de ese gris pegado a cada lado, incluidas las esquinas. El informe de campaña guarda en `edge_review` los casos de al menos 64 píxeles cuadrados. Revisar a mano sombras, menús y fondos de cinemática. El método no identifica otros colores de fondo ni distingue una sombra de un hueco. En movimiento comprobar continuidad, profundidad, siluetas y ausencia de accesos falsos.

## Introducción y recuperación

En el caso USA sin partida, usar `new-game-usa.txt` de 600 a 2100 cada 60, sin máscara de HUD. Mantener Select debe avanzar de igual modo a 240, 320 y 480. Las bandas de las escenas de una sola imagen son intencionadas.

```powershell
python -B tools/test_recovery.py --package paquete --rom copia.gba --bios gba_bios.bin --save partida.sav --output informe-nuevo
```

Esta prueba termina únicamente el proceso que abre desde una copia temporal tras comprobar que apareció el marcador de autoguardado. Traslada esa copia, comprueba la reanudación, una salida limpia y el rechazo de un marcador cuya huella no coincide. Verifica los 8192 bytes y deja únicamente registros e informe. Usar una extracción limpia y una salida nueva fuera del repositorio. La prueba no simula un fallo a mitad de escritura.

## Actualización, diagnóstico y controles

Ejecutar sobre dos ZIP de confianza con su archivo de huella junto a cada uno, por ejemplo `juego.zip.sha256`. Las pruebas crean sus propias carpetas de salida y solo modifican las copias temporales. Guardar los informes fuera de Git. No compartir los segmentos de diagnóstico, que incluyen una partida, estado, configuración y rutas locales.

```powershell
python -B tools/verify_upgrade.py --previous anterior.zip --candidate prueba.zip --rom copia-es.gba --bios gba_bios.bin --save ciudad.sav --output actualizacion
python -B tools/verify_profiles.py --package paquete --rom copia-es.gba --bios gba_bios.bin --state patio.state --output movimiento
python -B tools/verify_inspector.py
```

La primera prueba utiliza la partida de referencia de Ciudad del Oeste con nivel 200 en la primera ranura. Guarda con la versión anterior, copia los datos a una instalación nueva y prueba el recorrido con el diagnóstico apagado y encendido. Compara 13 imágenes y la configuración normalizada por el juego. Reproduce los segmentos a partir del primero y exige coincidencia de las huellas de ejecución. Revisar la confirmación de guardado y la zona de llegada. Esta prueba no cubre sobrescribir archivos en una instalación antigua.

La segunda usa el estado del patio con el coche y compara avanzar a la izquierda durante 48 fotogramas, con y sin L. En Fiel solo se permite la diferencia del icono nativo del objeto. La prueba de Mejorado debe detectar movimiento distinto. El atajo depende de `GBARECOMP_BF_SHORTCUTS`, que el lanzador pone a 0 en Fiel y a 1 en Mejorado. Seleccionar solo una anchura en el ejecutable no cambia los atajos. El menú de ayudas del motor y los trucos existentes mantienen su propia configuración.

La tercera prueba emplea datos sintéticos. Si el árbol local carece del inspector, pasar `--tools ../github/gbarecomp/tools` para usar el del motor de distribución. El control de un paquete real requiere además ejecutar el inspector sobre los binarios.

## Llegada a la cabeza del dragón

`routes/chapter1-snake-way.txt` contiene entradas desde el arranque sin partida. Alterna A y B en la introducción y después gira por el Camino de la Serpiente. Los tiempos se refieren al juego emulado. Confirmar visualmente el diálogo y la cabeza del dragón. Las capturas de la ventana siguen otro reloj. El avance por entradas fijas se registra separado del juego humano y del autónomo.

Para repetir el primer tramo con el ejecutable SDL2 instalado junto a sus bibliotecas y los mods, desde la raíz de trabajo:

```powershell
python -B github/tools/replay_route.py --exe DragonBallZBuusFuryRecomp-Panorama.exe --config recomp-src/game.toml --rom copia.gba --bios gba_bios.bin --output pruebas-ruta --inputs github/tools/routes/chapter1-snake-way.txt --frames 7570
```

Por defecto se desactivan los atajos. Para comprobar el avance con Select usar `--shortcuts` con `chapter1-select.txt` y 5100 fotogramas. La herramienta convierte las entradas a la traza nativa del motor anterior, sin copiar perfiles ni partidas. La imagen final y el estado quedan en la carpeta de salida. Verificar la llegada antes de reutilizar el estado con la herramienta de capturas del motor de distribución.

Para llegar a la oficina usar `chapter1-office.txt` y 8480 fotogramas. Para entrar, hablar con el encargado y el guardia y salir al camino exterior, usar `chapter1-guard.txt` y 12625 fotogramas. Se han probado ES y USA sin atajos.

En el paquete SDL3 se puede cargar el estado final de la ruta de 7570 fotogramas con `capture_checkpoint.py` y añadir `--inputs tools/routes/dragon-to-office.txt --first 0 --last 930 --step 30 --moved-hud --audio`. Este último argumento exige audio estéreo PCM de 16 bits a 48 kHz, señal en ambos canales y muestras idénticas a las tres anchuras. Reservarlo para escenas deterministas con sonido. Revisar la sincronización y la salida física por separado.

## Primer guardado, recarga y combate del capítulo 1

Usar una carpeta de salida nueva por ROM y ejecución. El ejecutable SDL2 necesita sus bibliotecas y el manifiesto panorámico al lado. El paquete SDL3 es opcional. Se trabaja en copias privadas, con atajos de juego desactivados en SDL2.

```powershell
python -B github/tools/first_save.py --exe DragonBallZBuusFuryRecomp-Panorama.exe --config recomp-src/game.toml --rom copia.gba --bios gba_bios.bin --output pruebas-capitulo --training --package github/release-stage/DragonBallZBuusFuryRecomp-usa-windows-x64-v1.0.0
```

La ruta parte sin partida, guarda en la mansión a los 16 649 fotogramas y vuelve a entrar desde el título en 1050. La EEPROM debe medir 8192 bytes y conservarse idéntica al recargar. Se comprueban los píxeles completos del destino, las entradas, la huella del estado y la ejecución sin instrucciones interpretadas. Para revisar una pareja anterior se puede añadir `--audit-pair pruebas-capitulo/save pruebas-capitulo/restart` y cambiar la salida. El ejecutable, la configuración y la ROM tienen que coincidir.

Con `--training` se repite dos veces desde el título con copias del mismo guardado. Son 6255 fotogramas por intento. Las direcciones y los tiempos coinciden. Al quitar los ataques finales, la pantalla de estado debe indicar 2200 EXP y 0 zenis. Con ataques debe indicar 2650 EXP y 25 zenis. Se compara toda la imagen con una referencia revisada en cada idioma. Los valores del informe describen la referencia. Para aislar un fallo, usar `replay_route.py --save pruebas-capitulo/save/run.sav` con las opciones comunes y una ruta de la tabla.

| Ruta en tools/routes | Fotogramas | Punto de control |
|---|---:|---|
| chapter1-journal.txt | 3239 | Diario de entrenamiento |
| chapter1-arena.txt | 5244 | Antes del diálogo de combate |
| chapter1-training.txt | 6255 | Estado después de atacar |
| chapter1-no-finisher.txt | 6255 | Mismo recorrido sin los ataques finales |

Para avanzar desde la salida de Enma, usar `--resume` con el directorio del informe de 12 625 fotogramas, `--inputs github/tools/routes/guard-to-save.txt --frames 4024 --expect-save`. Se verifica la identidad del estado antes de usarlo y se ajustan las entradas al reloj del motor. El parámetro `--reference` compara el PNG final byte por byte.

Con `--package` se comprueba la recarga en 240, 320 y 480, incluido el nombre de la zona en cinco instantes por ancho. Se puede reutilizar esa captura con `--audit-package pruebas-capitulo/package`. El resumen distingue la igualdad del audio PCM del desfase estimado en muestras por canal. Añadir `--strict-audio` para fallar si hay cualquier diferencia. El análisis conserva los WAV originales. Para repetirlo por separado, ejecutar `python -B github/tools/compare_audio.py pruebas-capitulo/package`.

Las secuencias automatizadas se contabilizan aparte de las campañas humanas. Mantener fuera del repositorio los estados, capturas, grabaciones y partidas.

## Bosque de entrenamiento e idiomas

La ruta de la arena se guarda con 5244 fotogramas desde el título y con la EEPROM de la mansión. Para comparar la misma pelea en SDL3 usar el estado de esa ruta. Ejemplo desde la raíz con un paquete verificado y una salida de `first_save.py --training` en pruebas-capitulo.

```powershell
python -B github/tools/replay_route.py --exe DragonBallZBuusFuryRecomp-Panorama.exe --config recomp-src/game.toml --rom copia.gba --bios gba_bios.bin --output arena --save pruebas-capitulo/save/run.sav --inputs github/tools/routes/chapter1-arena.txt --frames 5244
python -B github/tools/capture_checkpoint.py --package paquete --rom copia.gba --bios gba_bios.bin --state arena/last.state --inputs github/tools/routes/arena-to-status.txt --output bosque --first 0 --last 1020 --step 20 --moved-hud --audio
python -B github/tools/audit_training.py --capture bosque --arena arena --rom copia.gba --package paquete --status pruebas-capitulo/training/last.png --output auditoria.json
```

Se comparan 52 instantes por ancho. Se admiten cambios de paleta entre motores en la pantalla final solo si todos los píxeles conservan una correspondencia de colores uno a uno. La detección de huecos durante el juego abarca los fotogramas 20 a 940. Se comparan también las imágenes de entrada y menú. Desde Piloto 4 coinciden los 52 instantes en ES y USA. Repetir el control si se modifica la visibilidad de los personajes.

Para estudiar la traducción, usar archivos propios. El formato experimental admite la imagen USA principal y la traducción latina identificada por el proyecto. El importador genera un paquete privado con las diferencias binarias completas y un catálogo paralelo en UTF-8. Mantener todos los archivos generados fuera de Git y de cualquier distribución.

```powershell
python -B github/tools/language_pack.py --usa usa.gba --spanish traduccion.gba --output idiomas
python -B github/tools/language_pack.py --usa usa.gba --pack idiomas/es-419.bflang --output comprobacion
python -B github/tools/play_language.py --usa usa.gba --pack idiomas/es-419.bflang --data partidas-idiomas --exe DragonBallZBuusFuryRecomp-Panorama.exe --bios gba_bios.bin
```

El selector experimental espera al cierre del juego antes de eliminar su imagen temporal. Cada idioma guarda por separado. Para comprobar una recarga sobre una copia aislada añadir `--locale es-419 --config recomp-src/game.toml --check-save pruebas-capitulo/save/run.sav` y elegir una carpeta de datos nueva. Para inglés usar `en-US` y el guardado correspondiente. La adaptación de España aún está en revisión.

## Recorrido del capítulo 1 hasta el torneo

```powershell
python -B github/tools/cave_route.py --exe DragonBallZBuusFuryRecomp-Panorama.exe --config recomp-src/game.toml --rom copia.gba --bios gba_bios.bin --output pruebas-cueva --package paquete
```

Usar una carpeta nueva por idioma. Sin partida se reproduce la introducción, se guarda en la mansión y se reinicia desde el título. Con `--package` se exige además la recarga SDL3 a tres anchos y audio exacto. Para reanudar desde el primer guardado se puede sustituir el argumento del paquete por `--save pruebas-capitulo/save/run.sav`. Las pruebas de combates y progresión se ejecutan en SDL2 a 240. Cada tramo verifica los píxeles de destino y reutiliza únicamente estados generados con el mismo ejecutable, configuración y ROM. Se mantiene una copia privada de la partida. Los datos no deben entrar en Git.

El recorrido acepta el reparto de tres puntos del nivel 61 y comprueba el 62 tras el siguiente grupo. La ruta inglesa se separa después por diferencias de posición. Las dos ramas de la puerta salen del mismo estado al terminar el combate con Olibu. Primero se comprueba que la entrada siga cerrada con el nivel 62. Después se entrena hasta abrirla. Se usa el Kamehameha y la teletransportación para alcanzar el cofre. El control final vuelve a guardar, reinicia, equipa el objeto del cofre y abre el diario. La pantalla del diario debe pedir ir al torneo. La opción `--stats` de `first_save.py` también verifica que cancelar el reparto devuelve los puntos.

Para comprobar cambios en el catálogo, usar la ROM USA principal y el paquete privado importado. El archivo de revisión es una copia JSONL del catálogo con un campo es_ES por fila, que puede quedar a null mientras esté pendiente.

```powershell
python -B tools/audit_spanish.py --usa usa.gba --pack idiomas/es-419.bflang --review idiomas/revision.jsonl --output ../medidas.json
```

Desde la raíz del repositorio, pasar rutas externas para todos los archivos privados. Para contrastar la fuente con el juego añadir `--restart` con el PNG de recarga español de la primera mansión y `--battle` con el PNG de 240 del fotograma 140 de arena-to-status. La auditoría comprueba los textos originales, marcadores, nombres, caracteres y anchuras. Los resultados son medidas del avance de glifos, sin ajuste de línea ni sustitución de variables.


Para comparar la extensión con los mismos datos, ejecutar dos veces `capture_checkpoint.py` con salidas distintas, la primera con `--original-edges` y la segunda sin esa opción. Ejecutar `python tools/measure_field_edges.py --pair ORIGINAL AMPLIADO`. Comprueba los datos de entrada, las huellas RGB, los tres anchos, el centro y cada píxel previo distinto del fondo gris. Los recuentos suman píxeles de todos los fotogramas. Un contorno de cueva puede conservar fondo gris de forma intencional.

Para cargar el segundo guardado de `cave_route.py` desde el título del ZIP limpio, usar `python tools/verify_cave_save.py --package CARPETA --rom ROM --bios BIOS --campaign RUTA_CUEVA --output SALIDA_NUEVA`. La secuencia de 1620 fotogramas carga la ranura, equipa la prenda y abre el diario sin restaurar estados. Se compara el nombre de la zona al cargar y la imagen central completa de los dos menús, admitiendo únicamente una correspondencia de colores uno a uno. Se comprueba el sonido interno y se conserva la partida inicial.

Antes de comprobar el ZIP se vuelven a verificar los once tramos de la ruta, sus entradas, estados, fotogramas, imágenes de destino, registros de ejecución y las dos partidas. Se puede volver a validar una captura compatible añadiendo `--reuse SALIDA_ANTERIOR/package` y usando una nueva salida. El contador de entrada es el de la consola emulada. El de presentación del paquete omite el arranque. El equipo se coteja en la fase de la flecha del fotograma presentado 1020 en ES y 1005 en USA. El título se comprueba en el 660 y el diario en el 1245.

En `audit_spanish.py`, añadir `--equipment RUTA_CUEVA/equipment/last.png --journal RUTA_CUEVA/journal/last.png` de la campaña española para comprobar la tercera fuente con las letras visibles de la prenda y la misión.

### Torneo del Otro Mundo

```powershell
python -B github/tools/tournament_route.py --exe DragonBallZBuusFuryRecomp-Panorama.exe --config recomp-src/game.toml --rom copia.gba --bios gba_bios.bin --campaign pruebas-cueva --output pruebas-torneo
```

La ruta parte del segundo guardado de `cave_route.py`. Se puede comprobar una compilación nueva con una partida anterior porque empieza en el título. Los estados de memoria posteriores se generan con el mismo ejecutable. Se comprueban el estadio, el anuncio, la entrada en la final y el primer intercambio con Paikuhan. La rama de derrota comprueba la caída, el aviso, el regreso al título, la misión tras recargar y el reintento en el estadio. La rama de derrota rechaza cualquier escritura en la EEPROM. Hasta el reintento se ejecutan 13 025 fotogramas por ROM. Después se recupera el estado al inicio de la final para probar la victoria con otra secuencia. Se comprueba la llegada a casa con Gohan, el diario sin misiones activas, la misión del torneo completada y el diálogo sobre la escuela. Después se sale al Distrito Este 439, se crea una tercera partida en una copia privada y se carga desde el título, sin estados. Se exigen 8192 bytes y una huella diferente de la segunda partida. Son 24 880 fotogramas por ROM contando las dos ramas.

Añadir `--package CARPETA_LIMPIA` al comando del torneo para comprobar el tercer guardado en el ZIP. Se exige el rótulo del Distrito Este 439 en cinco instantes a cada ancho, la misma partida después de cargar y audio interno idéntico entre anchos.

### Del puente al bosque y al instituto

Desde la carpeta que contiene ambos repositorios, usar la misma ROM que en el torneo y una carpeta de salida nueva para cada idioma. En estos ejemplos `paquete` es el ZIP de Windows ya descomprimido y limpio.

```powershell
python -B github/tools/forest_route.py --exe DragonBallZBuusFuryRecomp-Panorama.exe --config recomp-src/game.toml --rom copia.gba --bios gba_bios.bin --campaign pruebas-torneo --output pruebas-distrito --package paquete
python -B github/tools/forest_edges.py --package paquete --rom copia.gba --bios gba_bios.bin --campaign pruebas-distrito --output pruebas-bordes
```

La ruta carga el tercer guardado desde el título. En el puente se bifurca. Una rama atraviesa el bosque hasta la plataforma del norte. La otra toma la nube, pasa por el combate del banco y la escena de Videl y llega al Instituto Estrella Naranja. En USA se esperan 180 fotogramas adicionales al terminar la escena. Hasta la recarga del instituto, el total de ambas ramas, contando el tramo común una vez, es de 16 516 fotogramas en español y 16 696 en inglés.

Con el Piloto 12 se reproducen otros 8998 fotogramas. Se comprueban el saludo del profesor, el final de la conversación, la salida a la ciudad y la nueva misión del diario para visitar a Bulma. Se comprueba cada imagen por idioma, incluido el nivel de vida. Para revisar las secuencias anteriores al Piloto 12, añadir `--stop-at-save`.

Los dos guardados proceden del mismo cruce. Se comprueba cada uno por separado desde el título. Con `--package` se revisan además cinco imágenes de la recarga en cada ancho (240, 320 y 480), el rótulo, el audio y la conservación de la partida. Sin esa opción solo se comprueba la compilación local.

La prueba de bordes compara el puente, el bosque, el sendero, el norte y la recarga del bosque con la decoración desactivada y activada. Usa los fotogramas 5, 10 y 15 de cada punto. Para repetir el análisis sobre las mismas 90 imágenes, usar otra salida y añadir `--reuse pruebas-bordes`. Revisar a ojo las uniones de la vegetación y el borde del agua. El recuento de huecos por sí solo no detecta patrones artificiales.

Para comprobar el instituto hay que medir el contorno del muro en la zona jugable. La referencia se obtiene andando hacia la izquierda hasta que se oculta el rótulo. Mantener el mismo paquete en las dos capturas.

```powershell
python -B github/tools/replay_route.py --exe DragonBallZBuusFuryRecomp-Panorama.exe --config recomp-src/game.toml --rom copia.gba --bios gba_bios.bin --resume pruebas-distrito/campus-reload --inputs github/tools/routes/campus-wall.txt --frames 260 --output paseo
python -B github/tools/capture_checkpoint.py --package paquete --rom copia.gba --bios gba_bios.bin --state paseo/last.state --output muro --first 5 --last 15 --step 5 --moved-hud --audio
python -B github/tools/forest_edges.py --package paquete --rom copia.gba --bios gba_bios.bin --campaign pruebas-distrito --output jardin --checkpoints campus-reload --wall muro
```

Con `--audit-only` en la orden de `forest_route.py` y sin `--package` se puede volver a verificar la cadena de entradas, estados y partidas ya guardada en la carpeta de salida. Usar los mismos binarios y configuración de la ejecución original. El resumen de los recorridos se escribe antes de las recargas del ZIP para que un fallo en ellas conserve las pruebas previas. Comprobar que estén presentes tanto `package` como `campus_package` antes de dar por válidas las dos recargas en el paquete.

Para repetir solo las comprobaciones del ZIP tras verificar el recorrido local, añadir `--audit-only --package paquete --package-output recargas` con una carpeta nueva. Se registran por separado las diferencias de rótulos en cada ancho. Un fallo del rótulo del bosque permite medir también el del instituto y hace fallar el control conjunto.

El rótulo empieza a cerrarse antes en algunas partidas. Los primeros cuatro instantes comparan el texto estable. Para el quinto, el registro final debe identificar una sola vez el contador de fotogramas emulados y coincidir en los tres anchos. Se arranca de nuevo desde la misma partida en la compilación local hasta ese instante y se exige igualdad de toda la máscara de letras. Esta referencia se conserva en `native-final` y se valida al reutilizarla.

### Vuelo a Ciudad del Oeste

```powershell
python -B github/tools/west_route.py --exe DragonBallZBuusFuryRecomp-Panorama.exe --config recomp-src/game.toml --rom copia.gba --bios gba_bios.bin --campaign pruebas-distrito --output pruebas-oeste
```

Parte de una copia de la partida del instituto. Se pueden usar guardados de una compilación anterior si coinciden el idioma, el origen y la huella registrada en el resumen. Se reproduce de una vez la carga desde el título, la clase, la salida, la comprobación del objetivo, el giro al oeste y el aterrizaje. Se exige que el resultado de los 11 713 fotogramas coincida con la escena de llegada, sin escrituras en la partida, estados intermedios ni instrucciones interpretadas. Una desviación del giro puede iniciar el encuentro de la aeronave. No se cuenta ese encuentro como llegada a la ciudad.

El Piloto 14 continúa tras el aterrizaje. Otros 9551 fotogramas comprueban la conversación en casa de Bulma, la salida a buscar el objeto, el aviso de la cápsula 2402, el reloj del Gran Saiyaman y la nueva misión de combatir el crimen. Con el Piloto 13 se debe usar `--flight-only`. Hasta la nueva misión se reproducen 21 264 fotogramas por idioma. El vuelo va seguido de cinco tramos encadenados por sus estados y sin escrituras en la partida. A continuación se vuelve por aire a Ciudad Satán, se comprueba la transformación y se disputa el combate. Los enemigos se mueven de forma distinta al cambiar de idioma. La prueba usa secuencias de combate separadas y exige el mismo resultado. En ambos casos se comprueban los tres puntos de atributos, el guardado y la recarga desde el título.

La ruta completa suma 27 979 fotogramas en español y 27 795 en inglés. `hero_path` indica la ruta de la nueva partida respecto a la carpeta del informe. Verificar `hero_save` antes de usarla en otra compilación. Añadir `--package paquete` para repetir la última recarga con el ZIP de Windows en los tres anchos.

## Trajes y textos del menú

`g++ -std=c++20 -O2 -Isrc tools/test_outfits.cpp src/outfits.cpp -o outfits.exe` y ejecutarlo con cada ROM admitida. Recorre todos los dibujos de los cinco personajes en todos los trajes y comprueba que la ROM original no cambia. `python -B tools/test_ui_text.py` falla si una fila, un aviso o una elección no tiene español.
