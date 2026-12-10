# SmartRecruit AI - Documentacion tecnica MLOps

## 1. Objetivo

La ampliacion MLOps transforma la infraestructura del
prototipo academico mediante controles de reproducibilidad,
calidad, trazabilidad, resiliencia y automatizacion.

No modifica el modelo seleccionado ni las conclusiones
cientificas de la entrega original.

## 2. Arquitectura

Consultar el documento de arquitectura integral:

[Arquitectura del sistema](../architecture/architecture.md)

La infraestructura separa el pipeline cientifico,
la aplicacion generativa y las operaciones periodicas.

## 3. Docker y reproducibilidad

Decisiones de ingenieria:

- Imagen multietapa basada en Python 3.12.10.
- Dependencias bloqueadas para Linux.
- Ejecucion mediante usuario no privilegiado.
- Healthcheck de Streamlit.
- Exposicion local del puerto 8510.
- Eliminacion de capacidades innecesarias.
- Restriccion no-new-privileges.
- Datos cientificos y modelos en modo solo lectura.
- Persistencia de SQLite, logs e informes.
- Exclusiones de credenciales mediante dockerignore.

Componentes:

- Dockerfile
- docker-compose.yml
- requirements-docker.txt
- .dockerignore

[Evidencias Docker](../evidencias/mlops/01_docker/validacion.txt)

## 4. LLMOps y resiliencia generativa

El cliente centralizado utiliza Gemini 3.5 Flash
como modelo principal y Gemini 3.5 Flash-Lite
como alternativa configurable.

Componentes:

- src/recruitment/llm_client.py
- src/recruitment/ai_extractor.py
- src/recruitment/job_analyzer.py
- src/recruitment/interview_copilot.py

Controles implementados:

- Reintentos limitados.
- Espera exponencial.
- Fallback ante errores compatibles.
- Presupuesto compartido de llamadas.
- Timeout HTTP configurado.
- Registro estructurado de latencias y errores.
- Exclusiones de prompts y respuestas en los logs.

El presupuesto limita las llamadas, pero no constituye
un timeout global de toda la operacion.

La disponibilidad del proveedor no garantiza la
exactitud semantica de sus respuestas.

[Evidencias LLMOps](../evidencias/mlops/02_llmops/validacion.txt)

[Validaciones reales](../evidencias/mlops/02_llmops/validaciones_reales.md)

## 5. Integracion continua

GitHub Actions ejecuta dos trabajos dependientes:

1. Python quality and independent tests.
2. Docker build and runtime validation.

Controles:

- Ruff.
- Compilacion Python.
- Verificacion de dependencias.
- Pruebas independientes.
- Informes de cobertura.
- Resultados JUnit XML.
- Construccion del contenedor.
- Comprobacion de salud.
- Verificacion de usuario no root.

La suite independiente no requiere credenciales,
datos Gold ni modelos entrenados.

No existe despliegue continuo a produccion.

[Evidencias CI](../evidencias/mlops/03_ci_cd/validacion.md)

## 6. MLflow Model Registry

| Propiedad | Valor |
|---|---|
| Modelo | SmartRecruit_AI_RandomForest |
| Version | 1 |
| Alias | academic_reference |
| Estado | READY |
| Ejecuciones retrospectivas | 59 |
| Finalidad | Investigacion academica |
| Despliegue autorizado | No |

Componentes:

- src/track_experiments.py
- src/model_registry.py
- src/audit_registry.py
- src/model_quality_gate.py

El registro verifica la identidad del artefacto
mediante SHA-256 y comprueba la equivalencia de
predicciones sobre ejemplos sinteticos.

Los modelos serializados deben proceder de
fuentes locales de confianza.

Las etiquetas de gobernanza no sustituyen
un sistema independiente de permisos.

[Evidencias Model Registry](../evidencias/mlops/04_model_registry/validacion.md)

## 7. Scientific Quality Gate

| Criterio | Resultado |
|---|---|
| Average Precision superior al baseline | PASS |
| Intervalo de mejora estrictamente positivo | FAIL |
| ROC-AUC superior a 0.5 | PASS |
| Brier Score igual o inferior al baseline | FAIL |

Resultado: 2 de 4 criterios.

Decision cientifica: NO-GO.

La finalizacion tecnica de un pipeline no implica
la autorizacion de un modelo para contratacion real.

## 8. Monitoring

Componentes:

- src/monitoring/event_store.py
- src/monitoring/operational_metrics.py
- src/monitoring/drift.py
- src/monitoring/historical_drift.py
- src/monitoring/alerts.py
- src/monitoring/pipeline.py

Los eventos operativos se almacenan en formato JSONL
con rotacion de archivos y campos permitidos.

Indicadores:

- Tasa de errores.
- Tasa de reintentos.
- Tasa de fallback.
- Latencia media.
- Percentiles P50, P95 y P99.
- Distribucion por modelo y operacion.

Las metricas representan intentos al proveedor,
no necesariamente solicitudes completas del usuario.

## 9. Data Drift

Se utiliza el experimento temporal B.

| Particion | Registros | Tasa positiva |
|---|---:|---:|
| Train | 2280 | 27.94% |
| Validation | 1339 | 6.12% |
| Test | 860 | 8.37% |

Metodos:

- Kolmogorov-Smirnov para variables numericas.
- Total Variation para variables categoricas.
- Analisis de valores ausentes.
- Cambio de prevalencia del objetivo.
- Correccion Bonferroni para contrastes numericos.

| Comparacion | Variables con drift |
|---|---:|
| Train vs Validation | 4/8 |
| Train vs Test | 5/8 |

Los resultados corresponden a una reproduccion
historica, no a trafico productivo.

El drift observado no demuestra concept drift.

## 10. Politicas de alertas

| Indicador | Warning | Critical |
|---|---:|---:|
| Tasa de errores | 5% | 15% |
| Latencia P95 | 15 s | 45 s |
| Tasa de reintentos | 10% | 30% |
| Tasa de fallback | 20% | 50% |
| Proporcion de variables con drift | 25% | 50% |
| Cambio absoluto de prevalencia | 10 pp | 20 pp |

La evaluacion operativa requiere al menos
20 intentos registrados.

Los umbrales constituyen una politica experimental,
no acuerdos de nivel de servicio productivos.

Las alertas no activan reentrenamiento ni promocion
automatica de modelos.

[Evidencias Monitoring](../evidencias/mlops/05_monitoring/validacion.md)

## 11. Orquestacion

Componentes:

- src/orchestration/engine.py
- src/orchestration/integrity.py
- src/orchestration/locking.py
- src/orchestration/tasks.py
- src/orchestration/pipeline.py

El motor DAG ejecuta cuatro tareas:

1. Validacion inicial de integridad.
2. Monitorizacion.
3. Scientific Quality Gate.
4. Verificacion final de integridad.

El motor valida dependencias, detecta ciclos
y omite tareas bloqueadas por fallos anteriores.

La ejecucion es secuencial y local.

Se utiliza bloqueo de archivos mediante msvcrt
en Windows y fcntl en Linux.

El bloqueo cruzado entre Windows y Docker
no ha sido validado.

Los informes se escriben de manera atomica.

## 12. Automatizacion

Scripts:

- scripts/run_mlops_pipeline.ps1
- scripts/register_mlops_task.ps1
- scripts/unregister_mlops_task.ps1

Windows Task Scheduler permite programar una
ejecucion diaria, por defecto a las 06:00.

Controles:

- Usuario interactivo con privilegios limitados.
- Politica IgnoreNew.
- Limite de ejecucion de 15 minutos.
- Registro de salida y codigo de retorno.

La ejecucion bajo demanda ha sido validada.

El disparo automatico a la hora configurada
todavia no se ha observado.

No se garantiza la ejecucion con el equipo apagado
o sin una sesion de usuario compatible.

Los logs del Scheduler requieren mantenimiento
periodico de su almacenamiento.

[Evidencias Orquestacion](../evidencias/mlops/06_orchestration/validacion.md)

## 13. Proteccion de artefactos

La orquestacion verifica ocho artefactos originales:

- Dataset Gold.
- Modelo Random Forest seleccionado.
- Seis informes cientificos.

Se comprueban los hashes SHA-256 antes y despues
de las operaciones periodicas.

La entrega original se conserva en:

v2.0-tfm-final

Commit:

9a1f7da2af57f4d5714c58d4df6abc87244218da

## 14. Validacion automatizada

| Entorno | Superadas | Omitidas | Fallidas |
|---|---:|---:|---:|
| Windows completo | 597 | 1 | 0 |
| Docker Linux completo | 595 | 3 | 0 |
| Docker independiente | 565 | 3 | 0 |
| Orquestacion Windows | 172 | 1 | 0 |
| Orquestacion Docker | 170 | 3 | 0 |

Total: 598 casos de prueba.

TFM original: 124 casos.

Incremento: 474 casos.

La cobertura del modulo de orquestacion
en Windows alcanza el 97%.

GitHub Actions, ejecucion numero 6:

- Estado: Success.
- Trabajos superados: 2/2.
- Duracion: 3 minutos y 40 segundos.
- Artefactos generados: 2.
- Commit: a6c9520.

## 15. Decisiones de ingenieria

| Decision | Justificacion |
|---|---|
| Docker Compose | Reproducibilidad local sin infraestructura distribuida |
| MLflow | Trazabilidad y registro de modelos |
| SQLite | Persistencia local de baja complejidad |
| SciPy | Metodos estadisticos explicitos y verificables |
| DAG Python | Dependencias controladas sin servicios adicionales |
| Windows Scheduler | Automatizacion adaptada al entorno disponible |
| SHA-256 | Deteccion de cambios en artefactos originales |
| GitHub Actions | Validacion automatizada independiente |

No se incorporan Kubernetes, Airflow ni servicios
Cloud porque no son necesarios para el alcance
operativo actual del prototipo.

## 16. Seguridad, privacidad y gobernanza

- Uso academico y perfiles ficticios.
- Credenciales excluidas del repositorio.
- Exclusiones de datos privados en los logs.
- Modelos y datos protegidos contra escritura
  desde el contenedor.
- Supervision humana obligatoria.
- Sin decisiones automaticas de contratacion.
- Sin reentrenamiento automatico.
- Sin promocion automatica.
- Sin despliegue productivo autorizado.

Estos controles reducen riesgos, pero no equivalen
a una certificacion de seguridad o cumplimiento.

## 17. Limitaciones

- Sin auditoria externa integral de seguridad.
- Sin validacion de carga productiva.
- Sin evaluacion generativa externa.
- Sin orquestacion distribuida.
- Sin notificaciones externas de alertas.
- Sin validacion del bloqueo cruzado Windows-Linux.
- Disparo horario automatico pendiente de observacion.
- Dependencia de la disponibilidad de Gemini.
- Sin evidencia de superioridad predictiva concluyente.
- Rotacion de logs operativos disenada para un proceso.

## 18. Conclusion

SmartRecruit AI incorpora una infraestructura
experimental de MLOps y LLMOps reproducible,
con controles de calidad, trazabilidad,
monitorizacion y automatizacion.

La ampliacion mejora las capacidades operativas
y de ingenieria del proyecto.

No demuestra una mejora predictiva del modelo
ni autoriza su utilizacion en contratacion real.

---

[Consultar la auditoria de seguridad y calidad](../evidencias/mlops/07_security/security_audit.md)

[Consultar la validacion integral MLOps](../evidencias/mlops/08_final_validation/validation.md)
