# Historial de cambios de Piruleta Studio

[Volver al README](README.md#historial).

Las notas se conservan por versión, de la más reciente a la más antigua. Describen el comportamiento de cada entrega; las instrucciones actuales están en el README. Las actualizaciones que no tenían una versión explícita se agrupan al final sin asignarles una.

## 0.9 — 3 de diciembre de 2026

- Primera pestaña **Configuración de la serie**, con equipos, BO y todos los datos de preparación de animaciones.
- Apertura a elegir: **Campo**, **Coches** o **Ambos**. Solo se necesita una apertura y las dos victorias; la biblioteca genera o recupera únicamente los clips elegidos. También se admiten vídeos propios.
- Inicio de serie con estadísticas de prepartido si hay datos; después se elige la cinemática. Si no hay datos, se avisa y se pasa a la elección.
- Campo actualizado: textos con relieve y entrada suave, tamaño/alineación/estilo/color configurables, logo opcional de torneo y escudos ajustados sobre el césped. Se conserva la exportación rápida de 15 segundos con escudos desde el segundo 6.
- Overlay actualizado: patrocinadores a izquierda/derecha/ambos, posiciones independientes para repetición y prórroga, siglas de hasta cuatro caracteres y ajustes visuales de Compacto y angular.
- Configuración guardada con opciones del marcador y patrocinadores, manteniendo los datos iniciales de los equipos como referencia.
- Controles para mostrar/cortar animaciones y mostrar/ocultar estadísticas reunidos en **Emisión y OBS**. La configuración permanece en sus apartados.
- Conexión al juego en la cabecera común, vistas previas naranjas y referencias de Coches/Victoria actualizadas.
- Launcher principal recompilado, documentación y pruebas actualizadas. Se mantienen excluidos el modo Pausa y el editor visual de Campo.

## 0.8.7

- Integración de Overlay: publicidad rotativa y por jugada, goleador/asistente en repetición, diseño Compacto, estilos de estadísticas y organización actualizada de controles.
- Modelos y ajustes visuales actuales de Animations: faros, suelo y referencias; sin modo Pausa ni editor visual de Campo.
- Nuevas métricas de turbo y demoliciones con recogida durante el partido.
- Prepartido con las 20 métricas acordadas, máximo seis, orden configurable, selección automática, MMR medio y compatibilidad con perfiles anteriores. Líneas de los escudos extendidas hasta los datos.
- Marcador sincronizado con la primera pestaña; Aplicar cambios arriba a la derecha y retirada de sus botones de perfiles. Textos iniciales vacíos y formato obligatorio sin selección inicial.
- Campo con elección de estadio y dos textos independientes; texto de victoria configurable. Controles de emisión de animaciones al principio del apartado.
- Casillas unificadas en Elementos, Prepartido y Postpartido, con resaltado reducido.
- Launcher principal unificado en `portable/Piruleta Studio/Piruleta Studio.exe`, documentación, créditos y pruebas actualizados.

## 0.8.6

- Overlay incorpora los iconos al extremo opuesto al nombre, tiro y gol simultáneos y una sola entrada por tipo de acción. Los avisos duran 4,5 segundos.
- Las demoliciones muestran la bomba en el atacante y un aviso de atacante, bomba y víctima sobre toda la barra de la víctima, con el color del atacante. Las repeticiones limpian los avisos.
- Las vistas previas prueban la apertura de Windows y el navegador; si ambos fallan, el enlace queda copiado para abrirlo manualmente.
- Postpartido vuelve a mostrar tiros, salvadas y asistencias bajo los nombres, sumando todos los jugadores registrados.
- Prepartido añade un único botón Mostrar prepartido / Ocultar prepartido. Permite mostrar la previa durante la serie, sin duración fija. Ocultarla devuelve la escena que corresponde al flujo de la serie. Las señales de los partidos y el orden de victoria se siguen procesando mientras está visible.
- La previa automática durante la preparación conserva su funcionamiento. Si se oculta manualmente, permanece oculta hasta volver a mostrarla. Al elegir Campo o Coches para iniciar la serie, se retira la previa.

Cierra Studio y abre `Abrir Piruleta Studio.cmd` para ejecutar la 0.9. La URL de OBS sirve las nuevas pantallas.

## 0.8.5

- Coches incorpora las plataformas elevadas, pantallas curvas con marco, fondos animados y aros continuos de Animaciones 1.4.1. VS iluminado y victoria rediseñada con GANADOR y texto a la izquierda, escudo y nombre a la derecha.
- En Blender y animaciones, Texto de victoria permite personalizar ambas victorias. Aplica el texto antes de preparar vídeos. Los perfiles guardados anteriormente toman la cabecera como texto inicial. Cambiar este texto regenera las victorias y permite reutilizar Coches y Campo.
- Una ejecución de Blender prepara todos los clips de coches que falten. El render de vídeo evita las vistas previas y el guardado de proyectos Blender. Los clips terminados se conservan en biblioteca si se interrumpe un render posterior. La carpeta de entrega recibe los cuatro MP4.
- Marcador incorpora Ajustes con formato, textos, tres acciones y fichas de Equipo azul y Equipo naranja. Borrar nombres y escudos vacía las identidades del marcador. Los datos de los equipos usados para generar animaciones se editan en la primera pestaña.
- BO4 muestra cuatro huecos de serie. La barra angular inferior acompaña la inclinación del marcador. El turbo inferior se reduce al mostrar seis cámaras en angular, classic y rounded. La cámara de estadísticas conserva su tamaño y RCK mantiene su distribución.
- Pestañas del marcador a todo ancho y botones inferiores reservados. Launcher y ejecutable identifican la versión 0.8.5.

Cierra la app y abre `Abrir Piruleta Studio.cmd`. El launcher abre el ejecutable 0.8.5 cuando está instalado y dispone de ejecución desde código como alternativa. Prepara nuevos vídeos para ver la ambientación actualizada. Campo conserva sus 15 segundos y escudos desde el segundo 6.

## 0.8.4

- Cámaras manuales excluyentes en Marcador → Cámaras. Al activar estadísticas se desactivan turbos y viceversa.
- Cámaras de turbo automáticas durante 6,5 segundos tras la repetición, con precarga de los enlaces.
- Durante la repetición se ocultan marcador, estadísticas, turbos y cámaras. La barra de repetición conserva su opción independiente.
- Cámaras a todo ancho y fondo transparente, conservando la franja del nombre y turbo. En RCK son rectangulares con cabeceras inclinadas.
- Una única instancia de Piruleta Studio en Windows, tanto desde el launcher como desde el ejecutable.

Abre `Abrir Piruleta Studio.cmd` para usar la 0.9. Los enlaces OBS Ninja / VDO.Ninja y los modos de cámara se guardan en los perfiles.

## 0.8.3

Overlay con barra de repetición de gol en los estilos angular, redondeado y clásico, y cámaras de estadísticas y turbos mediante enlaces de visualización OBS Ninja / VDO.Ninja. Las tres opciones están en Elementos. Configurar cámaras permite asociar hasta ocho jugadores con sus enlaces; se guardan en el perfil del marcador. La vista previa muestra las cámaras configuradas o marcos de ejemplo.

### Cámaras

La pestaña Cámaras del marcador contiene las opciones Cámara estadísticas y Cámaras turbos, y los campos para asociar hasta ocho jugadores a sus enlaces OBS Ninja. Aplica la configuración con Aplicar diseño. La opción automática muestra las cámaras de los turbos durante 6,5 segundos al terminar la repetición de un gol. La activación manual mantiene las cámaras visibles. Los ajustes se guardan con el perfil.

## 0.8

- Animaciones: acabado común Brillante, Anodizada, Mate, Metálico (suave) o Perla anodizada. Conserva las calcomanías y sus materiales; los bordes pintados en negro son independientes. El acabado participa en la biblioteca solo para coches sin calcomanía. Campo mantiene exportación rápida y los nuevos tamaños/posiciones laterales de los escudos.
- Entrega: la carpeta elegida recibe exclusivamente los cuatro MP4. Los proyectos Blender, recursos, registros y manifest permanecen en la biblioteca interna (`trabajos/`). Cargar preparación permite elegir cualquier MP4 de una entrega para recuperar sus datos internos; también acepta manifest.json antiguos. Si se mueve una entrega y no se encuentra su registro, se pueden importar los vídeos manualmente.
- Marcador: cortina gráfica de gol de tres segundos, configurable en Elementos y con prueba independiente. No se duplica en la repetición y conserva el efecto del último gol; no muestra nombres de goleadores. Mantiene sus colores, fondos y barras alineadas.
- Estadísticas: conservación de todos los jugadores ante paquetes parciales, identificadores compartidos y TeamNum azul omitido. Columnas adaptadas a 1v1, 2v2 y 3v3, crédito y versión. Entrada/salida de 500 ms en el panel de estadísticas, coordinada con el fundido a negro del programa. Se mantiene la selección de hasta seis básicas, sin incorporar periodos ni métricas avanzadas.
- En Emisión y OBS puedes ajustar la espera tras el inicio del podio/MVP entre 0,5 y 30 segundos (predeterminado 3). Se conserva el orden final MVP → victoria completa → estadísticas. Si el aviso del podio llega antes del cierre del resultado se conserva su instante.

Abre la 0.8 desde el launcher actualizado. Para ver los cambios de pintura y Campo prepara nuevos vídeos; los archivos anteriores no se modifican. Se mantienen Campo/Coches como elección de apertura, MP4 manuales, la misma URL para OBS y la vuelta a Datos al cerrar la serie.

## 0.7

Preparar vídeos produce cuatro clips: Campo (15 s, 1080p60), Coches (13 s) y una victoria por equipo (4 s). Campo utiliza el mismo exportador rápido de la app de animaciones: composición directa y H.264, sin Blender. En Blender y animaciones puedes elegir Champions Field, Mannfield o Estadio DFH. Coches utiliza la nueva arena envolvente, ruedas Dieci, faros y escudos iluminados. La biblioteca conserva cada clip completo y reutiliza coincidencias. Cambiar solo EEVEE/Cycles reutiliza Campo, cuyo motor siempre es rápido.

Al pulsar Iniciar serie aparece la elección Campo/Coches. Ambas aperturas pasan al juego y conservan el resto del flujo. Campo también tiene archivo manual y botón de emisión manual. Las preparaciones antiguas de tres vídeos siguen siendo válidas para Coches; Campo se habilita cuando añades su cuarto vídeo. El motor de arranque suena solo en Coches.

Estadísticas muestra solo duración predeterminada, mostrar hasta ocultar, ocultar y selección ordenada de entre 1 y 6 métricas básicas. Incluye puntos, goles, asistencias, tiros, salvadas, toques de balón, contactos entre coches, demoliciones y turbo usado. Menos de seis filas se centran y usan las nuevas barras. No se añaden los controles de periodo, agregación ni las estadísticas avanzadas de la app individual. Se mantienen el color del marcador y el orden MVP → victoria → estadísticas del último partido.

Marcador incorpora fondos de turbo y estadísticas independientes para cada equipo y el cambio de fondo degradado/plano. Conserva los checks, las barras alineadas con los logos, el logo de torneo configurable y los perfiles anteriores. Las repeticiones de goles siguen visibles; los archivos de repetición y las partidas públicas identificadas se ocultan.

Para ejecutar el código fuente con Campo rápido instala las dependencias de `requirements.txt`; el ejecutable portable ya las incluye. Las apps individuales no se modifican. Genera nuevos vídeos para usar la arena nueva y Campo.

## 0.6.1

Las nuevas series usan marcador rounded y tipografía Verdana. La cabecera se configura en Marcador → Textos.

La generación de Blender elimina los discos de fondo detrás de los escudos y conserva los logos. Prepara nuevos vídeos para aplicar este cambio; los vídeos ya renderizados no se modifican.

En la 0.6.1 el último partido automático sigue el orden podio/MVP → victoria → estadísticas. La victoria espera al aviso PodiumStart más 3 segundos, se reproduce completa y después aparecen las estadísticas. Si las estadísticas están desactivadas se mantiene el MVP y la victoria, y después termina la serie. Los botones manuales siguen permitiendo adelantar las escenas.

La ventana y el ejecutable usan el icono de la piruleta del logo; el icono multirresolución está en `vendor/branding/piruleta.ico`.

## 0.6

El marcador aparece solo durante el juego, incluidas las pausas y repeticiones. Se oculta al finalizar el partido, durante el podio, las estadísticas y las cinemáticas. La URL independiente del marcador respeta también este estado; las vistas de ejemplo siguen disponibles.

Al terminar la última pantalla de estadísticas de la serie, el panel indica el final y vuelve a Datos de la serie con los equipos vacíos. El resultado final permanece en OBS mientras rellenas la siguiente serie. Las barras de victorias se alinean con los bordes de los logos; Elementos usa casillas con marca de verificación.

El prepartido sitúa los nombres blancos entre los logos y los coches, sin paneles de fondo. Debes preparar nuevos vídeos para ver la nueva composición (los anteriores siguen pudiendo cargarse manualmente). Las tomas de cámara y la duración se conservan.

El programa reproduce un fragmento de 8 segundos de arranque de motor al comenzar el vídeo de prepartido, a volumen moderado, y lo detiene si se cambia de escena. Funciona también con vídeos manuales: el sonido lo añade la fuente del programa, no está incrustado en el MP4. En OBS el audio sale por la fuente de navegador: comprueba que su canal no esté silenciado. Autor: Joseph Sardin / BigSoundBank, CC0. Procedencia y adaptación en `vendor/audio/CREDITOS.txt` y en `_internal/vendor/audio/CREDITOS.txt` de la versión portable.

## 0.5

Las estadísticas automáticas esperan a `PodiumStart` y aparecen 3 segundos después, durante 10 segundos por defecto. La API oficial indica el inicio del podio, sin un evento específico que confirme cuándo termina la presentación del MVP. Si no llega el aviso del podio, se sigue viendo el juego y puedes mostrar las estadísticas desde el panel. En el último partido, el orden es podio/MVP → victoria → estadísticas: la victoria comienza 3 segundos después del aviso del podio y las estadísticas esperan al final de la animación. Los botones manuales permiten anticipar o cancelar la aparición.

La URL del programa aplica fundidos a negro de 800 ms al entrar y salir de estadísticas, prepartido y victorias (300 ms hasta negro, 200 ms manteniendo el negro y 300 ms para revelar la siguiente escena). Con la conexión opcional de OBS, las escenas comparten esa fuente y sus cambios son inmediatos para evitar aplicar otra transición encima.

En Marcador → Diseño puedes cambiar los colores de ambos equipos, del fondo y del texto. Las estadísticas usan la paleta actual del marcador, incluso para resultados ya guardados. Estos cambios no modifican los datos de serie ni invalidan los vídeos preparados: las animaciones conservan los colores elegidos en Datos de serie.

## 0.4

La versión 0.4 incorpora el diseño actualizado de PostMatchRocketLeague: estadísticas a pantalla completa, sin márgenes exteriores y con las filas distribuidas por toda la altura. La nueva plantilla de IntroRocketLeague cambia la firma de los vídeos de la biblioteca: pulsa Preparar vídeos para generar los nuevos recorridos en EEVEE o Cycles. Los clips anteriores se conservan, pero no se reutilizan automáticamente para la plantilla nueva. Cargar una preparación antigua o vídeos propios de forma manual sigue mostrando los archivos que hayas elegido.

## Actualizaciones sin versión explícita

### Estadísticas actualizadas

Se integran los cambios de PostMatchRocketLeague: la última fila muestra TURBO USADO, una estimación acumulada por jugador (100 equivale a un depósito). Solo cuenta las bajadas observadas al usar turbo; las recogidas entre muestras pueden ocultar parte del consumo. Descarta comparaciones durante repeticiones, pausas, demoliciones y cambios de ronda. Si faltan datos se muestra un guion; conectarse a mitad de partido solo permite medir lo observado desde entonces.

Studio conserva el total del partido finalizado mientras se muestran las escenas y lo reinicia para el siguiente partido. Mantiene sus colores en directo, perfiles y orden MVP → victoria → estadísticas. No es necesario regenerar los vídeos de Blender.

### Prepartido estadístico e iconos de acciones

Estadísticas contiene dos pestañas: Prepartido y Postpartido.

En Prepartido conecta Google Sheets, SQLite o un DSN SQL/ODBC, asigna las columnas y selecciona los dos equipos de la fuente. Sus nombres, logos, torneo, ronda y selección de hasta seis estadísticas son independientes del postpartido. Puedes filtrar los datos por columna y elegir composición por equipos o jugadores. Las conexiones a Sheets privadas admiten JSON de cuenta de servicio. La app guarda la ruta al JSON, sin copiar la clave. Los controladores ODBC se configuran en Windows.

Al preparar vídeos, recuperar una preparación de biblioteca o importar los MP4, Studio muestra automáticamente CARA A CARA si la fuente está lista. Si la fuente termina de cargar después, la previa aparece en ese momento. Se mantiene durante toda la preparación y mientras eliges Campo o Coches. Al confirmar la cinemática se retira, y no vuelve a aparecer durante esa serie aunque lleguen señales de nuevas partidas. Una nueva configuración de equipos habilita la previa de la siguiente serie. Sin una fuente válida se indica el problema en Conexión y datos.

La conexión y la selección se guardan en `Biblioteca/prepartido.json`. También puedes guardar y cargar una configuración de prepartido. Vista previa usa los datos reales sin cambiar la escena de emisión. Los logos PNG/JPEG/WebP de la fuente admiten enlaces, BLOB y base64. Los logos de postpartido siguen siendo los equipos de la serie.

Postpartido conserva los controles de duración, mostrar hasta ocultar y ocultar, con hasta seis estadísticas básicas. La cabecera muestra el escudo, el nombre, el resultado y los totales de tiros, salvadas y asistencias de cada equipo. El aviso de datos ausentes queda centrado en el pie. El final de serie sigue el orden MVP → victoria → estadísticas.

Marcador → Elementos incorpora Iconos de acciones. Los eventos de gol, asistencia, parada, tiro y demolición muestran el icono original animado durante 4,5 segundos. Se ocultan durante repeticiones. Los recursos y su referencia de origen están incluidos en `vendor/overlay/assets/action-icons-source.txt`. También se ajustan la altura y posición de las barras de jugadores y el tamaño del turbo con seis cámaras, según Overlay 1.2.4.

### Integración de componentes · 25 de noviembre de 2026

#### Overlay actual

- Publicidad con tres espacios rotativos iniciales, ampliables entre dos y ocho, intervalo de 3 a 60 segundos y patrocinadores independientes de repetición y prórroga. Cada espacio admite nombre, logo PNG/JPG de hasta 4 MB o ambos. Las filas vacías se ocultan. Incluye vistas previas de ambas jugadas e imagen de ejemplo `vendor/overlay/assets/patrocinate-aqui.png`.
- El patrocinio de prórroga aparece únicamente durante la primera cuenta atrás de prórroga; se retira al comenzar a jugar y oculta temporalmente las estadísticas y el turbo inferior. El patrocinio de repetición utiliza el color del equipo goleador. La publicidad respeta la visibilidad del juego en la URL única de OBS.
- Repeticiones con goleador, asistente e iconos; sin asistencia se centra el goleador. La velocidad sigue leyéndose directamente en km/h.
- Pestañas Ajustes, Elementos, Diseño, Cámaras y Publicidad. Elementos agrupa General, Cámaras y Publicidad. Fondos queda integrado en Diseño; se retiran los controles de CSS libre, posiciones y opacidad. Los perfiles anteriores conservan esos valores.
- Estadísticas del jugador en Rectángulo o Barra compacta; diseño Compacto con su propia paleta y posiciones, independiente de los diseños habituales y RCK. Turbos laterales al borde, estadísticas abajo a la izquierda y turbo inferior con margen de 12 píxeles.
- Los colores siguen admitiendo valores hexadecimales y solo afectan al marcador y las estadísticas. Las barras de victorias mantienen la alineación exterior con los escudos.
- Configurar conexión al juego permite elegir la instalación de Rocket League y activar la Stats API, conservando una copia de seguridad del INI. Se mantiene una sola conexión para todas las gráficas; reinicia el juego si modificas su configuración.

#### Animations 1.4.2

- Faros más suaves y orientados hacia el suelo; cuatro lentes del Octane alineadas, luces inferiores pequeñas y eliminación de puntos blancos flotantes. Modelos actualizados.
- Suelo inferior #1C1A1A con iluminación tenue, conservando aros y líneas LED.
- Referencias de Coches y Victoria disponibles en Blender y animaciones antes de generar vídeos.
- Se conservan los cuatro MP4, Campo rápido, sus tiempos y la biblioteca. Los cambios visuales requieren volver a preparar Coches y las dos victorias; la firma del generador impide reutilizar por error los vídeos del diseño anterior. Campo puede reutilizarse. Los vídeos cargados manualmente conservan su aspecto original.
- No se incorpora el modo Pausa ni el editor visual de Campo.

#### Métricas de Postpartido

Añadidas Turbo recogido, Tiempo usando turbo (s), Tiempo sin turbo (s), Demoliciones hechas y Demoliciones recibidas. Se mantiene el máximo de seis métricas seleccionadas.

El turbo recogido suma `BoostAmount` de los eventos `BoostPickup`; los tiempos se calculan a partir de la telemetría del coche durante el juego activo, sin sumar pausas, repeticiones, cuentas atrás ni interrupciones largas de conexión. Las demoliciones recibidas se registran con los eventos de demolición; para las realizadas se combinan el contador del juego y los eventos sin duplicarlos. El resultado final conserva las métricas aunque empiece otro partido; el siguiente comienza con acumuladores nuevos. Necesitan que la API del juego envíe los eventos y datos correspondientes.

### MMR medio oficial en Prepartido

En **Prepartido → Estadísticas de serie y torneo** puedes seleccionar **MMR medio**, dentro del límite de seis filas. Conecta o actualiza la BBDD para detectar `mmr_medio` o `MMRAvg` (también se admiten `mmr_media` y `AverageMMR`). Usa el valor de equipo recibido, sin recalcularlo a partir de todos los jugadores.

En Bigness corresponde a **Media total del equipo (3 "mejores")**, publicada en **GOLD DIVISION S4** y **SILVER DIVISION S4**. La columna está disponible tanto en `equipos` como en `silver_equipos`, y las vistas de equipos la exponen como `MMRAvg`. Tu selección actual de estadísticas se conserva.


#### Equipos y selección de Prepartido

El marcador toma nombres, abreviaturas, escudos y colores de **Datos de los equipos** al pulsar **Continuar al panel**. Guarda o carga esos datos desde la primera pestaña; se han retirado los botones de guardar/cargar perfil del marcador. Sus ajustes en directo siguen disponibles.

En **Estadísticas → Prepartido → Datos a mostrar** aparece directamente el selector de métricas, con casillas, orden y botones Subir/Bajar. Admite entre una y seis y aplica automáticamente la selección y el orden, sin modificar Postpartido. La fuente, las columnas y los equipos de la base de datos se configuran en la pestaña **Conexión y datos**.

Elementos, Prepartido y Postpartido comparten las mismas casillas con marca de verificación. El resaltado al pasar el ratón conserva el comportamiento de Elementos, con la intensidad reducida a la mitad sobre el fondo del panel.

### Selector limitado de Prepartido

Prepartido permite elegir únicamente Goles, Asistencias, Tiros, Salvadas, Victorias, Derrotas, Diferencia de goles, Porcentaje de goles, Puesto, Goles por partido, Asistencias por partido, Tiros por partido, Salvadas por partido, Puntos, Series jugadas, Series ganadas, Series perdidas, Diferencia de serie, Goles en contra y MMR medio. Máximo seis seleccionadas y ordenables. Partidos ganados se identifica como Series ganadas y no aparece duplicado.

Porcentaje de goles se obtiene de su columna en la fuente y no se sustituye por el porcentaje de victorias. Si no hay medias por partido, se calculan con los totales y Partidos jugados; este último se puede asignar como columna auxiliar. Se calculan las diferencias de goles y de series cuando faltan y están disponibles los respectivos totales. Los perfiles anteriores conservan la selección compatible; Goles a favor pasa a Goles y Puntos a Puntos de clasificación internamente. Si ninguna métrica anterior es compatible, se usa la selección inicial. El catálogo de Postpartido no cambia.

Modelos de coches de Animations sincronizados con los ajustes del 26 de noviembre de 2026. La firma de la biblioteca cambia para Coches y las dos victorias; vuelve a prepararlos para ver los modelos nuevos. Campo conserva sus vídeos guardados.

### Controles de equipos y animaciones

El marcador se sincroniza con nombre, abreviatura, logo y color de la primera pestaña mientras preparas la serie. Durante una serie iniciada, editar un borrador no cambia sus equipos en directo. Aplicar cambios está arriba a la derecha del apartado Marcador. Texto de arriba y Texto de abajo comienzan vacíos; el formato comienza sin seleccionar y debe elegirse antes de Iniciar serie.

Mostrar animaciones en la emisión está al principio de Blender y animaciones. En la generación se puede elegir Champions Field, Mannfield o Estadio DFH y editar los dos textos de Campo (texto inicial y segundo texto), además del Texto de victoria. Los textos de Campo y Victoria son independientes de las cabeceras del marcador. Cambiar Campo solo requiere preparar ese vídeo; cambiar el texto de victoria solo requiere las dos victorias. Los perfiles guardan estas opciones y los antiguos conservan sus textos anteriores.


La comparativa central permite elegir **No mostrar**: oculta la barra y los totales centrales y centra el nombre de cada estadística. Se puede configurar por separado en Prepartido y Postpartido. Se ha retirado de Postpartido la fila de totales de tiros, salvadas y asistencias situada debajo de los nombres de los equipos.
