# Reglas del negocio

Siguiendo el formato de reglas de negocio de Scott Ambler:

| ID | Nombre y Tipo | Regla y Motivo | Fuente / Responsable | RF/RNF ligados |
| --- | --- | --- | --- | --- |
| **RN-01** | Coincidencia obligatoria al salir *(Restricción de integridad)* | **Regla:** Para dejar salir una moto en automático, la boleta debe tener una `ENTRADA` abierta y la placa leída al salir debe ser idéntica a la de entrada.<br>**Motivo:** Evitar que alguien saque una moto usando otra credencial. | Normas de vigilancia ESCOM-IPN | RF-03, RF-04, RF-05 |
| **RN-02** | Atención obligatoria de alertas *(Regla operativa)* | **Regla:** Ninguna moto que haya quedado `EN_ALERTA` puede salir hasta que el policía en turno registre su decisión (`AUTORIZADO_MANUAL` o `DENEGADO_MANUAL`) y anote el motivo.<br>**Motivo:** Dejar rastro de quién autorizó cada caso especial. | Vigilancia ESCOM | RF-05, RF-06, RNF-05 |
| **RN-03** | Fecha y hora fijas *(Regla de auditoría)* | **Regla:** Cada entrada, salida o decisión manual debe guardarse con la fecha y hora automática del sistema (formato ISO-8601), sin que el policía pueda modificarla.<br>**Motivo:** Asegurar que la bitácora sea confiable si ocurre un incidente. | Subdirección Administrativa ESCOM | RF-03, RF-07, RNF-04 |
| **RN-04** | Confianza mínima del OCR *(Regla de inferencia)* | **Regla:** Si el OCR devuelve una confianza menor a `0.90` (90%) o no lee nada, el sistema no acepta la placa en automático y manda el caso al policía para revisión manual.<br>**Motivo:** Evitar errores por placas sucias, dobladas o con poca luz. | Equipo de Ingeniería RAVE / Seguridad | RF-02, RF-05, RF-06, RNF-02 |
| **RN-05** | No permitir dos entradas seguidas *(Restricción de estado)* | **Regla:** Una misma boleta no puede registrar dos `ENTRADA` seguidas sin una `SALIDA` en medio, salvo que el policía lo autorice a mano con motivo.<br>**Motivo:** Evitar que presten una sola credencial para meter varias motos. | Vigilancia ESCOM | RF-03, RF-05, RF-06 |
