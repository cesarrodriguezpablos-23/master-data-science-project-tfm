# Fase 5 - MLflow Model Registry y gobernanza

## Objetivo

Incorporar trazabilidad, versionado, recuperacion y control
de calidad del modelo predictivo de SmartRecruit AI,
preservando la entrega academica original.

## Infraestructura

- Python 3.12.10.
- MLflow 3.18.0.
- SQLite como backend de tracking y registro.
- Docker con ejecucion mediante usuario no privilegiado.
- GitHub Actions como mecanismo de integracion continua.

## Reconstruccion del tracking

Se reconstruyeron retrospectivamente 59 ejecuciones:

- 8 experimentos de entrenamiento inicial.
- 50 configuraciones de hiperparametros.
- 1 evaluacion final.
- 59 ejecuciones con estado FINISHED.

La reconstruccion utiliza los informes originales y no
representa un nuevo entrenamiento del modelo.

## Model Registry

- Modelo: SmartRecruit_AI_RandomForest.
- Version: 1.
- Estado: READY.
- Alias: academic_reference.
- Algoritmo: Random Forest.
- Variables predictivas: 8.
- Finalidad: investigacion academica.
- Integridad del artefacto: SHA-256 verificado.
- Recuperacion por version: validada.
- Recuperacion por alias: validada.
- Equivalencia de predicciones: validada con datos sinteticos.
- Equivalencia de probabilidades: validada con datos sinteticos.

## Model Quality Gate

| Criterio | Resultado |
| --- | --- |
| Average Precision superior al baseline | PASS |
| Mejora estadisticamente positiva | FAIL |
| ROC AUC superior al azar | PASS |
| Brier Score no superior al baseline | FAIL |

Resultado cientifico: 2 de 4 criterios superados.

Decision de despliegue: NO-GO.

El modelo se registra exclusivamente como referencia academica.
No se autoriza su utilizacion para decisiones reales de seleccion.

## Validacion automatizada

| Validacion | Resultado |
| --- | --- |
| Pruebas originales del TFM | 124 |
| Pruebas totales actuales | 188/188 |
| Model Quality Gate | 17/17 |
| Model Registry unitario | 21/21 |
| Integracion real MLflow | 1/1 |
| Pruebas independientes Windows | 158/158 |
| Pruebas independientes Docker | 158/158 |
| Cobertura Model Quality Gate | 100% |
| Cobertura Model Registry | 88% |
| Cobertura Audit Registry | 95% |
| Cobertura conjunta Registry | 90% |

La prueba de integracion utiliza una base de datos temporal,
un modelo sintetico y 59 ejecuciones artificiales.

Tambien verifica el rechazo de un segundo registro duplicado.

## Seguridad y privacidad

- Verificacion SHA-256 antes de cargar el artefacto original.
- No se registran datos brutos de candidatos.
- No se registran predicciones individuales reales.
- No se publican credenciales ni bases de datos locales.
- Se utilizan ejemplos sinteticos para validar el modelo.
- El contenedor se ejecuta con UID 10001.
- Se conserva la necesidad de supervision humana.

## Limitaciones

- Cloudpickle y Joblib requieren artefactos de confianza.
- Las etiquetas de gobernanza no sustituyen controles de acceso.
- La equivalencia se ha comprobado sobre entradas sinteticas.
- La cobertura no implica ausencia de defectos.
- El tracking reconstruido es retrospectivo.
- SQLAlchemy presenta una advertencia de deprecacion.
- Pandas presenta una advertencia de compatibilidad futura.
- No existe autorizacion de despliegue productivo.
- La ejecucion remota del workflow actualizado esta pendiente.

## Evidencias

- mlflow_reconstructed_summary.json
- model_registry_summary.json
- registry_audit.json
- validacion.txt

## Conclusion

SmartRecruit AI dispone de un registro academico versionado,
auditable y reproducible a partir de sus artefactos disponibles,
con controles de calidad y pruebas automatizadas.

Se mantiene la decision NO-GO del modelo predictivo.
