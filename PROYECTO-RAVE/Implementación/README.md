# 5. Implementación y Pruebas — Proyecto RAVE

**Eq RAVE — Registro de Acceso Vehicular Escolar**  
**Documento:** Prototipo de Implementación y Pruebas (Python 3.11 + SQLite + Tkinter)

### Historial de revisiones

| Fecha | Versión | Descripción | Autor(es) |
| --- | :---: | --- | --- |
| 23/10/2026 | 1.0 | Primera versión del núcleo de dominio y pruebas unitarias básicas (`PA-01` a `PA-06`) con OCR simulado. | Flores Olivares Omar |
| 10/12/2026 | 2.0 | Versión final con soporte multi-entrada (`entradaJDB` y `entradaV`), prueba `PA-07`, ventana emergente oscura de alertas (`alerta_ui.py`), consultas en terminal y conexión con *Barcode to PC* (`RUN`). | Flores Olivares Omar |

## Estructura

```text
Implementación/
├── src/
│   └── rave_core.py          # Clases, lectura de boleta, soporte entradaJDB/entradaV, reglas RN-01..RN-05 y SQLite
├── tests/
│   └── test_rave.py          # 7 pruebas automáticas (PA-01 a PA-07) usando SimuladorOCRFijo
├── alerta_ui.py              # Ventana emergente oscura para el Policía (solo se abre cuando hay alerta)
├── cargar_datos_prueba.py    # Carga/reinicia 20 datos de prueba (19 normales = 95%, 1 alerta = 5%)
├── consultar_bd.py           # Consulta en terminal para el Administrador (tabla, alertas y filtros)
├── ejecutar_prueba.py        # Corre las pruebas PA-01 a PA-07 una por una guardando en SQLite
├── procesar_escaneo.py       # Script para el componente RUN de Barcode to PC
└── esperar_alerta_vivo.py    # Espera un escaneo en vivo con placa distinta por entradaV para disparar la alerta
```

## Comandos de prueba (desde `Implementación/`)

### 1. Correr la suite completa de pruebas automáticas
```powershell
python -m unittest discover -s tests -v
```

### 2. Reiniciar la base de datos de prueba (20 registros: 95% normales, 5% alerta)
```powershell
python cargar_datos_prueba.py
```

### 3. Correr pruebas una por una (guardando en SQLite y abriendo la ventana en alertas)
```powershell
python ejecutar_prueba.py PA-01   # Entrada y salida normal en entradaJDB
python ejecutar_prueba.py PA-02   # Discrepancia de placa (abre ventana del Policía)
python ejecutar_prueba.py PA-03   # Salida sin entrada previa (abre ventana del Policía)
python ejecutar_prueba.py PA-04   # Baja confianza OCR < 90% (abre ventana del Policía)
python ejecutar_prueba.py PA-05   # Guardado local offline y sincronización
python ejecutar_prueba.py PA-06   # Rechazo de código de barras dañado
python ejecutar_prueba.py PA-07   # Entrada por entradaJDB y salida por entradaV
```

### 4. Consultar registros en terminal (rol Administrador)
```powershell
python consultar_bd.py
python consultar_bd.py --alertas
python consultar_bd.py --entrada entradaJDB
python consultar_bd.py --entrada entradaV
python consultar_bd.py --boleta 2021630890
```

### 5. Prueba en vivo con *Barcode to PC* (componente `RUN`)
Configura una sola vez en **Barcode to PC → RUN** (con tiempo de espera `60000` ms):
```text
python "C:\Users\omarf\Desktop\ADS\PROYECTO-RAVE\Implementación\procesar_escaneo.py" {{ barcode }}
```
- **Primer escaneo:** registra automáticamente tu `ENTRADA` en `entradaJDB` sin abrir ventana.
- **Segundo escaneo con placa diferente:** ejecuta `python esperar_alerta_vivo.py` en la terminal y vuelve a escanear; se registra la salida por `entradaV` con placa distinta (`X99ZZZ`) y se despliega la ventana oscura del Policía para resolver en máximo 3 clics.

> **Nota:** Como todavía no tenemos cámaras OCR reales ni presupuesto para equipo de visión, estas pruebas usan `SimuladorOCRFijo` sobre la interfaz `IReconocedorOCR`.

---
[⬅️ Volver al README principal](../README.md)
