# Validaciones funcionales reales de Gemini

Fecha de validacion: 2026-12-09

Todas las pruebas utilizaron ofertas y perfiles ficticios.

## Resultados observados

| Operacion | Modelo | Tiempo total | Resultado |
|---|---|---:|---|
| Analisis de oferta | Gemini 3.5 Flash | 43.77 s | OK |
| Analisis de oferta | Gemini 3.5 Flash Lite | 4.80 s | OK |
| Extraccion de requisitos | Gemini 3.5 Flash Lite | 1.48 s | OK |
| Asistente de entrevistas | Gemini 3.5 Flash Lite | 5.64 s | OK |
| Fallback automatico | Gemini 3.5 Flash Lite | 10.06 s | OK |

## Fallback real

Se utilizo temporalmente un identificador de modelo inexistente.

- Primera peticion: HTTP 404, ClientError.
- Latencia del error: 201.72 ms.
- Segunda peticion: Gemini 3.5 Flash Lite.
- Latencia de la respuesta: 9442.01 ms.
- Peticiones realizadas: 2.
- Requisitos extraidos: 8.
- Responsabilidades extraidas: 3.
- Validacion funcional: correcta.

No se modificaron las credenciales ni la configuracion permanente.

## Asistente de entrevistas

- Preguntas generadas: 9.
- Resumen documental: 230 palabras.
- Identificacion de requisitos sin evidencia documental.
- Ausencia de recomendaciones automaticas de contratacion.

## Limitaciones

Las mediciones corresponden a ejecuciones individuales y no
constituyen un benchmark estadistico.

El fallback garantiza una alternativa de ejecucion, pero no
garantiza equivalencia semantica entre modelos.

Se observaron diferencias en el numero de requisitos extraidos
y una referencia documental combinada en el asistente de entrevistas.

El presupuesto limita las peticiones del analizador a seis,
pero no establece un plazo maximo global de ejecucion.

Las validaciones funcionales no sustituyen una auditoria
exhaustiva de calidad generativa, seguridad o equidad.

Se mantiene la supervision humana y el uso de datos ficticios.
No se autoriza el uso del sistema para decisiones reales de seleccion.
