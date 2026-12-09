# Diccionario de datos

Formato basado en Karl Wiegers y Joy Beatty (*Software Requirements*, Cap. 13):

| Dato | Tipo y Tamaño | Valores / Formato | Qué guarda, reglas y de dónde sale |
| --- | --- | --- | --- |
| `id_registro` | `INTEGER PK` | `1..99999999` (Autoincremental) | Número único de cada entrada o salida. Generado por la BD. |
| `boleta` | `VARCHAR(10)` | `^(\d{10}|PE\d{8}|PP\d{8})$` | Boleta del alumno de ESCOM. No nula. Sale del código de barras (`RF-01`). |
| `placa` | `VARCHAR(10)` | Alfanumérico en mayúsculas sin guiones (ej. `M78KLP`) | Placa de la moto. No nula. Sale del OCR (`RF-02`) o corrección manual (`RF-06`). |
| `tipo_evento` | `VARCHAR(10)` | `'ENTRADA'` \| `'SALIDA'` | Indica si la moto entra o sale (`RF-03`). |
| `fecha_hora` | `TIMESTAMP` | ISO-8601 (`YYYY-MM-DDTHH:MM:SS`) | Fecha y hora exacta del paso. Inmutable (`RN-03`). |
| `confianza_ocr` | `REAL` | `[0.00, 1.00]` | Nivel de seguridad del OCR. Si `< 0.90`, dispara alerta (`RN-04`). |
| `estado` | `VARCHAR(20)` | `'AUTORIZADO_AUTO'`, `'EN_ALERTA'`, `'AUTORIZADO_MANUAL'`, `'DENEGADO_MANUAL'` | Resultado final tras reglas automáticas o decisión del policía. |
| `tipo_alerta` | `VARCHAR(25)` | `'NINGUNA'`, `'BAJA_CONFIANZA_OCR'`, `'SALIDA_SIN_ENTRADA'`, `'DISCREPANCIA_PLACA'`, `'ENTRADA_DUPLICADA'` | Razón exacta por la que saltó una alerta (`RF-05`). |
| `ruta_fotografia` | `VARCHAR(255)` | `capturas/YYYYMMDD/...` | Ruta de la foto `.jpg` guardada como evidencia (`RF-02`). |
| `id_guardia_resolucion` | `VARCHAR(20)` | Opcional (`NULL` si fue automático) | Identificador del policía que resolvió una alerta (`RF-06`, `RN-02`). |
| `motivo_resolucion` | `VARCHAR(200)` | Texto libre o lista de motivos | Motivo anotado por el policía al autorizar o negar. |
| `sincronizado` | `INTEGER 0/1` | `1` (Subido) \| `0` (Pendiente local) | Control del modo sin red (`RNF-06`). |
