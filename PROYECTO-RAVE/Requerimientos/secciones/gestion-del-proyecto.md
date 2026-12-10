# Gestión del proyecto

## Tablero de requerimientos (*Product Backlog*)

Para organizar las entregas del equipo armamos la siguiente lista de pendientes ordenada por importancia (**Product Backlog**). Cada tarea tiene un número de dificultad del **1 al 5** (donde 1 es fácil y claro, y 5 es más pesado o con partes por resolver) y está conectada con los requisitos del sistema:

| ID | Historia de Usuario (*Como... Quiero... Para...*) | Prioridad | Dif. (1–5) | Sprint | Requisitos | Avance / Resp. |
| --- | --- | --- | :---: | --- | --- | --- |
| **HU-01** | **Como** alumno en moto, **quiero** escanear el código de barras de mi credencial al llegar, **para** registrar mi boleta rápido sin tener que dictarla. | Alta (*Must*) | 2 | Sprint 1 | RF-01, RNF-01 | Probado con lector real (Omar F.) |
| **HU-02** | **Como** policía, **quiero** que la cámara tome foto y lea la placa al entrar, **para** guardarla junto con la boleta del alumno sin anotarla a mano. | Alta (*Must*) | 5 | Sprint 2 | RF-02, RF-03, RNF-02 | Diseñado / OCR simulado (Carlos F.) |
| **HU-03** | **Como** policía, **quiero** que al salir una moto el sistema revise que tenga entrada abierta y la misma placa, **para** dejarla pasar rápido y sin riesgo. | Alta (*Must*) | 3 | Sprint 2 | RF-04, RN-01, RNF-01 | Probado con OCR simulado (Said F.) |
| **HU-04** | **Como** policía, **quiero** que suene una alerta y salga un aviso en pantalla si la placa no coincide o no hay entrada, **para** detener la moto antes de que salga. | Alta (*Must*) | 3 | Sprint 3 | RF-05, RN-01, RN-05 | Probado en el programa (Hanna C.) |
| **HU-05** | **Como** policía, **quiero** ver juntas la foto de entrada y la de salida para dejar pasar o frenar la moto en máximo 3 clics si falla la lectura, **para** resolver el problema sin hacer fila. | Alta (*Must*) | 4 | Sprint 3 | RF-06, RN-02, RN-04, RNF-05 | Boceto y flujo listos (Omar F. / Hanna C.) |
| **HU-06** | **Como** policía, **quiero** que el programa siga guardando los datos en la computadora si se cae la red y los suba después, **para** que la caseta nunca se detenga. | Media (*Should*) | 4 | Sprint 4 | RF-08, RNF-03, RNF-06 | Guardado local listo (Carlos F.) |
| **HU-07** | **Como** administrador, **quiero** buscar registros por boleta, placa o fecha y corregir errores anotando por qué, **para** revisar cualquier problema y tener los datos al día. | Media (*Should*) | 2 | Sprint 4 | RF-07, RN-03, RNF-04 | Diseñado en SQLite (Said F.) |
