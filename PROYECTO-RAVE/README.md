<p align="center">
  <img src=".github/assets/ipn_logo.png" alt="Escudo Instituto Politécnico Nacional (IPN)" height="95" />
  &nbsp;&nbsp;&nbsp;&nbsp;
  <img src=".github/assets/escudo_ESCOM.png" alt="Escudo Escuela Superior de Cómputo (ESCOM)" height="95" />
</p>

# RAVE — Registro de Acceso Vehicular Escolar

**INSTITUTO POLITÉCNICO NACIONAL · ESCOM**  
Análisis y Diseño de Sistemas · Grupo **4BV1** · Ingeniería en Inteligencia Artificial

Sistema para controlar la entrada y salida de motos de alumnos en las entradas de ESCOM-IPN (`entradaJDB` en Av. Juan de Dios Bátiz y `entradaV` en Av. Venus) mediante lectura del código de barras de la credencial, lectura de placas en foto (OCR), alertas visuales/sonoras para el policía y guardado local en SQLite.

**Equipo:** Camacho Garcia Hanna Yazmin · Flores González Carlos Enrique · Flores Olivares Omar · Said Franco

---

## Estructura del Proyecto (`PROYECTO-RAVE`)

```text
PROYECTO-RAVE/
├── RAVE_Documento_Completo.pdf  # Documento completo del proyecto (generado desde LaTeX)
├── PlantillaLaTeX/              # Código fuente en LaTeX (PlantillaAyDS.tex) y diagramas originales
├── Requerimientos/              # Módulo 2: Requerimientos, actores, reglas y Product Backlog
├── ModAnalisis/                 # Módulo 3: Ambiente, contexto, CRC, Dominio, comportamiento, algoritmos e IU
├── ModDiseño/                   # Módulo 4: Estilo arquitectónico, objetos, robustez, dinámico, clases, componentes y despliegue
├── Implementación/              # Código en Python + SQLite, ventana de alerta, pruebas y scripts de demo
└── VideoEntrega/                # Carpeta reservada para el video de entrega final y su guion
```

### Accesos directos por carpeta

| Entregable | Contenido | Acceso |
| --- | --- | --- |
| **Documento completo (PDF / LaTeX)** | Documento completo compilado en PDF + código fuente `.tex` | [Ver / Descargar PDF](RAVE_Documento_Completo.pdf) · [Fuente LaTeX](PlantillaLaTeX/PlantillaAyDS.tex) |
| **Requerimientos** | Visión, RF/RNF/RX, stakeholders, actores, reglas y Backlog | [Requerimientos/](Requerimientos/README.md) |
| **Modelo de Análisis** | Ambiente, contexto, DCU, CRC, Dominio, Diccionario, comportamiento y algoritmos | [ModAnalisis/](ModAnalisis/README.md) |
| **Modelo de Diseño** | Estilo arquitectónico, objetos, robustez, dinámico, clases, componentes y despliegue | [ModDiseño/](ModDiseño/README.md) |
| **Implementación** | Núcleo en Python (`src/rave_core.py`), 7 pruebas (`tests/test_rave.py`), ventana de alerta y comandos de prueba | [Implementación/](Implementación/README.md) |
| **Video de Entrega** | Espacio reservado para el video demostrativo del sistema y guion | [VideoEntrega/](VideoEntrega/README.md) |

---

## Documento completo

Consulta o descarga el documento compilado del proyecto en **[RAVE_Documento_Completo.pdf](RAVE_Documento_Completo.pdf)** (generado a partir de **[PlantillaLaTeX/PlantillaAyDS.tex](PlantillaLaTeX/PlantillaAyDS.tex)**).

### Documentación interactiva por contenido

Despliega el módulo que te interese para abrir **únicamente la sección seleccionada**:

<details>
<summary><strong>1. Planeación</strong> — Propuesta, alcance, objetivos, metodología, arquitectura inicial y cronograma</summary>

### Propuesta

En ESCOM, la entrada y salida de motos de los alumnos se controla con anotaciones a mano en libretas de vigilancia, lo que genera filas en cambios de turno (13:30 h y 15:00 h), falta de revisión automática al salir y bitácoras difíciles de consultar.

Para resolverlo proponemos **RAVE (Registro de Acceso Vehicular Escolar)**:
- **Entrada:** El alumno pasa su credencial por un lector de código de barras para leer su boleta mientras la cámara toma foto de la moto y el OCR extrae la placa; RAVE guarda boleta, placa, entrada (`entradaJDB` o `entradaV`), foto y hora.
- **Salida:** El alumno vuelve a escanear su credencial y se revisa que tenga una entrada abierta y que la placa sea la misma.
- **Excepciones:** Si no hay entrada previa, la placa no coincide o la confianza del OCR es menor al 90%, RAVE lanza una alerta con sonido y abre una ventana de aviso para que el policía revise la foto y autorice o niegue el paso en máximo 3 clics.

> **Estado actual y mejoras a futuro:** Hoy contamos con un **lector de código de barras** (usado con *Barcode to PC* para leer la boleta de la credencial física) y un prototipo en Python + SQLite con OCR simulado (`SimuladorOCRFijo`), ya que no hubo inversión en cámaras físicas. A futuro se contempla integrar cámara HD + OCR real, una **base física con ranura** para credenciales físicas (evitando fraudes con fotos en teléfono) y **plumas de acceso** automáticas.

### Objetivo general

Hacer un sistema para registrar y controlar la entrada y salida de motos en ESCOM usando el código de barras de la credencial y la lectura de placas en foto (OCR), con el fin de mejorar la seguridad en la escuela, hacer más rápido el paso en la caseta y evitar los problemas de anotar todo a mano.

### Objetivos específicos

1. Registrar cada entrada y salida con su foto, nivel de confianza, fecha y hora, leyendo la boleta desde el código de barras de la credencial y la placa mediante lectura en foto (OCR).
2. Revisar de forma automática cada salida comprobando que la boleta tenga una entrada abierta y que la placa coincida exactamente con la registrada al entrar.
3. Generar alertas en pantalla y con sonido ante problemas (placa distinta, salida sin entrada o baja confianza del OCR), dándole al policía una vista rápida para autorizar o negar el paso a mano y anotar el motivo.
4. Ofrecer al administrador un panel con control de permisos para consultar el historial de accesos e incidencias y corregir registros cuando sea necesario.

### Metodología

- **Marco de trabajo:** Scrum + prácticas de Programación Extrema (XP), organizado en **4 Sprints de 2 semanas** (del 19 de octubre al 11 de diciembre de 2026).
- **Roles:** Product Owner (Omar Flores), Scrum Master (Hanna Camacho) y Developers (todo el equipo).

### Arquitectura del proyecto

![Vista inicial de los bloques principales de RAVE](.github/assets/arquitectura.jpeg)

### Cronograma (octubre – diciembre 2026)

| Sprint | Etapa | Periodo | Responsables |
| --- | --- | --- | --- |
| **Sprint 1** | Planeación y Requerimientos (10%) | 19 al 30 de oct | Omar Flores (PO), Hanna Camacho (SM) y Equipo |
| **Sprint 2** | Modelo de Análisis (10%) | 2 al 13 de nov | Carlos Flores, Said Franco y Equipo |
| **Sprint 3** | Modelo de Diseño (20%) | 16 al 27 de nov | Todo el Equipo |
| **Sprint 4** | Implementación, Pruebas y Entrega (20%) | 30 de nov al 11 de dic | Todo el Equipo |

</details>

<details>
<summary><strong>2. Requerimientos</strong> — Historial de revisiones, visión, RF/RNF/RX, stakeholders, actores, reglas de negocio y Product Backlog</summary>

> **[Abrir todo el módulo 2. Requerimientos](Requerimientos/README.md)**

- [Historial de revisiones](Requerimientos/secciones/historial-de-revisiones.md)
- [Visión del producto](Requerimientos/secciones/vision-del-producto.md)
- [Requerimientos de software](Requerimientos/secciones/requerimientos-de-software.md)
  - [Requerimientos Funcionales (RF)](Requerimientos/secciones/requerimientos-de-software.md#requerimientos-funcionales-rf)
  - [Requerimientos No Funcionales (RNF)](Requerimientos/secciones/requerimientos-de-software.md#requerimientos-no-funcionales-rnf)
  - [Restricciones de Diseño y Desarrollo (RX)](Requerimientos/secciones/requerimientos-de-software.md#restricciones-de-diseño-y-desarrollo-rx)
- [Definición de Stakeholders](Requerimientos/secciones/definicion-de-stakeholders.md)
- [Definición de actores](Requerimientos/secciones/definicion-de-actores.md)
- [Reglas del negocio](Requerimientos/secciones/reglas-del-negocio.md)
- [Gestión del proyecto](Requerimientos/secciones/gestion-del-proyecto.md)
  - [Tablero de requerimientos (*Product Backlog*)](Requerimientos/secciones/gestion-del-proyecto.md#tablero-de-requerimientos-product-backlog)

</details>

<details>
<summary><strong>3. Modelo de Análisis</strong> — Ambiente, contexto, casos de uso, CRC, Dominio, Diccionario de datos, especificación, comportamiento, algoritmos e IU</summary>

> **[Abrir todo el módulo 3. Modelo de Análisis](ModAnalisis/README.md)**

- [Modelo de ambiente](ModAnalisis/secciones/modelo-de-ambiente.md)
- [Modelo de contexto](ModAnalisis/secciones/modelo-de-contexto.md)
- [Características de alto nivel del sistema (DCU)](ModAnalisis/secciones/caracteristicas-de-alto-nivel-del-sistema.md)
- [Modelo CRC](ModAnalisis/secciones/modelo-crc.md)
- [Modelo de Dominio](ModAnalisis/secciones/modelo-de-dominio.md)
- [Diccionario de datos](ModAnalisis/secciones/diccionario-de-datos.md)
- [Especificación de requerimientos](ModAnalisis/secciones/especificacion-de-requerimientos.md)
  - [CU-01: Registrar entrada de moto](ModAnalisis/secciones/especificacion-de-requerimientos.md#cu-01-registrar-entrada-de-moto)
  - [CU-02: Registrar y revisar salida de moto](ModAnalisis/secciones/especificacion-de-requerimientos.md#cu-02-registrar-y-revisar-salida-de-moto-con-extensión-a-cu-03)
- [Modelo de comportamiento](ModAnalisis/secciones/modelo-de-comportamiento.md)
- [Algoritmos (OCR y validación de acceso)](ModAnalisis/secciones/algoritmos.md)
- [Flujo de navegación usando IU](ModAnalisis/secciones/flujo-de-navegacion-usando-iu.md)

</details>

<details>
<summary><strong>4. Modelo de Diseño</strong> — Estilo arquitectónico, objetos, robustez, dinámico, clases, componentes, paquetes y despliegue</summary>

> **[Abrir todo el módulo 4. Modelo de Diseño](ModDiseño/README.md)**

- [Definición del estilo arquitectónico](ModDiseño/secciones/definicion-del-estilo-arquitectonico.md)
  - [Estilo arquitectónico seleccionado](ModDiseño/secciones/definicion-del-estilo-arquitectonico.md#estilo-arquitectónico-seleccionado)
  - [Justificación del estilo arquitectónico](ModDiseño/secciones/definicion-del-estilo-arquitectonico.md#justificación-del-estilo-arquitectónico)
- [Modelo de objetos](ModDiseño/secciones/modelo-de-objetos.md)
- [Modelo de Robustez](ModDiseño/secciones/modelo-de-robustez.md)
- [Modelo de interacción/dinámico](ModDiseño/secciones/modelo-de-interaccion-dinamico.md)
- [Clases de software](ModDiseño/secciones/clases-de-software.md)
- [Definición de componentes de software y paquetes](ModDiseño/secciones/definicion-de-componentes-de-software.md)
- [Modelo de despliegue](ModDiseño/secciones/modelo-de-despliegue.md)

</details>

---

## Comandos de prueba y demostración local (`Implementación/`)

Todos los comandos se ejecutan desde la carpeta `Implementación/` (100% local en Python 3.11+ y SQLite, sin necesidad de servidor web):

| Acción de prueba | Comando | Qué hace |
| --- | --- | --- |
| **Reiniciar BD con 20 datos de prueba** | `python cargar_datos_prueba.py` | Carga 20 registros iniciales (19 normales = 95%, 1 alerta = 5%) en `entradaJDB` y `entradaV` |
| **Correr pruebas una por una (con ventana de alerta)** | `python ejecutar_prueba.py PA-01` *(hasta `PA-07`)* | Guarda en SQLite y abre la ventana oscura del policía en `PA-02`, `PA-03` y `PA-04` |
| **Consultar la BD en terminal (Administrador)** | `python consultar_bd.py` *(filtros: `--alertas`, `--entrada entradaJDB`, `--boleta ...`)* | Muestra tabla de registros, entradas y porcentaje de alertas |
| **Esperar escaneo en vivo con placa distinta** | `python esperar_alerta_vivo.py` | Espera el siguiente escaneo de *Barcode to PC* para salir por `entradaV` con placa diferente y abrir la ventana de alerta |

> Consulta la guía completa de pruebas en **[Implementación/README.md](Implementación/README.md)**.
