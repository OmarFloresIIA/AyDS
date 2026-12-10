# Modelo de comportamiento

El comportamiento paso a paso de RAVE se muestra con tres **Diagramas de Actividades UML con carriles (*Swimlanes*)** que explican qué hace cada participante (el alumno, el lector y la cámara, el sistema y el policía):

1. **Entrada de moto:** lectura simultánea de credencial y placa, revisión de datos y guardado de la entrada.
2. **Salida:** lectura de boleta, comparación contra la entrada abierta y guardado de la salida.
3. **Generación y atención de alertas:** detección de fallos o diferencias, aviso al policía y cierre de la alerta.

![Diagrama de Actividades UML de entrada de moto](../images/actividades-entrada.jpg)

![Diagrama de Actividades UML de salida y comparación de registro](../images/actividades-salida.jpg)

![Diagrama de Actividades UML para la generación y atención de alertas](../images/actividades-alertas.jpg)
