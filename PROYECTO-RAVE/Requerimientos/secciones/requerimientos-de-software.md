# Requerimientos de software

## Requerimientos Funcionales (RF)

- **RF-01 Lectura y revisión de credencial:** El sistema debe leer el código de barras de la credencial desde el escáner y revisar que el formato corresponda a una boleta válida de 10 dígitos del alumno.
- **RF-02 Foto de la moto y lectura de placa (OCR):** Al detectar una boleta válida, el sistema debe activar la cámara del carril, tomar una foto de la moto y pasarla por el lector OCR para sacar el texto de la placa y qué tan segura fue la lectura `[0 a 1]`.
- **RF-03 Guardado de cada entrada y salida:** El sistema debe guardar en cada movimiento un identificador único, boleta, placa en formato limpio, fecha y hora exacta, tipo de movimiento (`ENTRADA` o `SALIDA`), ruta de la foto, confianza del OCR y estado del acceso.
- **RF-04 Revisión automática al salir:** Cuando un alumno registre una `SALIDA`, el sistema debe buscar el último movimiento autorizado de esa boleta y revisar dos cosas: (a) que ese movimiento sea una `ENTRADA` abierta y (b) que la placa leída al salir sea exactamente la misma que al entrar.
- **RF-05 Alertas en pantalla y con sonido:** El sistema debe mostrar una alerta llamativa en el monitor de la caseta y reproducir un sonido si pasa cualquiera de estos casos: salida sin entrada previa, placa diferente entre entrada y salida, doble entrada sin haber salido, o confianza del OCR menor al 90%.
- **RF-06 Revisión manual por el policía:** Cuando salte una alerta, el sistema debe mostrarle al policía la foto recién tomada junto con los datos de la entrada previa (si existe), dejarle corregir la placa a mano si el OCR falló y permitirle elegir entre *Autorizar paso* o *Denegar paso* anotando un motivo obligatorio.
- **RF-07 Consulta y corrección por el administrador:** El sistema debe dejar al usuario Administrador buscar movimientos por boleta, placa, fecha o alerta, y corregir registros con error guardando en una bitácora quién hizo el cambio, cuándo y por qué.
- **RF-08 Trabajo sin red y sincronización posterior:** Si se cae la conexión con la base de datos central, el sistema debe guardar los movimientos en una base local SQLite marcados como pendientes y subirlos automáticamente en cuanto regrese la red.

## Requerimientos No Funcionales (RNF)

- **RNF-01 Rapidez de respuesta:** Desde que el alumno pasa su credencial hasta que en pantalla sale *Autorizado* o *En Alerta* no deben pasar más de **2.5 segundos** por moto. Por ahora el programa en Python responde casi al instante; falta medir el tiempo completo cuando se conecten la cámara y el lector OCR reales.
- **RNF-02 Precisión al leer placas (OCR):** Con la cámara y el OCR reales conectados, el sistema debe leer bien al menos el **90%** de las placas con luz normal en la caseta (meta pendiente de probar en campo por falta de cámara física).
- **RNF-03 Disponibilidad en horario escolar:** El sistema debe mantenerse funcionando al menos el **99.5%** del horario de clases (06:30 a 22:00 h, lunes a sábado), sumando operación con red y respaldo local SQLite.
- **RNF-04 Seguridad y permisos:** Acceso con usuario y contraseña según el rol (Policía o Administrador), contraseñas cifradas y fotos resguardadas en local; a futuro, una base física con ranura para la credencial ayudará a evitar fraudes con fotos en el celular.
- **RNF-05 Facilidad de uso en caseta:** El policía debe poder revisar y resolver cualquier alerta en máximo **3 clics** (elegir motivo, corregir placa opcionalmente y presionar *Autorizar* o *Denegar*).
- **RNF-06 Aguante ante fallos de red:** Guardado en SQLite local en menos de **1 segundo** sin perder registros y sincronización posterior. El guardado local y marcado de pendientes ya están probados en el prototipo.

## Restricciones de Diseño y Desarrollo (RX)

- **RX-01 Lenguaje y herramientas:** Python 3.11+ por su soporte directo para SQLite y librerías de visión por computadora y OCR (`OpenCV / EasyOCR`) previstas para la integración con cámara.
- **RX-02 Equipo y presupuesto:** Sin presupuesto real, hoy se dispone de computadora estándar y un **lector de código de barras USB**. La cámara, la base física para credenciales y las plumas de acceso quedan proyectadas a futuro.
