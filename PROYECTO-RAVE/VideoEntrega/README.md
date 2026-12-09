# Video de Entrega — Proyecto RAVE

Espacio reservado para el video demostrativo del sistema **RAVE** (`5 ± 2` minutos).

## Guion de demostración

1. **Minuto 0:00–1:00 (Problema, Estado Real y Arquitectura):** Presentación del equipo 4BV1, problema en las entradas de ESCOM (`entradaJDB` y `entradaV`), aclaración de lo que ya corre (lector de código de barras con *Barcode to PC* + prototipo Python/SQLite + ventana local de alertas) y mejoras a futuro (cámara OCR real, base física anti-fraude para credenciales y pluma de acceso).
2. **Minuto 1:00–2:30 (Pruebas una por una y consulta en terminal — `PA-01` a `PA-07`):** Ejecución paso a paso con `ejecutar_prueba.py`, mostrando que los pasos normales solo confirman en terminal y las alertas (`PA-02`, `PA-03`, `PA-04`) abren la ventana oscura del policía (`alerta_ui.py`), verificando todo en SQLite con `consultar_bd.py` como Administrador.
3. **Minuto 2:30–4:15 (Prueba en vivo con credencial real y *Barcode to PC*):** Escaneo real de credencial mediante `RUN` (`procesar_escaneo.py`) registrando `ENTRADA` en `entradaJDB`, verificación con `consultar_bd.py` y ejecución de `esperar_alerta_vivo.py` para escanear de nuevo por `entradaV` con placa distinta (`X99ZZZ`), resolviendo la alerta en vivo en 3 clics.
4. **Minuto 4:15–5:00 (Cierre y mejoras futuras):** Confirmación final en `consultar_bd.py` y resumen de mejoras futuras (cámara OCR, ranura física para credenciales y pluma automática).

---
[⬅️ Volver al README principal](../README.md)
