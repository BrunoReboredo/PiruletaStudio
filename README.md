# Piruleta Studio

Versión actual: **0.9** · 3 de diciembre de 2026.

## Introducción

Piruleta Studio es una aplicación de escritorio para Windows que reúne las animaciones, el marcador y las estadísticas de una retransmisión de Rocket League. Permite configurar los equipos y la serie, preparar o cargar vídeos y controlar lo que aparece en OBS desde un único panel.

La integración con OBS utiliza una sola fuente de navegador. Durante la serie, la app coordina la cinemática inicial, el marcador del juego, la victoria y las estadísticas; los controles de **Emisión y OBS** permiten intervenir manualmente cuando sea necesario. Puedes generar las animaciones con Blender o utilizar tus propios vídeos MP4.

## Índice

- [Introducción](#introducción)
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
- [Historial](#historial)
- [Contribuidores](#contribuidores)

## Configurar y emitir una serie
1. En **Configuración de la serie**, rellena los clubes, el formato y los datos de las animaciones: ruta de Blender, carpeta de entrega, EEVEE/Cycles, acabado, estadio, textos de Campo y Victoria, logo opcional de Campo y formato de los textos (tamaño, alineación, estilo, color, relieve y entrada suave).
2. Elige **Campo**, **Coches** o **Ambos**. Campo y Coches preparan tres MP4 (una apertura y las dos victorias); Ambos prepara cuatro. La entrega contiene solo MP4 y la biblioteca reutiliza los coincidentes. Campo utiliza la exportación rápida de 15 segundos y sus escudos aparecen desde el segundo 6.
3. Pulsa **Continuar al panel** y **Preparar vídeos**, o sube tus MP4: ambas victorias y al menos Campo o Coches. Los controles para mostrar/cortar animaciones y mostrar/ocultar estadísticas de prepartido y postpartido están en **Emisión y OBS**.
4. Configura la fuente y el selector de estadísticas de Prepartido si los vas a utilizar.
5. Al pulsar **Iniciar serie**, si hay datos válidos se muestra la previa de estadísticas sin límite de tiempo. Pulsa después **Elegir cinemática e iniciar** para escoger una apertura disponible. Si no hay datos de previa, aparece un aviso y se abre directamente la elección de cinemática. Cancelar permite seguir configurando o mantener la previa en pantalla.
6. Tras la cinemática continúa el juego. Se conserva el flujo MVP → victoria (en el último partido) → estadísticas y el control manual de las escenas.

Opciones de Overlay: rotación de patrocinadores a izquierda/derecha/ambos, posición independiente de repetición y prórroga, siglas de hasta cuatro caracteres cuando el nombre no cabe, correcciones de Compacto y angular, conexión en la cabecera común y botones de vista previa naranjas. Campo incorpora la nueva presentación con relieve y entrada suave, logo opcional de torneo y escudos cuadrados encuadrados sobre el césped. Las referencias de Coches/Victoria están renovadas. Se mantienen excluidos Pausa y el editor visual de Campo.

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

La ruta de Blender, el modo de render y la carpeta de entrega se configuran en **Configuración de la serie**. Los botones de generación están en **Blender y animaciones**. **EEVEE** es el modo rápido predeterminado: conserva 1920 × 1080 y las duraciones de la plantilla, con 32 muestras y sin trazado de rayos de EEVEE. **CYCLES** mantiene la opción de calidad anterior. La iluminación y los reflejos pueden variar entre motores; comprueba el resultado con Vista del programa.

Se prepara la apertura elegida (Campo, Coches o ambas) y las dos victorias antes de empezar, pero solo se renderizan los vídeos que no coinciden con la biblioteca. **Cargar preparación** sigue permitiendo recuperar un `manifest.json` de una exportación anterior si coincide con los datos y contenidos actuales.

#### Biblioteca automática

Se guarda en **`%LOCALAPPDATA%/Piruleta Studio/Biblioteca`**, fuera de la carpeta de cada versión para conservarla entre actualizaciones. El panel muestra la ruta completa y permite abrirla.

- **logos/** y **calcomanias/** guardan copias al continuar con una serie válida. Se comparan mediante SHA-256: el mismo contenido se reutiliza aunque cambie el nombre o la carpeta. No se comparan solo los nombres ni se interpretan como iguales imágenes visualmente parecidas con archivos distintos.
- **catalogo.json** conserva los nombres originales de los archivos y su referencia interna. La configuración de la serie pasa a usar las copias guardadas y deja de depender de que los originales sigan en Descargas.
- **videos/** guarda los clips completos generados a partir de esta versión y sus comprobaciones de integridad. Un vídeo incompleto o dañado no se reutiliza.
- Los vídeos se distinguen por equipos, nombres, abreviaturas, coches, colores, contenido de logos/calcomanías, cabecera, motor y revisión de plantilla/modelos/trabajador. Cambiar solo BO o ronda no vuelve a renderizar las animaciones.
- Si cambia un equipo, se generan su victoria y el prepartido; se reutiliza la victoria del otro. Si intercambias los equipos entre series, pueden reutilizarse ambas victorias. El prepartido depende del orden de los dos equipos.
- EEVEE y Cycles tienen vídeos independientes. No se utiliza un render de un motor como sustituto automático del otro.
- Si todos los clips elegidos coinciden, se habilita el inicio sin necesitar ejecutar Blender. Si pulsas Preparar vídeos igualmente, se copian los clips recuperados a una nueva carpeta de salida con su manifest guardado internamente, sin render.

Las preparaciones de versiones anteriores siguen cargándose manualmente con **Cargar preparación**; no se buscan ni se atribuyen automáticamente a EEVEE. Los vídeos propios se siguen seleccionando desde su apartado independiente.

Para usar vídeos propios, selecciona al menos una apertura (**Campo** o **Coches**) y ambas victorias (**Victoria equipo A** y **Victoria equipo B**) y pulsa **Usar estos vídeos**. Se admiten **MP4 con vídeo H.264**, se comprueba que tengan metadatos de vídeo y una duración válida y se respeta esa duración en el flujo. Comprueba la reproducción desde **Vista del programa** antes de emitir. No se ejecuta Blender para importar vídeos. Los archivos deben seguir disponibles en sus rutas.

Puedes mostrar Campo, Coches o cualquiera de las victorias manualmente y cortar la animación desde **Emisión y OBS**. Los vídeos de victoria A/B corresponden a los equipos de los datos iniciales, aunque después intercambies sus lados en Marcador.

### Estadísticas

Este apartado solo controla su aparición; no hay editor de jugadores ni de valores estadísticos.

- La aparición automática está activada por defecto y dura **10 segundos** después de cada partido.
- En el partido que decide la serie, se reproduce primero la victoria completa y después las estadísticas.
- **Mostrar hasta que las quite** permite mantenerlas sin límite; **Mostrar con temporizador** respeta la duración elegida y **Ocultar estadísticas** las retira al instante.
- Puedes añadir 10 segundos, pausar/reanudar el temporizador o desactivar la aparición automática. Ocultar estadísticas no corta una victoria que todavía se está reproduciendo.

### Emisión y OBS

Reúne los botones para mostrar/cortar animaciones y mostrar/ocultar estadísticas de prepartido y postpartido. También permite volver al partido, mostrar el cierre, cortar/alargar/pausar la escena actual y utilizar el control opcional de escenas de OBS por WebSocket. La URL única permanece visible en la parte superior de todas las categorías.

**Guardar configuración / Cargar configuración**, en la primera pestaña, conserva los equipos, los ajustes de animaciones y las opciones del marcador y los patrocinadores. No se guardan contraseñas ni se continúa automáticamente una emisión interrumpida.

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

Las 110 pruebas verifican el ciclo de serie, estadísticas y su visibilidad, temporizadores, controles del marcador, importación MP4, biblioteca de recursos por contenido, supervivencia de las copias al borrar los originales, reutilización total y parcial de vídeos, recuperación automática al configurar la misma serie, separación de motores, invalidación por cambios de plantilla y regeneración de clips dañados, además de conexión TCP/HTTP/WebSocket simulada. Las pruebas no sustituyen una emisión con Rocket League y OBS reales.

`vendor/` contiene una copia local del código y los recursos de IntroRocketLeague, OverlayRocketLeague y PostMatchRocketLeague. Studio reutiliza el receptor TCP y la representación de datos de Estadísticas y los diseños HTML originales. El trabajador Blender se adapta para no renderizar dos veces el prepartido. Los modelos y sus atribuciones se conservan en [CREDITOS](vendor/animations/CREDITOS.txt); se incluyen las licencias de los recursos de las apps de origen.

`data/` contiene renders y registros locales y no se incluye en Git. El código no modifica los repositorios de origen. No incluye instalador; la distribución es portable. Para compilar, instala PyInstaller en tu entorno de desarrollo y ejecuta `./build.ps1 -Python RUTA_A_PYTHON`. La versión portable conserva sus datos junto al ejecutable. El lanzador registra errores de inicio en `inicio.log`.

La prueba opcional `python -B tests/smoke_blender.py` comprueba con Blender real la carga de coches y plantilla y exporta dos fotogramas de prepartido y ambas victorias con EEVEE a 1080p, más imágenes de comprobación a 960 × 540. `--cycles` permite comprobar Cycles con vídeos de baja resolución. Estas secuencias breves se guardan en data/smoke_EEVEE o data/smoke_CYCLES y no son preparaciones para emitir ni se incorporan a la biblioteca de producción.

`python -B tests/smoke_library.py` comprueba el flujo completo con Blender real: genera tres clips EEVEE de dos fotogramas a 1080p y repite la preparación verificando que no se ejecuta Blender de nuevo. Utiliza una biblioteca de prueba aislada dentro de data/smoke_library.

Cámaras actualizadas: prepartido de 13 segundos (plano abierto → coche A → giro rápido al coche B → centro → plano inicial); victoria de 4 segundos con giro lateral más amplio. Para ver el nuevo recorrido, genera de nuevo los vídeos. Los MP4 ya exportados conservan su animación. El identificador interno 02_VICTORIA_2s se mantiene por compatibilidad; su duración real es de 4 segundos.

## Historial

Consulta el [historial completo de versiones y cambios](CHANGELOG.md).

## Contribuidores
[<img src="https://avatars.githubusercontent.com/u/113421203?v=4" width=115><br><sub>Bruno Reboredo Álvarez</sub>](https://github.com/Brunoo652)
