# Definición del estilo arquitectónico

## Estilo arquitectónico seleccionado

Tomando como base el Capítulo 6 de Bruegge y Dutoit, elegimos una **Arquitectura en capas (*Layered Architecture*)** organizada en cinco paquetes, con una capa de **Dominio** compartida y un esquema **cliente/servidor** pensado únicamente para sincronizar con el servidor central a futuro.

| Estilo evaluado | Ventajas y límites para RAVE | Decisión |
| --- | --- | --- |
| **Capas (*Layered*)** | Separa pantallas, reglas, servicios y datos; permite cambiar una parte sin romper las demás y probar sin cámara real (`RNF-01`, `RNF-06`). | **Elegido (principal)** |
| **Cliente/servidor (2 niveles)** | Sirve para subir los registros a un servidor PostgreSQL central en ESCOM, pero hoy no contamos con servidor ni red fija. | **Elegido (solo sincronización futura)** |
| **MVC** | Pensado para apps con muchas vistas web; RAVE solo usa la ventana de alerta del policía y la consulta en terminal del administrador. | Absorbido por Presentación |
| **Tubería y filtros (*Pipe and Filter*)** | Encaja con los pasos del OCR (grises → bordes → recorte → texto), pero no con reglas que consultan historial. | Solo dentro del módulo OCR |
| **Microservicios / eventos** | Demasiada infraestructura para un proyecto escolar de cuatro alumnos sin presupuesto. | Descartado |

![Diagrama del Estilo Arquitectónico de RAVE](../images/estilo-arquitectonico.jpeg)

## Qué hace cada capa

- **Presentación:** ventana emergente oscura de alertas para que el policía decida en máximo 3 clics (`alerta_ui.py`, `RNF-05`) y consulta en terminal para el administrador (`consultar_bd.py`).
- **Control:** `ControladorAccesoRAVE` coordina entradas, salidas y alertas en `entradaJDB` y `entradaV` aplicando `RN-01` a `RN-05`; `ServicioValidacionCredencial` revisa el formato de la boleta (`RF-01`).
- **Servicios:** lectura de placas detrás de `IReconocedorOCR` (hoy usa `SimuladorOCRFijo`; a futuro se conecta `OpenCV / EasyOCR` sin tocar el controlador).
- **Datos:** `RepositorioHibridoSQLite` guarda en SQLite local y marca pendientes para sincronizar a futuro (`RNF-06`).
- **Dominio:** clases y estados compartidos (`RegistroAcceso`, `ResultadoOCR`, `TipoEvento`, `EstadoMovimiento`, `TipoAlerta`).

## Justificación del estilo arquitectónico

- **Fácil de actualizar:** cambiar el simulador por el OCR real solo modifica la capa de Servicios.
- **Fácil de probar:** las 7 pruebas (`PA-01` a `PA-07`) corren sin cámara real.
- **Rapidez:** corre en un solo proceso local de Python sin llamadas de red obligatorias (`RNF-01`).
- **Trabajo sin red y bajo costo:** respaldo local en SQLite en una computadora normal con lector de código de barras (`RNF-06`, `RX-02`).
