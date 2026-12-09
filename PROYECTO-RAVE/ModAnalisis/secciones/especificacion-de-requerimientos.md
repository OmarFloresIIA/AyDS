# Especificación de requerimientos

## CU-01: Registrar entrada de moto

- **Actores:** Primarios: Alumno, Policía. Secundarios: Lector de Barras, Cámara HD.
- **Requerimientos y HU:** `RF-01`, `RF-02`, `RF-03`, `RF-05`, `RNF-01`, `RNF-02` | Historias: `HU-01`, `HU-02`.
- **Precondiciones:** Sesión activa del policía en caseta; lector de código de barras y cámara conectados.
- **Postcondiciones:** Se guarda un `RegistroAcceso` de tipo `ENTRADA` con boleta, placa, foto y hora, mostrando aviso verde.
- **Flujo principal:**
  1. El alumno pasa su credencial por el lector de código de barras.
  2. El sistema (`include CU-05`) valida el formato de boleta de 10 dígitos.
  3. El sistema (`include CU-06`) solicita foto a la cámara y ejecuta OCR obteniendo `placa` con confianza `>= 0.90`.
  4. El sistema verifica que la boleta no tenga ya una `ENTRADA` abierta (`RN-05`).
  5. Guarda el registro como `AUTORIZADO_AUTO` y muestra *"ENTRADA AUTORIZADA"* en `< 2.5 s`.
- **Flujos alternos:** `2a` código inválido (`PA-06`); `3a` confianza OCR `< 0.90` (`BAJA_CONFIANZA_OCR`, `PA-04`); `4a` doble entrada (`ENTRADA_DUPLICADA`).

## CU-02: Registrar y revisar salida de moto (con extensión a CU-03)

- **Actores:** Primarios: Alumno, Policía. Secundarios: Lector de Barras, Cámara HD.
- **Requerimientos y HU:** `RF-04`, `RF-05`, `RF-06`, `RN-01`, `RN-02`, `RNF-01`, `RNF-05` | Historias: `HU-03`, `HU-04`, `HU-05`.
- **Flujo principal:**
  1. El alumno pasa su credencial por el lector de salida.
  2. El sistema (`include CU-05` y `CU-06`) extrae la `boleta` y lee la `placa` con confianza `>= 0.90`.
  3. Busca el último movimiento autorizado de esa boleta y verifica que sea `ENTRADA` abierta con la misma placa (`RN-01`).
  4. Guarda la `SALIDA` como `AUTORIZADO_AUTO` y muestra en verde las fotos de entrada y salida.
- **Flujos alternos:** `3a` sin entrada abierta (`SALIDA_SIN_ENTRADA`, `PA-03`); `3b` placa distinta (`DISCREPANCIA_PLACA`, `PA-02`) con resolución manual del policía en `<= 3` clics (`CU-03`).
