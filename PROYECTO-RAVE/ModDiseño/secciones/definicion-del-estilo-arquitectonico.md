# Definición del estilo arquitectónico

## Estilo arquitectónico seleccionado

**Arquitectura en 4 Capas con respaldo local (*Layered Architecture + Offline-First Repository Pattern*)**, basada en Bruegge y Dutoit y el Nivel 2 del Modelo C4:

1. **Capa de Presentación (Boundary / UI):** `VistaMonitorCasetaUI`, `VistaPanelAdminUI`.
2. **Capa de Control y Lógica de Aplicación:** `ControladorAccesoRAVE`, `ServicioValidacionCredencial`, `GestorAlertas`.
3. **Capa de Servicios y Adaptadores:** `AdaptadorLectorBarras (USB HID)`, `IReconocedorOCR` (`SimuladorOCRFijo` hoy / `OpenCV + EasyOCR` a futuro).
4. **Capa de Datos Híbrida y Entidades:** `RepositorioHibridoSQLite (Local)` y `ClienteSincronizacionPostgreSQL` (proyectado a futuro).

## Justificación del estilo arquitectónico

- **Separación clara de tareas (ECB):** Permite conectar un motor OCR real mediante `IReconocedorOCR` sin modificar la lógica central.
- **Procesamiento local en caseta (*Edge Computing*):** Evita transmitir video por la red escolar para cumplir `< 2.5 s` (`RNF-01`).
- **Tolerancia a fallos (`RNF-06`):** Respaldo local inmediato en SQLite si se pierde la red.
