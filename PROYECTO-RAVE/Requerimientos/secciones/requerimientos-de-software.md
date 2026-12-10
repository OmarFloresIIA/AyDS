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

- **RNF-01 Rapidez de respuesta:** Desde que el alumno pasa su credencial hasta que en pantalla sale *Autorizado* o *En Alerta* no deben pasar más de **2.5 segundos** por moto. Esto se probará midiendo cuánto tarda el sistema con 50 motos pasando una tras otra; por ahora el programa en Python responde casi al instante, pero falta medir el tiempo completo cuando se conecten la cámara y el lector OCR reales.
- **RNF-02 Precisión al leer placas (OCR):** Con la cámara y el OCR reales conectados, el sistema debe leer bien al menos el **90%** de las placas cuando haya luz normal en la caseta. Para comprobarlo se harán pruebas con 100 fotos reales de placas limpias y visibles, lo cual queda pendiente porque no contamos con cámara ni con fotos reales de prueba.
- **RNF-03 Disponibilidad en horario escolar:** El sistema debe estar funcionando al menos el **99.5%** del horario de clases (de 06:30 a 22:00 h, lunes a sábado), lo que equivale a no fallar más de 4.6 minutos al día sumando el trabajo normal con red y el respaldo local en SQLite.
- **RNF-04 Seguridad y permisos:** Para entrar a las pantallas de caseta y administración se debe pedir usuario y contraseña según el rol (Policía o Administrador), guardando las contraseñas cifradas y cuidando las fotos en local según las reglas del IPN; además, a futuro una base física para apoyar la credencial ayudará a evitar fraudes con fotos en el celular. Esto se comprueba verificando que nadie sin sesión o con cuenta de Policía pueda editar registros ni ver contraseñas legibles.
- **RNF-05 Facilidad de uso en caseta:** El policía debe poder revisar y resolver cualquier alerta en máximo **3 clics**, siguiendo pasos sencillos: elegir el motivo, corregir la placa a mano si hace falta y presionar *Autorizar* o *Denegar*.
- **RNF-06 Aguante ante fallos de red:** Si se cae el internet o la conexión con la base central, el sistema debe guardar los datos en SQLite local en menos de **1 segundo** sin perder ningún registro y subirlos solos cuando regrese la red. En el prototipo ya se probó el guardado local y el marcado de pendientes, mientras que la subida a un servidor PostgreSQL real queda para después.

## Restricciones de Diseño y Desarrollo (RX)

- **RX-01 Lenguaje y herramientas:** El sistema se desarrolla en **Python 3.11+** por su soporte directo para SQLite y por las librerías de visión por computadora y OCR (*OpenCV / EasyOCR*) previstas para la integración con cámara.
- **RX-02 Equipo y presupuesto:** Al ser un proyecto sin presupuesto real, hoy solo se dispone de una computadora estándar y un **lector de código de barras USB** para leer la boleta de la credencial. La cámara, la base física para credenciales y las plumas de acceso quedan proyectadas como equipo a incorporar a futuro.
