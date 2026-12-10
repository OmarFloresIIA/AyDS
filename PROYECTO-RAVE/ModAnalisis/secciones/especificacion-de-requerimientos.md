# Especificación de requerimientos

Siguiendo los elementos vistos en el curso (casos de uso detallados, historias de usuario, pruebas de aceptación, bocetos de pantalla y datos), detallamos los dos casos de uso centrales de RAVE:

## CU-01: Registrar entrada de moto

- **Actores:** **Primarios:** Alumno, Policía. **Secundarios:** Lector de Barras, Cámara HD.
- **Requerimientos y HU:** `RF-01`, `RF-02`, `RF-03`, `RF-05`, `RNF-01`, `RNF-02` | **Historias:** `HU-01`, `HU-02`.
- **Precondiciones:** 1. Un Policía ya inició sesión en la computadora de la caseta. 2. El lector de código de barras y la cámara HD están encendidos y conectados.
- **Postcondiciones (Éxito):** Se guarda un nuevo `RegistroAcceso` de tipo `ENTRADA` con boleta, placa, foto y hora, y se muestra un aviso verde de paso en pantalla.
- **Flujo Principal (*Camino Feliz*):**
  1. **[Alumno]** Pasa su credencial por el lector de código de barras en el carril de entrada.
  2. **[CU-05]** Lee el código de barras y revisa que tenga el formato de una boleta de 10 dígitos (`boleta`).
  3. **[CU-06]** Pide una foto a la cámara HD y corre el OCR para sacar la placa (`placa`) con confianza `>= 0.90`.
  4. **[Sistema]** Revisa en la base de datos que esa boleta no tenga ya una `ENTRADA` abierta sin salida (`RN-05`).
  5. **[Sistema]** Guarda el registro como `ENTRADA` y `AUTORIZADO_AUTO`, y muestra el aviso verde *"ENTRADA AUTORIZADA"* en menos de 2.5 segundos.
- **Flujos Alternos y Errores:**
  - **2a. Código ilegible o formato incorrecto:** El sistema avisa *"Credencial no reconocida, intente de nuevo"* y pide volver a pasarla (`PA-06`).
  - **3a. [CU-07] Confianza OCR `< 0.90` o sin placa (`RN-04`):** El sistema guarda el registro como `EN_ALERTA` (`BAJA_CONFIANZA_OCR`), lanza alerta con sonido y aviso en pantalla y llama a `CU-03` para que revise el policía (`PA-04`).
  - **4a. [CU-07] Doble entrada sin salida previa (`RN-05`):** El sistema marca `ENTRADA_DUPLICADA` y pide revisión del policía (`CU-03`).
- **Pruebas de Aceptación:**
  - **PA-01 (Caso normal):** *Dado* un alumno con boleta `2023630145` sin entrada abierta y moto con placa `M78-KLP` (confianza OCR `0.96`), *Cuando* escanea su credencial al entrar, *Entonces* RAVE guarda `AUTORIZADO_AUTO` con placa `M78KLP` en `< 2.5 s`.
  - **PA-04 (Baja confianza OCR):** *Dada* una placa con lodo y confianza OCR `0.72`, *Cuando* entra la moto, *Entonces* RAVE activa `EN_ALERTA` (`BAJA_CONFIANZA_OCR`) y abre la ventana para que decida el policía.

## CU-02: Registrar y revisar salida de moto (con extensión a CU-03)

- **Actores:** **Primarios:** Alumno, Policía. **Secundarios:** Lector de Barras, Cámara HD.
- **Requerimientos y HU:** `RF-04`, `RF-05`, `RF-06`, `RN-01`, `RN-02`, `RNF-01`, `RNF-05` | **Historias:** `HU-03`, `HU-04`, `HU-05`.
- **Precondiciones:** La computadora de la caseta está activa vigilando el carril de salida.
- **Postcondiciones (Éxito):** Se guarda la `SALIDA` revisada contra la entrada previa (o cerrada a mano por el policía con motivo), terminando la estancia de la moto.
- **Flujo Principal (*Camino Feliz*):**
  1. **[Alumno]** Pasa su credencial por el lector de código de barras de salida.
  2. **[CU-05 y CU-06]** Lee la `boleta` y saca por OCR la placa (`placa`) de la moto con confianza `>= 0.90`.
  3. **[Sistema]** Busca el último paso autorizado de esa `boleta` y revisa que sea una `ENTRADA` abierta y que la placa sea exactamente la misma (`RN-01`).
  4. **[Sistema]** Guarda el movimiento como `SALIDA` en estado `AUTORIZADO_AUTO` y muestra en verde las fotos de entrada y salida (*"SALIDA VALIDADA — COINCIDENCIA EXACTA"*).
- **Flujos Alternos y Errores:**
  - **3a. [CU-07 y CU-03] No hay entrada abierta (`SALIDA_SIN_ENTRADA`):** El sistema lanza alerta roja con sonido, muestra *"ALERTA: Boleta sin entrada abierta"* y abre el panel para el policía (`PA-03`).
  - **3b. [CU-07 y CU-03] La placa al salir NO coincide (`DISCREPANCIA_PLACA`):** El sistema lanza una alerta roja con sonido, pone lado a lado la placa de entrada y la de salida, y pide decisión del policía en `<= 3` clics (`PA-02`).
- **Pruebas de Aceptación:**
  - **PA-02 (Placa distinta):** *Dado* que la boleta `2023630145` entró con placa `M78KLP`, *Cuando* intenta salir con una moto de placa `X99ZZZ`, *Entonces* RAVE detiene el paso automático, marca `DISCREPANCIA_PLACA` y pide decisión del policía.
  - **PA-03 (Salida sin entrada):** *Dado* que la boleta `2022630999` no tiene entrada hoy, *Cuando* pasa su credencial para salir, *Entonces* RAVE lanza la alerta `SALIDA_SIN_ENTRADA`.

## Bocetos de pantalla (*Mock-ups* de la caseta para `CU-01`, `CU-02` y `CU-03`)

### Pantalla principal de alerta en caseta
![Pantalla principal de alerta en caseta](../images/mockup-caseta.jpg)

### Pantalla de detalles del movimiento
![Pantalla de detalles del movimiento](../images/mockup-detalles.jpg)
