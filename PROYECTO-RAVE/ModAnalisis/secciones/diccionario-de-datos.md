# Diccionario de datos

Siguiendo el formato de diccionario de datos de Karl Wiegers y Joy Beatty (*Software Requirements*, Cap. 13), se detallan los campos, tipos de dato y reglas de las tablas del Modelo de Dominio:

## Tabla: `Estudiante`

| Clave | Nombre | Tipo | Null | Descripción |
| --- | --- | --- | :---: | --- |
| `PK` | `boleta` | `Varchar(10)` | NO | Boleta única del alumno. |
| — | `nombre` | `Varchar(100)` | NO | Nombre completo del alumno. |

## Tabla: `Moto`

| Clave | Nombre | Tipo | Null | Descripción |
| --- | --- | --- | :---: | --- |
| `PK` | `placa` | `Varchar(10)` | NO | Placa sacada de la foto de la cámara (OCR). |
| `FK` | `boleta` | `Varchar(10)` | NO | Boleta del alumno dueño de la moto. |

## Tabla: `Registro_Acceso`

| Clave | Nombre | Tipo | Null | Descripción |
| --- | --- | --- | :---: | --- |
| `PK` | `Id_registro` | `Int` | NO | Número único del escaneo. |
| `FK` | `boleta` | `Varchar(10)` | NO | Boleta del alumno. |
| `FK` | `placa` | `Varchar(10)` | NO | Placa registrada en ese paso. |
| — | `tipo` | `Varchar(10)` | NO | Solo `ENTRADA` o `SALIDA`. |
| — | `fecha_hora` | `DateTime` | NO | Fecha y hora exacta del escaneo. |
| — | `ruta_foto` | `Varchar(255)` | SI | Ruta donde se guarda la foto de la placa. |

## Tabla: `Alerta`

| Clave | Nombre | Tipo | Null | Descripción |
| --- | --- | --- | :---: | --- |
| `PK` | `Id_alerta` | `Int` | NO | Número único de la alerta. |
| `FK` | `Id_registro` | `Int` | NO | Registro de acceso que generó la alerta. |
| — | `fecha_hora` | `DateTime` | NO | Momento en que saltó la alerta. |
| — | `estado` | `Varchar(10)` | NO | Solo `PENDIENTE` o `ATENDIDA`. |

## Tabla: `Policias`

| Clave | Nombre | Tipo | Null | Descripción |
| --- | --- | --- | :---: | --- |
| `PK` | `Id_policias` | `Int` | NO | Identificador único del policía. |
| — | `nombre` | `Varchar(100)` | NO | Nombre completo del policía en turno. |

## Tabla: `Alerta_Policias`

| Clave | Nombre | Tipo | Null | Descripción |
| --- | --- | --- | :---: | --- |
| `PK` | `Id_alerta_policias` | `Int` | NO | Identificador de la notificación al policía. |
| `FK` | `Id_alerta` | `Int` | NO | Alerta enviada al policía. |
| `FK` | `Id_policias` | `Int` | NO | Policía que recibió la alerta. |
| — | `fecha_policias` | `DateTime` | NO | Fecha y hora en que inició la alerta. |
