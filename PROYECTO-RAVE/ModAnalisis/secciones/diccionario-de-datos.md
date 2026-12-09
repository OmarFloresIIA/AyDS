# Diccionario de datos

Siguiendo el formato de diccionario de datos de Karl Wiegers y Joy Beatty (*Software Requirements*, Cap. 13), se detallan los campos, tipos de dato y reglas de las tablas del Modelo de Dominio:

## Tablas del Modelo de Dominio

### Tabla: `Estudiante`
| Clave | Nombre | Tipo | Null | Descripción |
| --- | --- | --- | --- | --- |
| `PK` | `boleta` | `Varchar(10)` | NO | Boleta única del alumno. |
| --- | `nombre` | `Varchar(100)` | NO | Nombre completo del alumno. |

### Tabla: `Moto`
| Clave | Nombre | Tipo | Null | Descripción |
| --- | --- | --- | --- | --- |
| `PK` | `placa` | `Varchar(10)` | NO | Placa sacada de la foto de la cámara (OCR). |
| `FK` | `boleta` | `Varchar(10)` | NO | Boleta del alumno dueño de la moto. |

### Tabla: `Registro_Acceso`
| Clave | Nombre | Tipo | Null | Descripción |
| --- | --- | --- | --- | --- |
| `PK` | `Id_registro` | `Int` | NO | Número único del escaneo. |
| `FK` | `boleta` | `Varchar(10)` | NO | Boleta del alumno. |
| `FK` | `placa` | `Varchar(10)` | NO | Placa registrada en ese paso. |
| --- | `tipo` | `Varchar(10)` | NO | Solo `ENTRADA` o `SALIDA`. |
| --- | `fecha_hora` | `DateTime` | NO | Fecha y hora exacta del escaneo. |
| --- | `ruta_foto` | `Varchar(255)` | SI | Ruta donde se guarda la foto de la placa. |

### Tabla: `Alerta`
| Clave | Nombre | Tipo | Null | Descripción |
| --- | --- | --- | --- | --- |
| `PK` | `Id_alerta` | `Int` | NO | Número único de la alerta. |
| `FK` | `Id_registro` | `Int` | NO | Registro de acceso que generó la alerta. |
| --- | `fecha_hora` | `DateTime` | NO | Momento en que saltó la alerta. |
| --- | `estado` | `Varchar(10)` | NO | Solo `PENDIENTE` o `ATENDIDA`. |

### Tabla: `Policias`
| Clave | Nombre | Tipo | Null | Descripción |
| --- | --- | --- | --- | --- |
| `PK` | `Id_policias` | `Int` | NO | Identificador único del policía. |
| --- | `nombre` | `Varchar(100)` | NO | Nombre completo del policía en turno. |

### Tabla: `Alerta_Policias`
| Clave | Nombre | Tipo | Null | Descripción |
| --- | --- | --- | --- | --- |
| `PK` | `Id_alerta_policias` | `Int` | NO | Identificador de la notificación al policía. |
| `FK` | `Id_alerta` | `Int` | NO | Alerta enviada al policía. |
| `FK` | `Id_policias` | `Int` | NO | Policía que recibió la alerta. |
| --- | `fecha_policias` | `DateTime` | NO | Fecha y hora en que inició la alerta. |

## Campos usados en el prototipo (`registros_acceso` en SQLite)

| Dato | Tipo y Tamaño | Valores / Formato | Qué guarda, reglas y de dónde sale |
| --- | --- | --- | --- |
| `id_registro` | `INTEGER PK` | `1..99999999` (Autoincremental) | Número único de cada entrada o salida. Generado por la BD. |
| `boleta` | `VARCHAR(10)` | `^(\d{10}|PE\d{8}|PP\d{8})$` | Boleta del alumno de ESCOM. No nula. Sale del código de barras (`RF-01`). |
| `placa` | `VARCHAR(10)` | Letras mayúsculas y números sin guiones (ej. `M78KLP`) | Placa de la moto. No nula. Sale del OCR (`RF-02`) o corrección a mano (`RF-06`). |
| `tipo_evento` | `VARCHAR(10)` | `'ENTRADA'` \| `'SALIDA'` | Indica si la moto entra o sale (`RF-03`). |
| `caseta` | `TEXT` | `'entradaJDB'` \| `'entradaV'` | Entrada por donde pasó la moto. |
| `fecha_hora` | `TEXT` | ISO-8601 (`YYYY-MM-DDTHH:MM:SS`) | Fecha y hora exacta del paso. No se puede editar (`RN-03`). |
| `confianza_ocr` | `REAL` | `[0.00, 1.00]` | Nivel de seguridad del OCR. Si `< 0.90`, lanza alerta (`RN-04`). |
| `estado` | `VARCHAR(20)` | `'AUTORIZADO_AUTO'`, `'EN_ALERTA'`, `'AUTORIZADO_MANUAL'`, `'DENEGADO_MANUAL'` | Resultado final tras las reglas automáticas o la decisión del policía. |
| `tipo_alerta` | `VARCHAR(25)` | `'NINGUNA'`, `'BAJA_CONFIANZA_OCR'`, `'SALIDA_SIN_ENTRADA'`, `'DISCREPANCIA_PLACA'`, `'ENTRADA_DUPLICADA'` | Razón exacta por la que saltó una alerta (`RF-05`). |
| `ruta_fotografia` | `VARCHAR(255)` | `capturas/YYYYMMDD/...` | Ruta de la foto `.jpg` guardada como evidencia (`RF-02`). |
| `id_guardia_resolucion` | `VARCHAR(20)` | Opcional (`NULL` si fue automático) | Identificador del policía que atendió una alerta (`RF-06`, `RN-02`). |
| `motivo_resolucion` | `VARCHAR(200)` | Texto libre o lista de motivos | Motivo anotado por el policía al autorizar o negar. |
| `sincronizado` | `INTEGER 0/1` | `1` (Subido) \| `0` (Pendiente local) | Control del modo sin red (`RNF-06`). |
