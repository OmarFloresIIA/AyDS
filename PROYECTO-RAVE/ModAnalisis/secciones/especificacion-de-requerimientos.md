# Especificación de requerimientos

## CU-01: Registrar entrada de moto

- **Actores:** Primarios: Alumno, Policía. Secundarios: Lector de Barras, Cámara HD.
- **Requerimientos y HU:** `RF-01`, `RF-02`, `RF-03`, `RF-05`, `RNF-01`, `RNF-02` | Historias: `HU-01`, `HU-02`.
- **Precondiciones:** Un Policía ya inició sesión en la computadora de la caseta; el lector de código de barras y la cámara HD están encendidos y conectados.
- **Postcondiciones:** Se guarda un nuevo `RegistroAcceso` de tipo `ENTRADA` con boleta, placa, foto y hora, y se muestra un aviso verde en pantalla.
- **Flujo principal (*Camino Feliz*):**
  1. El alumno pasa su credencial por el lector de código de barras en el carril de entrada.
  2. El sistema (`include CU-05`) lee el código de barras y revisa que tenga el formato de una boleta de 10 dígitos (`boleta`).
  3. El sistema (`include CU-06`) pide una foto a la cámara HD y corre el OCR para sacar la placa (`placa`) con confianza `>= 0.90`.
  4. El sistema revisa en la base de datos que esa boleta no tenga ya una `ENTRADA` abierta sin salida (`RN-05`).
  5. Guarda el registro como `ENTRADA` y `AUTORIZADO_AUTO`, y muestra el aviso verde *"ENTRADA AUTORIZADA"* en menos de 2.5 segundos.
- **Flujos alternos y errores:** `2a` código ilegible o con formato incorrecto (`PA-06`); `3a` confianza OCR `< 0.90` o sin placa (`BAJA_CONFIANZA_OCR`, `PA-04`); `4a` doble entrada sin salida previa (`ENTRADA_DUPLICADA`, `CU-03`).

## CU-02: Registrar y revisar salida de moto (con extensión a CU-03)

- **Actores:** Primarios: Alumno, Policía. Secundarios: Lector de Barras, Cámara HD.
- **Requerimientos y HU:** `RF-04`, `RF-05`, `RF-06`, `RN-01`, `RN-02`, `RNF-01`, `RNF-05` | Historias: `HU-03`, `HU-04`, `HU-05`.
- **Precondiciones:** La computadora de la caseta está activa vigilando el carril de salida.
- **Postcondiciones:** Se guarda la `SALIDA` revisada contra la entrada previa (o cerrada a mano por el policía con motivo), terminando la estancia de la moto.
- **Flujo principal (*Camino Feliz*):**
  1. El alumno pasa su credencial por el lector de código de barras de salida.
  2. El sistema (`include CU-05` y `CU-06`) lee la `boleta` y saca por OCR la `placa` de la moto con confianza `>= 0.90`.
  3. Busca el último paso autorizado de esa `boleta` y revisa que sea una `ENTRADA` abierta y que la placa sea exactamente la misma (`RN-01`).
  4. Guarda el paso como `SALIDA` en estado `AUTORIZADO_AUTO` y muestra en verde las fotos de entrada y salida (*"SALIDA VALIDADA — COINCIDENCIA EXACTA"*).
- **Flujos alternos y errores:** `3a` no hay entrada abierta (`SALIDA_SIN_ENTRADA`, `PA-03`); `3b` la placa al salir no coincide (`DISCREPANCIA_PLACA`, `PA-02`), lanzando alerta roja con sonido para que el policía decida en `<= 3` clics (`CU-03`).
