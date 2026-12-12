# Bloque 10 - Trazabilidad y reproducibilidad

## Validacion local

Fecha: 2026-12-12

- Versionado del dataset mediante SHA256: PASS.
- Manifiestos de datos sin registros individuales: PASS.
- Proteccion contra ejecuciones implicitas: PASS.
- Entrenamientos iniciales validados: 4.
- Configuraciones de optimizacion validadas: 1.
- Archivos protegidos sin modificaciones: 41.
- Recuperacion de artefactos de optimizacion: PASS.
- Parametros registrados en optimizacion: 12.
- Metricas registradas en optimizacion: 13.
- Tests especificos de trazabilidad: 14/14.
- Cobertura de training_lineage.py: 100%.
- Instrucciones cubiertas: 53/53.
- Tests conjuntos: 57/57.
- Latencia media del endpoint simulado: 3.03 ms.
- Latencia maxima del endpoint simulado: 8.42 ms.
- Limite de latencia: 500 ms.
- Integracion en CI Python y Docker: realizada.
- Validacion remota de CI: pendiente.

## Incidencia y recuperacion

Durante la primera validacion de optimizacion se
detecto una escritura en el informe historico.

Se recupero el informe desde Git y se corrigieron
las referencias a los directorios de salida.

Las validaciones posteriores confirmaron que los
41 archivos protegidos permanecieron intactos.

## Gobernanza

- Decision de despliegue: NO-GO.
- Promocion automatica: deshabilitada.
- Test de 2025: reservado.
- Base historica de MLflow: preservada.
- Resultados cientificos originales: preservados
  segun la comparacion Git de informes y figuras.

## Limitaciones

La validacion cientifica se realizo en modo reducido.
No se repitieron las 50 configuraciones historicas.

La cobertura del 100% corresponde exclusivamente
al modulo training_lineage.py.

La prueba de latencia utiliza inferencia simulada.

La integridad de los archivos se verifico antes y
despues de las ejecuciones corregidas, sin acreditar
retrospectivamente todas las huellas historicas.

No se autoriza el despliegue en produccion.
