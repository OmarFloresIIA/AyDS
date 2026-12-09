# Definición de actores

| Actor | Tipo | Qué hace con el sistema RAVE |
| --- | --- | --- |
| **Alumno** | Humano / Actor Primario | Pasa su credencial por el lector de código de barras y coloca su moto frente a la cámara para registrar su entrada o salida. |
| **Policía** | Humano / Actor Primario | Vigila la pantalla de la caseta, atiende las alertas con sonido y aviso visual, revisa la foto de la moto y autoriza o niega el paso a mano. |
| **Administrador** | Humano / Actor Primario | Entra al panel administrativo para buscar el historial de accesos y corregir registros cuando haya un error justificado. |
| **Lector de código de barras** | Equipo externo / Actor Secundario | Lee el código de barras de la credencial del alumno y manda el texto con la boleta a RAVE. |
| **Cámara de acceso** | Equipo externo / Actor Secundario | Toma la foto de la moto en el carril cuando RAVE se lo pide y le entrega la imagen para leer la placa. |

> *Nota de alcance técnico:* Tanto el lector OCR de placas como la base de datos forman parte de los **componentes internos** de RAVE, porque los controla directamente el programa desarrollado por el equipo.
