# Algoritmos

## 1. Algoritmo de lectura de placas en imagen (OCR)

Pasos pensados para conectar el módulo lector de placas (`IReconocedorOCR`) cuando se tenga una cámara física instalada:

![Diagrama de flujo del algoritmo OCR](../images/flujo-ocr-placa.png)

```text
ALGORITMO ReconocerPlacaEnImagen(foto_moto)
INICIO
    1. imagen_gris  <- ConvertirAEscalaGrises(foto_moto)
       imagen_suave <- AplicarFiltroGaussiano(imagen_gris)
    2. bordes       <- DetectarBordesCanny(imagen_suave)
       zona_placa   <- ElegirContornoConProporcionDePlaca(BuscarContornosRectangulares(bordes))
       SI zona_placa == NULO ENTONCES RETORNAR ("", 0.0) FIN SI
    3. recorte      <- RecortarYMejorarContraste(imagen_gris, zona_placa)
       (texto_crudo, confianza) <- EjecutarMotorOCR(recorte)
    4. placa_limpia <- EliminarCaracteresNoAlfanumericos(Mayusculas(texto_crudo))
    5. RETORNAR (placa_limpia, confianza)
FIN
```

## 2. Algoritmo central de revisión de entradas y salidas

Lógica principal (ya programada en `Implementación/src/rave_core.py`) para revisar entradas y salidas, comprobar la confianza del OCR y guardar los datos en local:

![Diagrama de flujo del algoritmo central](../images/flujo-movimiento-vehicular.png)
