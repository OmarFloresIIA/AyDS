# Algoritmos

A continuación se muestran dos algoritmos que se complementan: primero, el **algoritmo de lectura de placas en foto (OCR)** (diagrama de flujo y pseudocódigo), que explica cómo se leerán las placas cuando se conecte una cámara real; y segundo, el **algoritmo principal de revisión de entradas y salidas**, que ya funciona en nuestro prototipo de Python (usando por ahora un simulador de OCR).

## Algoritmo de lectura de placas en imagen (OCR)

Como hoy el proyecto no tiene una cámara instalada ni pruebas reales, diseñamos paso a paso lo que hará el módulo lector de placas (`IReconocedorOCR`) para encontrar la placa en una foto y sacar su texto:

![Diagrama de flujo del algoritmo de reconocimiento de placas](../images/flujo-ocr-placa.png)

```text
ALGORITMO ReconocerPlacaEnImagen(foto_moto)
ENTRADA:
    foto_moto: Imagen capturada de la moto en el carril
SALIDA:
    (placa_limpia, confianza): Texto de la placa y nivel de confianza (0.0 a 1.0)

INICIO
    1. // Preparar la imagen para facilitar la lectura
       imagen_gris <- ConvertirAEscalaGrises(foto_moto)
       imagen_suave <- AplicarFiltroGaussiano(imagen_gris)

    2. // Buscar el rectángulo donde está la placa
       bordes <- DetectarBordesCanny(imagen_suave)
       contornos <- BuscarContornosRectangulares(bordes)
       zona_placa <- ElegirContornoConProporcionDePlaca(contornos)

       SI zona_placa == NULO ENTONCES
           RETORNAR ("", 0.0)   // No se encontró placa -> dispara alerta manual
       FIN SI

    3. // Recortar la placa, subir contraste y leer caracteres
       recorte <- RecortarYMejorarContraste(imagen_gris, zona_placa)
       (texto_crudo, confianza) <- EjecutarMotorOCR(recorte)

    4. // Dejar solo letras mayúsculas y números (sin guiones ni espacios)
       placa_limpia <- EliminarCaracteresNoAlfanumericos(Mayusculas(texto_crudo))

    5. RETORNAR (placa_limpia, confianza)
FIN
```

## Algoritmo central de revisión de entradas y salidas

En el siguiente pseudocódigo se resume la lógica principal (ya programada en `Implementación/src/rave_core.py`) para revisar entradas y salidas, comprobar el mínimo de confianza del OCR y guardar los datos en local:

![Diagrama de flujo del algoritmo central de revisión de entradas y salidas](../images/flujo-movimiento-vehicular.png)
