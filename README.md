# Piruleta Studio

Versión actual: **0.9** · 3 de diciembre de 2026.

## Introducción

Piruleta Studio es una aplicación de escritorio para Windows que reúne las animaciones, el marcador y las estadísticas de una retransmisión de Rocket League. Permite configurar los equipos y la serie, preparar o cargar vídeos y controlar lo que aparece en OBS desde un único panel.

La integración con OBS utiliza una sola fuente de navegador. Durante la serie, la app coordina la cinemática inicial, el marcador del juego, la victoria y las estadísticas; los controles de **Emisión y OBS** permiten intervenir manualmente cuando sea necesario. Puedes generar las animaciones con Blender o utilizar tus propios vídeos MP4.

## Índice

- [Novedades de la versión 0.9](#novedades-de-la-versión-09)
- [Novedades de la versión 0.8.7](#novedades-de-la-versión-087)
- [Configurar y emitir una serie](#configurar-y-emitir-una-serie)
- [Abrir](#abrir)
- [Preparar una serie](#preparar-una-serie)
  - [Control opcional de escenas de OBS](#control-opcional-de-escenas-de-obs)
- [Flujo automático](#flujo-automático)
- [Categorías del panel de control](#categorías-del-panel-de-control)
  - [Marcador](#marcador)
  - [Blender y animaciones](#blender-y-animaciones)
  - [Estadísticas](#estadísticas)
  - [Emisión y OBS](#emisión-y-obs)
- [Rocket League y OBS](#rocket-league-y-obs)
- [Desarrollo y validación](#desarrollo-y-validación)
- [Versión 0.5](#versión-05)
- [Versión 0.6](#versión-06)
- [Versión 0.6.1](#versión-061)
- [Estadísticas actualizadas](#estadísticas-actualizadas)
- [Versión 0.7 · integración de las tres apps](#versión-07--integración-de-las-tres-apps)
- [Versión 0.8 · novedades de Animaciones, Overlay y Estadísticas](#versión-08--novedades-de-animaciones-overlay-y-estadísticas)
- [0.8.3](#083)
- [Cámaras · 0.8.3](#cámaras--083)
- [Actualización 0.8.4](#actualización-084)
- [Versión 0.8.5](#versión-085)
- [Prepartido estadístico e iconos de acciones](#prepartido-estadístico-e-iconos-de-acciones)
- [Versión 0.8.6](#versión-086)
- [Integración de componentes · 25 de noviembre de 2026](#integración-de-componentes--25-de-noviembre-de-2026)
  - [Overlay actual](#overlay-actual)
  - [Animations 1.4.2](#animations-142)
  - [Métricas de Postpartido](#métricas-de-postpartido)
- [MMR medio oficial en Prepartido](#mmr-medio-oficial-en-prepartido)
  - [Equipos y selección de Prepartido](#equipos-y-selección-de-prepartido)
- [Selector limitado de Prepartido](#selector-limitado-de-prepartido)
- [Controles de equipos y animaciones](#controles-de-equipos-y-animaciones)
- [Historial](#historial)
- [Contribuidores](#contribuidores)

### Novedades de la versión 0.9

- Primera pestaña **Configuración de la serie**, con equipos, BO y todos los datos de preparación de animaciones.
- Apertura a elegir: **Campo**, **Coches** o **Ambos**. Solo se necesita una apertura y las dos victorias; la biblioteca genera o recupera únicamente los clips elegidos. También se admiten vídeos propios.
- Inicio de serie con estadísticas de prepartido si hay datos; después se elige la cinemática. Si no hay datos, se avisa y se pasa a la elección.
- Campo actualizado: textos con relieve y entrada suave, tamaño/alineación/estilo/color configurables, logo opcional de torneo y escudos ajustados sobre el césped. Se conserva la exportación rápida de 15 segundos con escudos desde el segundo 6.
- Overlay actualizado: patrocinadores a izquierda/derecha/ambos, posiciones independientes para repetición y prórroga, siglas de hasta cuatro caracteres y ajustes visuales de Compacto y angular.
- Configuración guardada con opciones del marcador y patrocinadores, manteniendo los datos iniciales de los equipos como referencia.
- Controles para mostrar/cortar animaciones y mostrar/ocultar estadísticas reunidos en **Emisión y OBS**. La configuración permanece en sus apartados.
- Conexión al juego en la cabecera común, vistas previas naranjas y referencias de Coches/Victoria actualizadas.
- Launcher principal recompilado, documentación y pruebas actualizadas. Se mantienen excluidos el modo Pausa y el editor visual de Campo.

### Novedades de la versión 0.8.7

- Integración de Overlay: publicidad rotativa y por jugada, goleador/asistente en repetición, diseño Compacto, estilos de estadísticas y organización actualizada de controles.
- Modelos y ajustes visuales actuales de Animations: faros, suelo y referencias; sin modo Pausa ni editor visual de Campo.
- Nuevas métricas de turbo y demoliciones con recogida durante el partido.
- Prepartido con las 20 métricas acordadas, máximo seis, orden configurable, selección automática, MMR medio y compatibilidad con perfiles anteriores. Líneas de los escudos extendidas hasta los datos.
- Marcador sincronizado con la primera pestaña; Aplicar cambios arriba a la derecha y retirada de sus botones de perfiles. Textos iniciales vacíos y formato obligatorio sin selección inicial.
- Campo con elección de estadio y dos textos independientes; texto de victoria configurable. Controles de emisión de animaciones al principio del apartado.
- Casillas unificadas en Elementos, Prepartido y Postpartido, con resaltado reducido.
- Launcher principal unificado en `portable/Piruleta Studio/Piruleta Studio.exe`, documentación, créditos y pruebas actualizados.


Aplicación de escritorio para Windows que reúne Animaciones, Overlay y Estadísticas con un estado compartido, una conexión TCP a Rocket League y control de escenas de OBS Studio.


## Configurar y emitir una serie

1. En **Configuración de la serie**, rellena los clubes, el formato y los datos de las animaciones: ruta de Blender, carpeta de entrega, EEVEE/Cycles, acabado, estadio, textos de Campo y Victoria, logo opcional de Campo y formato de los textos (tamaño, alineación, estilo, color, relieve y entrada suave).
2. Elige **Campo**, **Coches** o **Ambos**. Campo y Coches preparan tres MP4 (una apertura y las dos victorias); Ambos prepara cuatro. La entrega contiene solo MP4 y la biblioteca reutiliza los coincidentes. Campo utiliza la exportación rápida de 15 segundos y sus escudos aparecen desde el segundo 6.
3. Pulsa **Continuar al panel** y **Preparar vídeos**, o sube tus MP4: ambas victorias y al menos Campo o Coches. Los controles para mostrar/cortar animaciones y mostrar/ocultar estadísticas de prepartido y postpartido están en **Emisión y OBS**.
4. Configura la fuente y el selector de estadísticas de Prepartido si los vas a utilizar.
5. Al pulsar **Iniciar serie**, si hay datos válidos se muestra la previa de estadísticas sin límite de tiempo. Pulsa después **Elegir cinemática e iniciar** para escoger una apertura disponible. Si no hay datos de previa, aparece un aviso y se abre directamente la elección de cinemática. Cancelar permite seguir configurando o mantener la previa en pantalla.
6. Tras la cinemática continúa el juego. Se conserva el flujo MVP → victoria (en el último partido) → estadísticas y el control manual de las escenas.

Overlay actualizado: rotación de patrocinadores a izquierda/derecha/ambos, posición independiente de repetición y prórroga, siglas de hasta cuatro caracteres cuando el nombre no cabe, correcciones de Compacto y angular, conexión en la cabecera común y botones de vista previa naranjas. Campo incorpora la nueva presentación con relieve y entrada suave, logo opcional de torneo y escudos cuadrados encuadrados sobre el césped. Las referencias de Coches/Victoria están renovadas. Se mantienen excluidos Pausa y el editor visual de Campo.

## Abrir

La actualización de esta entrega está en **portable/Piruleta Studio/Piruleta Studio.exe**. Las versiones anteriores se conservan en sus carpetas para no interrumpir trabajos en curso. Abre el ejecutable con doble clic y conserva `_internal` a su lado. No necesita Python instalado. Las compilaciones de desarrollo con `build.ps1` se crean en `portable/Piruleta Studio/`.

Para ejecutar el código fuente, con Python 3.11 o posterior (incluido Tkinter), abre **Abrir Piruleta Studio.cmd**. Instala las dependencias con `python -m pip install -r requirements.txt`. También puedes ejecutar `python app.py` desde esta carpeta.

Puedes generar los vídeos con **Blender 4.4 o posterior**, o cargar tus propios vídeos sin instalar Blender. Para conectar OBS basta con una única URL de fuente de navegador; no necesita WebSocket ni contraseña. El control de escenas por WebSocket se conserva como opción adicional.

## Preparar una serie

1. Introduce nombre, abreviatura, logo PNG/JPG de hasta 4 MB, color y coche de cada equipo. Equipo A corresponde al lado azul del juego y B al naranja.
2. Opcionalmente selecciona una calcomanía ZIP o imagen. **Solo Octane, Fennec y Dominus.** Los BodyID del paquete tienen prioridad sobre el nombre de archivo. El coche se selecciona al identificarlo; se rechazan modelos incompatibles. Una imagen sin identificación necesita confirmación manual de compatibilidad; no se puede deducir su mapa UV con certeza y no se convierte entre coches.
3. Elige el BO y los ajustes de animaciones en **Configuración de la serie** y pulsa **Continuar al panel**. Se comparte la identidad con todos los elementos. Volver a continuar configura una nueva serie y reinicia el resultado; no modifica las tres apps de origen.
4. En **Panel de control → Blender y animaciones**, pulsa **Preparar vídeos** para generar la apertura elegida (Campo, Coches o ambas) y las dos victorias, o carga tus MP4 manualmente. Basta una apertura y ambas victorias. Se reutilizan los clips coincidentes de la biblioteca y se lee su duración real. Puedes cancelar la preparación; los archivos de trabajo quedan en la biblioteca interna y la carpeta de entrega recibe solo MP4.
5. Pulsa **Copiar URL para OBS**. En tu escena de OBS añade una **Fuente de navegador**, pega la dirección y establece **1920 × 1080**. Desactiva las opciones de cerrar la fuente cuando no esté visible y actualizarla al activarse para conservar la precarga de los vídeos.
6. Coloca esa fuente **encima de la captura de Rocket League**. Puedes mantener la misma escena de OBS durante toda la serie: la URL muestra prepartido, marcador, victoria, estadísticas y cierre automáticamente. Durante el partido el marcador es transparente; las animaciones y las estadísticas ocultan el juego. No necesitas otras fuentes ni contraseña.
7. Abre Vista del programa para revisar el resultado. Pulsa **Iniciar serie** cuando los equipos estén listos y antes del primer partido.

Los vídeos se precargan en la fuente de navegador. Las dos victorias ya están preparadas antes del inicio. La aparición depende de recibir `MatchEnded` y del sondeo del navegador; no hay render al terminar el partido. Todos los controles del panel siguen funcionando con esta única URL. Mantén Piruleta Studio abierto mientras la uses.

### Control opcional de escenas de OBS

Si además quieres cambiar las escenas de OBS, habilita su servidor WebSocket 5 en Herramientas → Ajustes del servidor WebSocket. El puerto predeterminado es 4455. Introduce la contraseña en el apartado opcional del panel; se conserva solo en memoria. **Conectar y preparar escenas** crea seis escenas `Piruleta · …` y una fuente compartida `Piruleta · Programa`. Si ya existen se reutilizan. Coloca la captura del juego debajo de esa fuente en `Piruleta · Partido`. No se inicia ni se detiene la emisión o grabación. Utiliza este modo como alternativa a la fuente añadida manualmente.

## Flujo automático

`Configuración → preparación → iniciar serie → estadísticas de prepartido (si hay) → elegir cinemática → partido → estadísticas (10 s) → siguiente partido`

Al terminar la serie: `partido → victoria completa del ganador → estadísticas (10 s) → fin de serie`.

Los vídeos generados con Blender duran 13 s para prepartido y 4 s para cada victoria. El prepartido incorpora los nuevos acercamientos a ambos coches, el giro rápido y el regreso al plano inicial; la victoria utiliza el nuevo barrido lateral. El identificador interno de la escena sigue siendo `02_VICTORIA_2s` por compatibilidad, aunque ahora dura 4 segundos. Los vídeos propios respetan su duración real. La duración predeterminada de estadísticas sigue siendo 10 s en ambos casos.

La versión 0.4 incorpora el diseño actualizado de PostMatchRocketLeague: estadísticas a pantalla completa, sin márgenes exteriores y con las filas distribuidas por toda la altura. La nueva plantilla de IntroRocketLeague cambia la firma de los vídeos de la biblioteca: pulsa Preparar vídeos para generar los nuevos recorridos en EEVEE o Cycles. Los clips anteriores se conservan, pero no se reutilizan automáticamente para la plantilla nueva. Cargar una preparación antigua o vídeos propios de forma manual sigue mostrando los archivos que hayas elegido.

Se admiten BO1, BO2, BO3, BO4, BO5 y BO7. Los formatos pares pueden acabar empatados; un empate muestra estadísticas y cierre, sin atribuir una victoria de serie a ningún equipo. La serie termina al alcanzar la mayoría de victorias o consumir el BO. No se contabilizan finales recibidos antes de Iniciar serie ni finales repetidos. Sin MatchGuid se usa el ciclo de inicio/final del partido como respaldo.

Las estadísticas se congelan al finalizar el partido; salir al menú o comenzar el siguiente no borra esa captura. Un inicio temprano no interrumpe las escenas en curso. Tras una serie finalizada, configura una nueva desde Datos.

## Categorías del panel de control

### Marcador

Reúne todas las opciones de la aplicación independiente Overlay, dentro de Studio y con una sola conexión al juego:

- **Ajustes:** BO, textos de cabecera y ronda, nombres y escudos, intercambio de equipos y victorias de serie con botones +/−. Los datos de los equipos se guardan y cargan desde la primera pestaña.
- **Elementos:** escudos, jugadores, estadísticas y turbo del jugador observado, acciones, repeticiones, cortina de gol, cámaras, publicidad y conteo automático de victorias. Estadísticas en Rectángulo o Barra compacta.
- **Diseño:** colores por hexadecimal, angular/rounded/classic/RCK/Compacto, tipografía, escala y vínculos de fondos a la paleta. Los diseños mantienen sus propios ajustes. Fondos está dentro de Diseño.
- **Cámaras:** hasta ocho enlaces de visualización VDO.Ninja / OBS Ninja asociados a nombres de jugadores.
- **Publicidad:** de dos a ocho rotativos, intervalo y espacios independientes para repetición y prórroga, con nombre y/o logo.
- Puerto de la Stats API, reconexión y configuración del INI del juego con copia de seguridad. Los goles, reloj y prórroga se reciben automáticamente del juego.

Las casillas se aplican al instante; usa **Aplicar cambios** para textos, colores hexadecimales y publicidad. Se han retirado las pestañas Posiciones y CSS libre y los controles de opacidad y posición. Los perfiles anteriores conservan sus valores. La copia de URL y la vista del programa permanecen en la cabecera común del panel. Los botones de guardar y cargar perfil del marcador se han retirado.

**Cambiar equipos de lado** intercambia identidades, colores y victorias; mantiene asociados los vídeos de victoria a su equipo original. La telemetría sigue correspondiendo a los lados azul/naranja del juego.

El diseño del marcador no vuelve a generar las animaciones. Los cambios de nombre/escudo del marcador son independientes de los textos y recursos de los vídeos ya preparados; para cambiar estos últimos, configura la identidad en Datos y genera o carga los nuevos vídeos.

**Reiniciar serie** borra el resultado anterior y mantiene el diseño y los vídeos. Se ha retirado el apartado Control manual de emergencia del marcador, incluidos los botones de final y siguiente partido manual.

### Blender y animaciones

La ruta de Blender, el modo de render y la carpeta donde guardar las animaciones se encuentran junto a los botones de generación. **EEVEE** es el modo rápido predeterminado: conserva 1920 × 1080 y las duraciones de la plantilla, con 32 muestras y sin trazado de rayos de EEVEE. **CYCLES** mantiene la opción de calidad anterior. La iluminación y los reflejos pueden variar entre motores; comprueba el resultado con Vista del programa.

Se preparan Campo, Coches y ambas victorias antes de empezar, pero solo se renderizan los vídeos que no coinciden con la biblioteca. **Cargar preparación** sigue permitiendo recuperar un `manifest.json` de una exportación anterior si coincide con los datos y contenidos actuales.

#### Biblioteca automática

Se guarda en **`%LOCALAPPDATA%/Piruleta Studio/Biblioteca`**, fuera de la carpeta de cada versión para conservarla entre actualizaciones. El panel muestra la ruta completa y permite abrirla.

- **logos/** y **calcomanias/** guardan copias al continuar con una serie válida. Se comparan mediante SHA-256: el mismo contenido se reutiliza aunque cambie el nombre o la carpeta. No se comparan solo los nombres ni se interpretan como iguales imágenes visualmente parecidas con archivos distintos.
- **catalogo.json** conserva los nombres originales de los archivos y su referencia interna. La configuración de la serie pasa a usar las copias guardadas y deja de depender de que los originales sigan en Descargas.
- **videos/** guarda los clips completos generados a partir de esta versión y sus comprobaciones de integridad. Un vídeo incompleto o dañado no se reutiliza.
- Los vídeos se distinguen por equipos, nombres, abreviaturas, coches, colores, contenido de logos/calcomanías, cabecera, motor y revisión de plantilla/modelos/trabajador. Cambiar solo BO o ronda no vuelve a renderizar las animaciones.
- Si cambia un equipo, se generan su victoria y el prepartido; se reutiliza la victoria del otro. Si intercambias los equipos entre series, pueden reutilizarse ambas victorias. El prepartido depende del orden de los dos equipos.
- EEVEE y Cycles tienen vídeos independientes. No se utiliza un render de un motor como sustituto automático del otro.
- Si los cuatro clips coinciden, se habilita el inicio sin necesitar ejecutar Blender. Si pulsas Preparar vídeos igualmente, se copian los clips recuperados a una nueva carpeta de salida con su manifest guardado internamente, sin render.

Las preparaciones de versiones anteriores siguen cargándose manualmente con **Cargar preparación**; no se buscan ni se atribuyen automáticamente a EEVEE. Los vídeos propios se siguen seleccionando desde su apartado independiente.

Para usar vídeos propios, selecciona **Campo**, **Coches**, **Victoria equipo A** y **Victoria equipo B** y pulsa **Usar estos vídeos**. Se admiten **MP4 con vídeo H.264**, se comprueba que tengan metadatos de vídeo y una duración válida y se respeta esa duración en el flujo. Comprueba la reproducción desde **Vista del programa** antes de emitir. No se ejecuta Blender para importar vídeos. Los archivos deben seguir disponibles en sus rutas.

Puedes mostrar prepartido o cualquiera de las victorias manualmente y cortar la animación desde esta categoría. Los vídeos de victoria A/B corresponden a los equipos de los datos iniciales, aunque después intercambies sus lados en Marcador.

### Estadísticas

Este apartado solo controla su aparición; no hay editor de jugadores ni de valores estadísticos.

- La aparición automática está activada por defecto y dura **10 segundos** después de cada partido.
- En el partido que decide la serie, se reproduce primero la victoria completa y después las estadísticas.
- **Mostrar hasta que las quite** permite mantenerlas sin límite; **Mostrar con temporizador** respeta la duración elegida y **Ocultar estadísticas** las retira al instante.
- Puedes añadir 10 segundos, pausar/reanudar el temporizador o desactivar la aparición automática. Ocultar estadísticas no corta una victoria que todavía se está reproduciendo.

### Emisión y OBS

Permite volver al partido, mostrar el cierre, cortar/alargar/pausar la escena actual y utilizar el control opcional de escenas de OBS por WebSocket. La URL única permanece visible en la parte superior de todas las categorías.

**Guardar datos / Cargar datos**, en el formulario inicial, conserva los equipos y las rutas de Blender y salida; los perfiles de diseño del marcador se guardan desde Marcador. No se guardan contraseñas ni se continúa automáticamente una emisión interrumpida.

## Rocket League y OBS

Cierra las apps independientes Overlay y Estadísticas mientras utilizas Studio. Studio utiliza una sola conexión TCP a `127.0.0.1:49123` y reconecta automáticamente. Si ya tenías activada Stats API no necesitas modificarla. Para una instalación nueva, consulta [Stats API oficial](https://www.rocketleague.com/developer/stats-api?lang=en); la configuración usada por las apps de origen es:

```ini
[TAGame.MatchStatsExporter_TA]
PacketSendRate=10
Port=49123
WebPort=49124
```

Haz una copia del INI antes de editarlo con el juego cerrado. Requiere modo espectador para los datos de turbo. El reloj no avanza por su cuenta si se pierden datos.

El programa local normalmente se sirve en `http://127.0.0.1:18767/program`. Si el puerto está ocupado se elige uno libre; usa la dirección indicada por la app. También hay rutas `/overlay` y `/postmatch` para comprobación. No configures varias fuentes Programa diferentes: la fuente compartida conserva la precarga de las victorias.

Si utilizas el control opcional por WebSocket y se pierde la conexión, la app lo indica y reintenta conectar. Recupera la escena actual al reconectar. La fuente por URL sigue funcionando independientemente de esa conexión. Si OBS estaba cerrado durante una victoria de dos segundos, puedes repetirla desde el panel. Las peticiones opcionales siguen el [protocolo oficial obs-websocket 5](https://github.com/obsproject/obs-websocket/blob/master/docs/generated/protocol.md).

## Desarrollo y validación

```powershell
python -B -m unittest discover -s tests -v
```

Las 41 pruebas verifican el ciclo de serie, estadísticas y su visibilidad, temporizadores, controles del marcador, importación MP4, biblioteca de recursos por contenido, supervivencia de las copias al borrar los originales, reutilización total y parcial de vídeos, recuperación automática al configurar la misma serie, separación de motores, invalidación por cambios de plantilla y regeneración de clips dañados, además de conexión TCP/HTTP/WebSocket simulada. Las pruebas no sustituyen una emisión con Rocket League y OBS reales.

`vendor/` contiene una copia local del código y los recursos de IntroRocketLeague, OverlayRocketLeague y PostMatchRocketLeague. Studio reutiliza el receptor TCP y la representación de datos de Estadísticas y los diseños HTML originales. El trabajador Blender se adapta para no renderizar dos veces el prepartido. Los modelos y sus atribuciones se conservan en [CREDITOS](vendor/animations/CREDITOS.txt); se incluyen las licencias de los recursos de las apps de origen.

`data/` contiene renders y registros locales y no se incluye en Git. El código no modifica los repositorios de origen. No incluye instalador; la distribución es portable. Para compilar, instala PyInstaller en tu entorno de desarrollo y ejecuta `./build.ps1 -Python RUTA_A_PYTHON`. La versión portable conserva sus datos junto al ejecutable. El lanzador registra errores de inicio en `inicio.log`.

La prueba opcional `python -B tests/smoke_blender.py` comprueba con Blender real la carga de coches y plantilla y exporta dos fotogramas de prepartido y ambas victorias con EEVEE a 1080p, más imágenes de comprobación a 960 × 540. `--cycles` permite comprobar Cycles con vídeos de baja resolución. Estas secuencias breves se guardan en data/smoke_EEVEE o data/smoke_CYCLES y no son preparaciones para emitir ni se incorporan a la biblioteca de producción.

`python -B tests/smoke_library.py` comprueba el flujo completo con Blender real: genera tres clips EEVEE de dos fotogramas a 1080p y repite la preparación verificando que no se ejecuta Blender de nuevo. Utiliza una biblioteca de prueba aislada dentro de data/smoke_library.

Cámaras actualizadas: prepartido de 13 segundos (plano abierto → coche A → giro rápido al coche B → centro → plano inicial); victoria de 4 segundos con giro lateral más amplio. Para ver el nuevo recorrido, genera de nuevo los vídeos. Los MP4 ya exportados conservan su animación. El identificador interno 02_VICTORIA_2s se mantiene por compatibilidad; su duración real es de 4 segundos.


## Versión 0.5

Las estadísticas automáticas esperan a `PodiumStart` y aparecen 3 segundos después, durante 10 segundos por defecto. La API oficial indica el inicio del podio, sin un evento específico que confirme cuándo termina la presentación del MVP. Si no llega el aviso del podio, se sigue viendo el juego y puedes mostrar las estadísticas desde el panel. En el último partido, el orden es podio/MVP → victoria → estadísticas: la victoria comienza 3 segundos después del aviso del podio y las estadísticas esperan al final de la animación. Los botones manuales permiten anticipar o cancelar la aparición.

La URL del programa aplica fundidos a negro de 800 ms al entrar y salir de estadísticas, prepartido y victorias (300 ms hasta negro, 200 ms manteniendo el negro y 300 ms para revelar la siguiente escena). Con la conexión opcional de OBS, las escenas comparten esa fuente y sus cambios son inmediatos para evitar aplicar otra transición encima.

En Marcador → Diseño puedes cambiar los colores de ambos equipos, del fondo y del texto. Las estadísticas usan la paleta actual del marcador, incluso para resultados ya guardados. Estos cambios no modifican los datos de serie ni invalidan los vídeos preparados: las animaciones conservan los colores elegidos en Datos de serie.

## Versión 0.6

El marcador aparece solo durante el juego, incluidas las pausas y repeticiones. Se oculta al finalizar el partido, durante el podio, las estadísticas y las cinemáticas. La URL independiente del marcador respeta también este estado; las vistas de ejemplo siguen disponibles.

Al terminar la última pantalla de estadísticas de la serie, el panel indica el final y vuelve a Datos de la serie con los equipos vacíos. El resultado final permanece en OBS mientras rellenas la siguiente serie. Las barras de victorias se alinean con los bordes de los logos; Elementos usa casillas con marca de verificación.

El prepartido sitúa los nombres blancos entre los logos y los coches, sin paneles de fondo. Debes preparar nuevos vídeos para ver la nueva composición (los anteriores siguen pudiendo cargarse manualmente). Las tomas de cámara y la duración se conservan.

El programa reproduce un fragmento de 8 segundos de arranque de motor al comenzar el vídeo de prepartido, a volumen moderado, y lo detiene si se cambia de escena. Funciona también con vídeos manuales: el sonido lo añade la fuente del programa, no está incrustado en el MP4. En OBS el audio sale por la fuente de navegador: comprueba que su canal no esté silenciado. Autor: Joseph Sardin / BigSoundBank, CC0. Procedencia y adaptación en `vendor/audio/CREDITOS.txt` y en `_internal/vendor/audio/CREDITOS.txt` de la versión portable.

## Versión 0.6.1

Las nuevas series usan marcador rounded y tipografía Verdana. La cabecera se configura en Marcador → Textos.

La generación de Blender elimina los discos de fondo detrás de los escudos y conserva los logos. Prepara nuevos vídeos para aplicar este cambio; los vídeos ya renderizados no se modifican.

En la 0.6.1 el último partido automático sigue el orden podio/MVP → victoria → estadísticas. La victoria espera al aviso PodiumStart más 3 segundos, se reproduce completa y después aparecen las estadísticas. Si las estadísticas están desactivadas se mantiene el MVP y la victoria, y después termina la serie. Los botones manuales siguen permitiendo adelantar las escenas.

La ventana y el ejecutable usan el icono de la piruleta del logo; el icono multirresolución está en `vendor/branding/piruleta.ico`.

## Estadísticas actualizadas

Se integran los cambios de PostMatchRocketLeague: la última fila muestra TURBO USADO, una estimación acumulada por jugador (100 equivale a un depósito). Solo cuenta las bajadas observadas al usar turbo; las recogidas entre muestras pueden ocultar parte del consumo. Descarta comparaciones durante repeticiones, pausas, demoliciones y cambios de ronda. Si faltan datos se muestra un guion; conectarse a mitad de partido solo permite medir lo observado desde entonces.

Studio conserva el total del partido finalizado mientras se muestran las escenas y lo reinicia para el siguiente partido. Mantiene sus colores en directo, perfiles y orden MVP → victoria → estadísticas. No es necesario regenerar los vídeos de Blender.

## Versión 0.7 · integración de las tres apps

Preparar vídeos produce cuatro clips: Campo (15 s, 1080p60), Coches (13 s) y una victoria por equipo (4 s). Campo utiliza el mismo exportador rápido de la app de animaciones: composición directa y H.264, sin Blender. En Blender y animaciones puedes elegir Champions Field, Mannfield o Estadio DFH. Coches utiliza la nueva arena envolvente, ruedas Dieci, faros y escudos iluminados. La biblioteca conserva cada clip completo y reutiliza coincidencias. Cambiar solo EEVEE/Cycles reutiliza Campo, cuyo motor siempre es rápido.

Al pulsar Iniciar serie aparece la elección Campo/Coches. Ambas aperturas pasan al juego y conservan el resto del flujo. Campo también tiene archivo manual y botón de emisión manual. Las preparaciones antiguas de tres vídeos siguen siendo válidas para Coches; Campo se habilita cuando añades su cuarto vídeo. El motor de arranque suena solo en Coches.

Estadísticas muestra solo duración predeterminada, mostrar hasta ocultar, ocultar y selección ordenada de entre 1 y 6 métricas básicas. Incluye puntos, goles, asistencias, tiros, salvadas, toques de balón, contactos entre coches, demoliciones y turbo usado. Menos de seis filas se centran y usan las nuevas barras. No se añaden los controles de periodo, agregación ni las estadísticas avanzadas de la app individual. Se mantienen el color del marcador y el orden MVP → victoria → estadísticas del último partido.

Marcador incorpora fondos de turbo y estadísticas independientes para cada equipo y el cambio de fondo degradado/plano. Conserva los checks, las barras alineadas con los logos, el logo de torneo configurable y los perfiles anteriores. Las repeticiones de goles siguen visibles; los archivos de repetición y las partidas públicas identificadas se ocultan.

Para ejecutar el código fuente con Campo rápido instala las dependencias de `requirements.txt`; el ejecutable portable ya las incluye. Las apps individuales no se modifican. Genera nuevos vídeos para usar la arena nueva y Campo.

## Versión 0.8 · novedades de Animaciones, Overlay y Estadísticas

- Animaciones: acabado común Brillante, Anodizada, Mate, Metálico (suave) o Perla anodizada. Conserva las calcomanías y sus materiales; los bordes pintados en negro son independientes. El acabado participa en la biblioteca solo para coches sin calcomanía. Campo mantiene exportación rápida y los nuevos tamaños/posiciones laterales de los escudos.
- Entrega: la carpeta elegida recibe exclusivamente los cuatro MP4. Los proyectos Blender, recursos, registros y manifest permanecen en la biblioteca interna (`trabajos/`). Cargar preparación permite elegir cualquier MP4 de una entrega para recuperar sus datos internos; también acepta manifest.json antiguos. Si se mueve una entrega y no se encuentra su registro, se pueden importar los vídeos manualmente.
- Marcador: cortina gráfica de gol de tres segundos, configurable en Elementos y con prueba independiente. No se duplica en la repetición y conserva el efecto del último gol; no muestra nombres de goleadores. Mantiene sus colores, fondos y barras alineadas.
- Estadísticas: conservación de todos los jugadores ante paquetes parciales, identificadores compartidos y TeamNum azul omitido. Columnas adaptadas a 1v1, 2v2 y 3v3, crédito y versión. Entrada/salida de 500 ms en el panel de estadísticas, coordinada con el fundido a negro del programa. Se mantiene la selección de hasta seis básicas, sin incorporar periodos ni métricas avanzadas.
- En Emisión y OBS puedes ajustar la espera tras el inicio del podio/MVP entre 0,5 y 30 segundos (predeterminado 3). Se conserva el orden final MVP → victoria completa → estadísticas. Si el aviso del podio llega antes del cierre del resultado se conserva su instante.

Abre la 0.8 desde el launcher actualizado. Para ver los cambios de pintura y Campo prepara nuevos vídeos; los archivos anteriores no se modifican. Se mantienen Campo/Coches como elección de apertura, MP4 manuales, la misma URL para OBS y la vuelta a Datos al cerrar la serie.

## 0.8.3

Overlay con barra de repetición de gol en los estilos angular, redondeado y clásico, y cámaras de estadísticas y turbos mediante enlaces de visualización OBS Ninja / VDO.Ninja. Las tres opciones están en Elementos. Configurar cámaras permite asociar hasta ocho jugadores con sus enlaces; se guardan en el perfil del marcador. La vista previa muestra las cámaras configuradas o marcos de ejemplo.

## Cámaras · 0.8.3

La pestaña Cámaras del marcador contiene las opciones Cámara estadísticas y Cámaras turbos, y los campos para asociar hasta ocho jugadores a sus enlaces OBS Ninja. Aplica la configuración con Aplicar diseño. La opción automática muestra las cámaras de los turbos durante 6,5 segundos al terminar la repetición de un gol. La activación manual mantiene las cámaras visibles. Los ajustes se guardan con el perfil.


## Actualización 0.8.4

- Cámaras manuales excluyentes en Marcador → Cámaras. Al activar estadísticas se desactivan turbos y viceversa.
- Cámaras de turbo automáticas durante 6,5 segundos tras la repetición, con precarga de los enlaces.
- Durante la repetición se ocultan marcador, estadísticas, turbos y cámaras. La barra de repetición conserva su opción independiente.
- Cámaras a todo ancho y fondo transparente, conservando la franja del nombre y turbo. En RCK son rectangulares con cabeceras inclinadas.
- Una única instancia de Piruleta Studio en Windows, tanto desde el launcher como desde el ejecutable.

Abre `Abrir Piruleta Studio.cmd` para usar la 0.9. Los enlaces OBS Ninja / VDO.Ninja y los modos de cámara se guardan en los perfiles.


## Versión 0.8.5

- Coches incorpora las plataformas elevadas, pantallas curvas con marco, fondos animados y aros continuos de Animaciones 1.4.1. VS iluminado y victoria rediseñada con GANADOR y texto a la izquierda, escudo y nombre a la derecha.
- En Blender y animaciones, Texto de victoria permite personalizar ambas victorias. Aplica el texto antes de preparar vídeos. Los perfiles guardados anteriormente toman la cabecera como texto inicial. Cambiar este texto regenera las victorias y permite reutilizar Coches y Campo.
- Una ejecución de Blender prepara todos los clips de coches que falten. El render de vídeo evita las vistas previas y el guardado de proyectos Blender. Los clips terminados se conservan en biblioteca si se interrumpe un render posterior. La carpeta de entrega recibe los cuatro MP4.
- Marcador incorpora Ajustes con formato, textos, tres acciones y fichas de Equipo azul y Equipo naranja. Borrar nombres y escudos vacía las identidades del marcador. Los datos de los equipos usados para generar animaciones se editan en la primera pestaña.
- BO4 muestra cuatro huecos de serie. La barra angular inferior acompaña la inclinación del marcador. El turbo inferior se reduce al mostrar seis cámaras en angular, classic y rounded. La cámara de estadísticas conserva su tamaño y RCK mantiene su distribución.
- Pestañas del marcador a todo ancho y botones inferiores reservados. Launcher y ejecutable identifican la versión 0.8.5.

Cierra la app y abre `Abrir Piruleta Studio.cmd`. El launcher abre el ejecutable 0.8.5 cuando está instalado y dispone de ejecución desde código como alternativa. Prepara nuevos vídeos para ver la ambientación actualizada. Campo conserva sus 15 segundos y escudos desde el segundo 6.


## Prepartido estadístico e iconos de acciones

Estadísticas contiene dos pestañas: Prepartido y Postpartido.

En Prepartido conecta Google Sheets, SQLite o un DSN SQL/ODBC, asigna las columnas y selecciona los dos equipos de la fuente. Sus nombres, logos, torneo, ronda y selección de hasta seis estadísticas son independientes del postpartido. Puedes filtrar los datos por columna y elegir composición por equipos o jugadores. Las conexiones a Sheets privadas admiten JSON de cuenta de servicio. La app guarda la ruta al JSON, sin copiar la clave. Los controladores ODBC se configuran en Windows.

Al preparar vídeos, recuperar una preparación de biblioteca o importar los MP4, Studio muestra automáticamente CARA A CARA si la fuente está lista. Si la fuente termina de cargar después, la previa aparece en ese momento. Se mantiene durante toda la preparación y mientras eliges Campo o Coches. Al confirmar la cinemática se retira, y no vuelve a aparecer durante esa serie aunque lleguen señales de nuevas partidas. Una nueva configuración de equipos habilita la previa de la siguiente serie. Sin una fuente válida se indica el problema en Conexión y datos.

La conexión y la selección se guardan en `Biblioteca/prepartido.json`. También puedes guardar y cargar una configuración de prepartido. Vista previa usa los datos reales sin cambiar la escena de emisión. Los logos PNG/JPEG/WebP de la fuente admiten enlaces, BLOB y base64. Los logos de postpartido siguen siendo los equipos de la serie.

Postpartido conserva los controles de duración, mostrar hasta ocultar y ocultar, con hasta seis estadísticas básicas. La cabecera muestra el escudo, el nombre, el resultado y los totales de tiros, salvadas y asistencias de cada equipo. El aviso de datos ausentes queda centrado en el pie. El final de serie sigue el orden MVP → victoria → estadísticas.

Marcador → Elementos incorpora Iconos de acciones. Los eventos de gol, asistencia, parada, tiro y demolición muestran el icono original animado durante 4,5 segundos. Se ocultan durante repeticiones. Los recursos y su referencia de origen están incluidos en `vendor/overlay/assets/action-icons-source.txt`. También se ajustan la altura y posición de las barras de jugadores y el tamaño del turbo con seis cámaras, según Overlay 1.2.4.


## Versión 0.8.6

- Overlay incorpora los iconos al extremo opuesto al nombre, tiro y gol simultáneos y una sola entrada por tipo de acción. Los avisos duran 4,5 segundos.
- Las demoliciones muestran la bomba en el atacante y un aviso de atacante, bomba y víctima sobre toda la barra de la víctima, con el color del atacante. Las repeticiones limpian los avisos.
- Las vistas previas prueban la apertura de Windows y el navegador; si ambos fallan, el enlace queda copiado para abrirlo manualmente.
- Postpartido vuelve a mostrar tiros, salvadas y asistencias bajo los nombres, sumando todos los jugadores registrados.
- Prepartido añade un único botón Mostrar prepartido / Ocultar prepartido. Permite mostrar la previa durante la serie, sin duración fija. Ocultarla devuelve la escena que corresponde al flujo de la serie. Las señales de los partidos y el orden de victoria se siguen procesando mientras está visible.
- La previa automática durante la preparación conserva su funcionamiento. Si se oculta manualmente, permanece oculta hasta volver a mostrarla. Al elegir Campo o Coches para iniciar la serie, se retira la previa.

Cierra Studio y abre `Abrir Piruleta Studio.cmd` para ejecutar la 0.9. La URL de OBS sirve las nuevas pantallas.


## Integración de componentes · 25 de noviembre de 2026

### Overlay actual

- Publicidad con tres espacios rotativos iniciales, ampliables entre dos y ocho, intervalo de 3 a 60 segundos y patrocinadores independientes de repetición y prórroga. Cada espacio admite nombre, logo PNG/JPG de hasta 4 MB o ambos. Las filas vacías se ocultan. Incluye vistas previas de ambas jugadas e imagen de ejemplo `vendor/overlay/assets/patrocinate-aqui.png`.
- El patrocinio de prórroga aparece únicamente durante la primera cuenta atrás de prórroga; se retira al comenzar a jugar y oculta temporalmente las estadísticas y el turbo inferior. El patrocinio de repetición utiliza el color del equipo goleador. La publicidad respeta la visibilidad del juego en la URL única de OBS.
- Repeticiones con goleador, asistente e iconos; sin asistencia se centra el goleador. La velocidad sigue leyéndose directamente en km/h.
- Pestañas Ajustes, Elementos, Diseño, Cámaras y Publicidad. Elementos agrupa General, Cámaras y Publicidad. Fondos queda integrado en Diseño; se retiran los controles de CSS libre, posiciones y opacidad. Los perfiles anteriores conservan esos valores.
- Estadísticas del jugador en Rectángulo o Barra compacta; diseño Compacto con su propia paleta y posiciones, independiente de los diseños habituales y RCK. Turbos laterales al borde, estadísticas abajo a la izquierda y turbo inferior con margen de 12 píxeles.
- Los colores siguen admitiendo valores hexadecimales y solo afectan al marcador y las estadísticas. Las barras de victorias mantienen la alineación exterior con los escudos.
- Configurar conexión al juego permite elegir la instalación de Rocket League y activar la Stats API, conservando una copia de seguridad del INI. Se mantiene una sola conexión para todas las gráficas; reinicia el juego si modificas su configuración.

### Animations 1.4.2

- Faros más suaves y orientados hacia el suelo; cuatro lentes del Octane alineadas, luces inferiores pequeñas y eliminación de puntos blancos flotantes. Modelos actualizados.
- Suelo inferior #1C1A1A con iluminación tenue, conservando aros y líneas LED.
- Referencias de Coches y Victoria disponibles en Blender y animaciones antes de generar vídeos.
- Se conservan los cuatro MP4, Campo rápido, sus tiempos y la biblioteca. Los cambios visuales requieren volver a preparar Coches y las dos victorias; la firma del generador impide reutilizar por error los vídeos del diseño anterior. Campo puede reutilizarse. Los vídeos cargados manualmente conservan su aspecto original.
- No se incorpora el modo Pausa ni el editor visual de Campo.

### Métricas de Postpartido

Añadidas Turbo recogido, Tiempo usando turbo (s), Tiempo sin turbo (s), Demoliciones hechas y Demoliciones recibidas. Se mantiene el máximo de seis métricas seleccionadas.

El turbo recogido suma `BoostAmount` de los eventos `BoostPickup`; los tiempos se calculan a partir de la telemetría del coche durante el juego activo, sin sumar pausas, repeticiones, cuentas atrás ni interrupciones largas de conexión. Las demoliciones recibidas se registran con los eventos de demolición; para las realizadas se combinan el contador del juego y los eventos sin duplicarlos. El resultado final conserva las métricas aunque empiece otro partido; el siguiente comienza con acumuladores nuevos. Necesitan que la API del juego envíe los eventos y datos correspondientes.

## MMR medio oficial en Prepartido

En **Prepartido → Estadísticas de serie y torneo** puedes seleccionar **MMR medio**, dentro del límite de seis filas. Conecta o actualiza la BBDD para detectar `mmr_medio` o `MMRAvg` (también se admiten `mmr_media` y `AverageMMR`). Usa el valor de equipo recibido, sin recalcularlo a partir de todos los jugadores.

En Bigness corresponde a **Media total del equipo (3 "mejores")**, publicada en **GOLD DIVISION S4** y **SILVER DIVISION S4**. La columna está disponible tanto en `equipos` como en `silver_equipos`, y las vistas de equipos la exponen como `MMRAvg`. Tu selección actual de estadísticas se conserva.


### Equipos y selección de Prepartido

El marcador toma nombres, abreviaturas, escudos y colores de **Datos de los equipos** al pulsar **Continuar al panel**. Guarda o carga esos datos desde la primera pestaña; se han retirado los botones de guardar/cargar perfil del marcador. Sus ajustes en directo siguen disponibles.

En **Estadísticas → Prepartido → Datos a mostrar** aparece directamente el selector de métricas, con casillas, orden y botones Subir/Bajar. Admite entre una y seis y aplica automáticamente la selección y el orden, sin modificar Postpartido. La fuente, las columnas y los equipos de la base de datos se configuran en la pestaña **Conexión y datos**.

Elementos, Prepartido y Postpartido comparten las mismas casillas con marca de verificación. El resaltado al pasar el ratón conserva el comportamiento de Elementos, con la intensidad reducida a la mitad sobre el fondo del panel.


## Selector limitado de Prepartido

Prepartido permite elegir únicamente Goles, Asistencias, Tiros, Salvadas, Victorias, Derrotas, Diferencia de goles, Porcentaje de goles, Puesto, Goles por partido, Asistencias por partido, Tiros por partido, Salvadas por partido, Puntos, Series jugadas, Series ganadas, Series perdidas, Diferencia de serie, Goles en contra y MMR medio. Máximo seis seleccionadas y ordenables. Partidos ganados se identifica como Series ganadas y no aparece duplicado.

Porcentaje de goles se obtiene de su columna en la fuente y no se sustituye por el porcentaje de victorias. Si no hay medias por partido, se calculan con los totales y Partidos jugados; este último se puede asignar como columna auxiliar. Se calculan las diferencias de goles y de series cuando faltan y están disponibles los respectivos totales. Los perfiles anteriores conservan la selección compatible; Goles a favor pasa a Goles y Puntos a Puntos de clasificación internamente. Si ninguna métrica anterior es compatible, se usa la selección inicial. El catálogo de Postpartido no cambia.

Modelos de coches de Animations sincronizados con los ajustes del 26 de noviembre de 2026. La firma de la biblioteca cambia para Coches y las dos victorias; vuelve a prepararlos para ver los modelos nuevos. Campo conserva sus vídeos guardados.


## Controles de equipos y animaciones

El marcador se sincroniza con nombre, abreviatura, logo y color de la primera pestaña mientras preparas la serie. Durante una serie iniciada, editar un borrador no cambia sus equipos en directo. Aplicar cambios está arriba a la derecha del apartado Marcador. Texto de arriba y Texto de abajo comienzan vacíos; el formato comienza sin seleccionar y debe elegirse antes de Iniciar serie.

Mostrar animaciones en la emisión está al principio de Blender y animaciones. En la generación se puede elegir Champions Field, Mannfield o Estadio DFH y editar los dos textos de Campo (texto inicial y segundo texto), además del Texto de victoria. Los textos de Campo y Victoria son independientes de las cabeceras del marcador. Cambiar Campo solo requiere preparar ese vídeo; cambiar el texto de victoria solo requiere las dos victorias. Los perfiles guardan estas opciones y los antiguos conservan sus textos anteriores.


La comparativa central permite elegir **No mostrar**: oculta la barra y los totales centrales y centra el nombre de cada estadística. Se puede configurar por separado en Prepartido y Postpartido. Se ha retirado de Postpartido la fila de totales de tiros, salvadas y asistencias situada debajo de los nombres de los equipos.

## Historial
hacer

## Contribuidores

[<img src="https://avatars.githubusercontent.com/u/113421203?v=4" width=115><br><sub>Bruno Reboredo Álvarez</sub>](https://github.com/Brunoo652) 
