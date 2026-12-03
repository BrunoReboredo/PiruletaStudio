# Piruleta Studio

Versión actual: **0.9** · 3 de diciembre de 2026.

Piruleta Studio es una aplicación de escritorio para Windows que reúne las animaciones, el marcador y las estadísticas de una retransmisión de Rocket League. Permite configurar los equipos y la serie, preparar o cargar vídeos y controlar lo que aparece en OBS desde un único panel.

## Índice

- [Abrir](#abrir)
  - [Para qué sirve la app](#para-qué-sirve-la-app)
- [Conectar con Rocket League y OBS](#conectar-con-rocket-league-y-obs)
  - [Conectar Piruleta Studio a Rocket League](#conectar-piruleta-studio-a-rocket-league)
  - [Conectar Piruleta Studio a OBS](#conectar-piruleta-studio-a-obs)
- [Flujo automático](#flujo-automático)
  - [Control opcional de escenas de OBS](#control-opcional-de-escenas-de-obs)
- [Configurar la serie](#configurar-la-serie)
- [Categorías del panel de control](#categorías-del-panel-de-control)
  - [Marcador](#marcador)
  - [Blender y animaciones](#blender-y-animaciones)
  - [Estadísticas](#estadísticas)
  - [Emisión y OBS](#emisión-y-obs)
- [Historial](#historial)
- [Contribuidores](#contribuidores)

## Abrir

El ejecutable principal está en **portable/Piruleta Studio/Piruleta Studio.exe**. Las versiones anteriores se conservan en sus carpetas para no interrumpir trabajos en curso. Abre el ejecutable con doble clic y conserva `_internal` a su lado. No necesita Python instalado.

También puedes usar **Abrir Piruleta Studio.cmd** o el acceso del escritorio: el launcher abre el ejecutable principal cuando está instalado.

Puedes generar los vídeos con **Blender 4.4 o posterior**, o cargar tus propios vídeos sin instalar Blender. Para conectar OBS basta con una única URL de fuente de navegador; no necesita WebSocket ni contraseña. El control de escenas por WebSocket se conserva como opción adicional.

### Para qué sirve la app

Piruleta Studio es una aplicación de escritorio para Windows que reúne las animaciones, el marcador y las estadísticas de una retransmisión de Rocket League. Permite configurar los equipos y la serie, preparar o cargar vídeos y controlar lo que aparece en OBS desde un único panel.

La integración con OBS utiliza una sola fuente de navegador. Durante la serie, la app coordina la cinemática inicial, el marcador del juego, la victoria y las estadísticas; los controles de **Emisión y OBS** permiten intervenir manualmente cuando sea necesario. Puedes generar las animaciones con Blender o utilizar tus propios vídeos MP4.

## Conectar con Rocket League y OBS

### Conectar Piruleta Studio a Rocket League
Studio recibe el marcador y las estadísticas mediante la Stats API de Rocket League. Para activarla:
1. Cierra Rocket League y las aplicaciones independientes de Overlay y Estadísticas.
2. En Studio, completa Configuración de la serie y pulsa Continuar al panel.
3. Pulsa Conectar al juego, en la cabecera del panel.
4. Selecciona la carpeta donde está instalado Rocket League. Debe contener TAGame/Config, donde la app busca TAStatsAPI.ini o DefaultStatsAPI.ini.
5. Studio configura la API y guarda una copia de seguridad si modifica el archivo.
6. Abre de nuevo Rocket League y entra como espectador en un partido. Studio se conecta automáticamente y comienza a recibir los datos.
El puerto predeterminado es 49123. Si tu instalación utiliza otro, Studio conserva el puerto del archivo al configurar la conexión. Puedes revisarlo en Marcador → Ajustes → Puerto de la Stats API.

Si aparece «Esperando Rocket League», comprueba que has reiniciado el juego, que has seleccionado su carpeta de instalación correcta y que el puerto coincide. Studio reintenta conectarse automáticamente. Para recibir los datos de turbo debes estar en modo espectador.

### Conectar Piruleta Studio a OBS
La opción habitual utiliza una única fuente de navegador, que muestra las animaciones, el marcador y las estadísticas:
1. Mantén Piruleta Studio abierto y pulsa Copiar URL para OBS.
2. En OBS, abre la escena que utilizarás para emitir y añade una Fuente de navegador.
3. Pega la dirección copiada y establece 1920 de ancho y 1080 de alto.
4. Desactiva las opciones de cerrar la fuente cuando no esté visible y de actualizarla al activar la escena. Así se conservan los vídeos precargados.
5. Coloca la fuente encima de la captura de Rocket League.
6. Comprueba el resultado con los botones de Emisión y OBS.
Utiliza siempre la URL que muestra Studio: el puerto puede cambiar si está ocupado. La fuente funciona mientras la aplicación permanece abierta.

Con este método puedes mantener una sola escena de OBS durante toda la serie. No necesitas WebSocket ni contraseña. Si también quieres que Studio cambie las escenas de OBS, consulta Control opcional de escenas de OBS.

## Flujo automático

`Configuración → preparación → iniciar serie → estadísticas de prepartido (si hay) → elegir cinemática → partido → estadísticas (10 s) → siguiente partido`

Después de cada partido se espera al podio/MVP y al retraso configurado antes de mostrar las estadísticas. En el último partido, el orden es: `partido → MVP → victoria completa del ganador → estadísticas → fin de serie`.

Campo dura 15 s; los vídeos generados con Blender duran 13 s para Coches y 4 s para cada victoria. El prepartido incorpora los nuevos acercamientos a ambos coches, el giro rápido y el regreso al plano inicial; la victoria utiliza el nuevo barrido lateral. El identificador interno de la escena sigue siendo `02_VICTORIA_2s` por compatibilidad, aunque ahora dura 4 segundos. Los vídeos propios respetan su duración real. La duración predeterminada de estadísticas sigue siendo 10 s en ambos casos.

Se admiten BO1, BO2, BO3, BO4, BO5 y BO7. Los formatos pares pueden acabar empatados; un empate muestra estadísticas y cierre, sin atribuir una victoria de serie a ningún equipo. La serie termina al alcanzar la mayoría de victorias o consumir el BO. No se contabilizan finales recibidos antes de Iniciar serie ni finales repetidos. Sin MatchGuid se usa el ciclo de inicio/final del partido como respaldo.

Las estadísticas se congelan al finalizar el partido; salir al menú o comenzar el siguiente no borra esa captura. Un inicio temprano no interrumpe las escenas en curso. Tras una serie finalizada, la app vuelve a **Configuración de la serie** para introducir los siguientes equipos.

Al pulsar **Iniciar serie**, si hay datos válidos se muestra la previa de estadísticas sin límite de tiempo. Pulsa **Elegir cinemática e iniciar** para escoger una apertura disponible. Si no hay datos de previa, aparece un aviso y se abre directamente la elección de cinemática. Cancelar permite seguir configurando o mantener la previa en pantalla.

### Control opcional de escenas de OBS

Si además quieres cambiar las escenas de OBS, habilita su servidor WebSocket 5 en Herramientas → Ajustes del servidor WebSocket. El puerto predeterminado es 4455. Introduce la contraseña en el apartado opcional del panel; se conserva solo en memoria. **Conectar y preparar escenas** crea seis escenas `Piruleta · …` y una fuente compartida `Piruleta · Programa`. Si ya existen se reutilizan. Coloca la captura del juego debajo de esa fuente en `Piruleta · Partido`. No se inicia ni se detiene la emisión o grabación. Utiliza este modo como alternativa a la fuente añadida manualmente.

## Configurar la serie

Sigue estos pasos para dejar la aplicación lista antes de pulsar **Iniciar serie**.

1. **Introduce los equipos.** En la primera pestaña, **Configuración de la serie**, rellena el nombre, la abreviatura, el logo PNG/JPG de hasta 4 MB, el color y el coche de cada equipo. Equipo A corresponde al lado azul del juego y B al naranja.
2. **Añade las calcomanías, si las vas a usar.** Se admiten paquetes ZIP o imágenes compatibles únicamente con **Octane, Fennec y Dominus**. La app identifica el coche por los datos del paquete; una imagen sin identificación requiere confirmar manualmente su compatibilidad. No se convierten calcomanías entre coches.
3. **Elige el formato y las animaciones.** Selecciona el BO y la apertura que quieres preparar: **Campo**, **Coches** o **Ambos**. Siempre se necesitan las dos victorias, pero basta una apertura. Para generar vídeos, indica la ruta de Blender, la carpeta de entrega, EEVEE/Cycles y el acabado de los coches. En Campo puedes elegir estadio, ambos textos, su tamaño, alineación, estilo y color, relieve, entrada suave y un logo opcional de torneo. Configura también el texto de las victorias. Si vas a utilizar vídeos propios, puedes cargarlos después sin instalar Blender.
4. **Aplica la configuración.** Pulsa **Continuar al panel** para validar y compartir los datos de los equipos. Volver a pulsarlo para una nueva configuración reinicia el resultado de la serie. Puedes guardar o cargar la configuración desde la primera pestaña.
5. **Prepara o carga los vídeos.** En **Blender y animaciones**, pulsa **Preparar vídeos** para generar o recuperar de la biblioteca los clips elegidos. Campo o Coches producen tres MP4 —una apertura y dos victorias—; Ambos produce cuatro. La entrega contiene solo MP4. Para usar tus vídeos, selecciona las rutas de al menos una apertura y ambas victorias y pulsa **Usar estos vídeos**. Espera a que la app indique que están listos; sus duraciones se detectan automáticamente.
6. **Ajusta el marcador y las estadísticas.** En **Marcador**, revisa textos, diseño, colores, elementos, cámaras y publicidad, y pulsa **Aplicar cambios** donde corresponda. En **Estadísticas → Prepartido**, conecta la fuente si quieres mostrar una previa, asigna las columnas, selecciona los equipos y elige hasta seis datos. En **Postpartido**, elige hasta seis estadísticas, su orden, la comparativa central y la duración predeterminada (10 s). El prepartido es opcional: sin datos válidos podrás continuar tras el aviso.
7. **Comprueba la conexión y OBS.** Abre Rocket League con Stats API activada y verifica el estado de conexión de Studio. Si necesitas configurarla, utiliza **Conectar al juego** en la cabecera. Copia la URL del programa y prepara la fuente de navegador como se explica en [Rocket League y OBS](#rocket-league-y-obs).
8. **Revisa la salida.** Abre **Vista del programa** y comprueba equipos, colores y vídeos. Los botones de **Emisión y OBS** permiten probar las animaciones y mostrar u ocultar estadísticas. Deja los dos equipos, el BO, al menos una apertura y ambas victorias preparados. Con todo listo, ya puedes pulsar **Iniciar serie** antes del primer partido.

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

El diseño del marcador no vuelve a generar las animaciones. Los cambios de nombre/escudo del marcador son independientes de los textos y recursos de los vídeos ya preparados; para cambiar estos últimos, configura la identidad en la primera pestaña y genera o carga los nuevos vídeos.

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

Se divide en **Prepartido** y **Postpartido**. En Prepartido se configura la fuente de datos, la correspondencia de columnas, los equipos y las métricas de la previa. En Postpartido se eligen la duración predeterminada, la comparativa central y hasta seis métricas ordenadas. No hay un editor manual de los valores del partido.

Las estadísticas automáticas duran **10 segundos** por defecto. En el partido que decide la serie aparecen después del MVP y de la victoria completa. Los botones para mostrar y ocultar ambas pantallas están en **Emisión y OBS**; ocultar estadísticas no corta una victoria que todavía se esté reproduciendo.

### Emisión y OBS

Reúne los botones para mostrar/cortar animaciones y mostrar/ocultar estadísticas de prepartido y postpartido. También permite volver al partido, mostrar el cierre, cortar/alargar/pausar la escena actual y utilizar el control opcional de escenas de OBS por WebSocket. La URL única permanece visible en la parte superior de todas las categorías.

**Guardar configuración / Cargar configuración**, en la primera pestaña, conserva los equipos, los ajustes de animaciones y las opciones del marcador y los patrocinadores. No se guardan contraseñas ni se continúa automáticamente una emisión interrumpida.

## Historial

Consulta el [historial completo de versiones y cambios](CHANGELOG.md).

## Contribuidores
[<img src="https://avatars.githubusercontent.com/u/113421203?v=4" width=115><br><sub>Bruno Reboredo Álvarez</sub>](https://github.com/Brunoo652)
