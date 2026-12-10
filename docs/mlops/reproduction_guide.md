# SmartRecruit AI - Manual de instalacion y reproduccion

## 1. Objetivo

Este manual describe la instalacion, ejecucion,
validacion y reproduccion de SmartRecruit AI V2
con su ampliacion MLOps y LLMOps.

Se distinguen tres escenarios:

- Instalacion limpia y pruebas independientes.
- Ejecucion completa con artefactos locales.
- Reconstruccion del pipeline cientifico.

## 2. Requisitos

Entorno validado:

| Componente | Version |
|---|---|
| Python | 3.12.10 |
| Docker | 29.9.3 |
| Docker Compose | 5.7.1 |
| Sistema anfitrion | Windows |
| Contenedor | Linux |
| Terminal | PowerShell |

Tambien se requiere Git y acceso a Internet
para descargar las dependencias.

Las funciones generativas requieren una clave
valida del proveedor Gemini.

## 3. Descargar el repositorio

    git clone https://github.com/cesarrodriguezpablos-23/master-data-science-project-tfm.git

    cd master-data-science-project-tfm

Para consultar la ampliacion MLOps antes de su
integracion en la rama principal:

    git switch feature/mlops

Para consultar la entrega academica original:

    git switch --detach v2.0-tfm-final

Los comandos de este manual corresponden a
la version ampliada con MLOps.

## 4. Crear el entorno virtual

En Windows PowerShell:

    python -m venv .venv

    .\.venv\Scripts\Activate.ps1

    python --version

    python -m pip install --upgrade pip

    python -m pip install -r requirements-lock.txt

    python -m pip install -r requirements-dev.txt

    python -m pip check

Se recomienda utilizar Python 3.12.10 para
reproducir el entorno validado.

## 5. Configurar Gemini

Crear el archivo de configuracion local:

    if (-not (Test-Path .env)) { Copy-Item .env.example .env }

Editar el archivo .env:

    GEMINI_API_KEY=YOUR_API_KEY
    GEMINI_MODEL=gemini-3.5-flash
    GEMINI_FALLBACK_MODEL=gemini-3.5-flash-lite
    SMARTRECRUIT_MONITORING_LOG=logs/operations.jsonl

La clave real no debe almacenarse en GitHub,
en capturas ni en informes de validacion.

Las pruebas independientes no necesitan
una clave real del proveedor.

No sobrescribir un archivo .env existente.

## 6. Validacion independiente

Una instalacion limpia puede comprobar los
componentes independientes sin descargar
el dataset ni entrenar modelos.

    python -m ruff check .

    python -m compileall -q src app tests

    python -m pip check

La seleccion exacta de pruebas independientes
se encuentra en:

[Workflow de calidad](../../.github/workflows/quality-gate.yml)

La suite independiente contiene 568 casos.

Las pruebas restantes requieren artefactos
cientificos disponibles localmente.

## 7. Reconstruccion cientifica

IMPORTANTE:

Realizar este procedimiento en una copia
independiente del proyecto.

La reconstruccion puede regenerar modelos
e informes con hashes diferentes.

El dataset original corresponde a JTH:

https://zenodo.org/records/21390581

Licencia: CC BY-NC 4.0.

El pipeline incluye las siguientes etapas:

1. Descarga de datos.
2. Inspeccion y auditoria.
3. Validacion de la cohorte.
4. Construccion de Silver.
5. Analisis exploratorio.
6. Construccion de Gold.
7. Auditoria previa al modelado.
8. Particiones temporales.
9. Entrenamiento inicial.
10. Optimizacion de hiperparametros.
11. Evaluacion final.
12. Analisis del modelo.
13. Registro retrospectivo de experimentos.

Consultar los comandos originales y su orden
de ejecucion en el README principal:

[README del proyecto](../../README.md)

La reproduccion metodologica no garantiza
identidad binaria de los artefactos regenerados.

## 8. Ejecutar la aplicacion local

Desde la raiz del proyecto:

    python -m streamlit run app/dashboard.py --server.port 8510

Abrir en el navegador:

http://127.0.0.1:8510

La aplicacion integra siete modulos.

Las funciones que dependen de datos y modelos
requieren los artefactos correspondientes.

Las funciones generativas requieren una
configuracion valida de Gemini.

Utilizar exclusivamente perfiles ficticios
para las demostraciones documentales.

No ejecutar simultaneamente Streamlit local
y Docker utilizando el mismo puerto.

## 9. Ejecutar mediante Docker

Iniciar Docker Desktop.

Comprobar el servicio:

    docker info

Validar la configuracion:

    docker compose config --quiet

Construir la imagen:

    docker compose build smartrecruit

Iniciar el contenedor:

    docker compose up -d

Consultar su estado:

    docker compose ps

Abrir:

http://127.0.0.1:8510

Consultar los logs:

    docker compose logs --tail 50 smartrecruit

Comprobar Python y usuario:

    docker compose exec -T smartrecruit python --version

    docker compose exec -T smartrecruit id

Comprobar dependencias:

    docker compose exec -T smartrecruit python -m pip check

Detener el servicio:

    docker compose down

Los datos cientificos y modelos se montan
en modo de solo lectura.

SQLite, logs e informes utilizan almacenamiento
persistente mediante directorios del anfitrion.

## 10. Ejecutar todas las pruebas

Con los artefactos cientificos disponibles:

    python -m pytest -q

Dentro del contenedor:

    docker compose exec -T smartrecruit python -m pytest -q

Resultados de referencia:

| Entorno | Superadas | Omitidas |
|---|---:|---:|
| Windows completo | 597 | 1 |
| Docker Linux completo | 595 | 3 |
| Docker independiente | 565 | 3 |

Total: 598 casos.

Las omisiones corresponden a diferencias
entre plataformas.

## 11. Consultar MLflow

Con la base de datos MLflow disponible:

    mlflow ui --backend-store-uri sqlite:///mlflow.db --host 127.0.0.1 --port 5000

Abrir:

http://127.0.0.1:5000

El modelo de referencia academica es:

SmartRecruit_AI_RandomForest

Alias:

academic_reference

La base de datos y los artefactos MLflow
no se distribuyen directamente en GitHub.

La reconstruccion retrospectiva y el registro
deben realizarse siguiendo sus procedimientos
documentados, evitando duplicar ejecuciones.

Consultar:

[Validacion del Model Registry](../evidencias/mlops/04_model_registry/validacion.md)

El estado READY no autoriza el uso productivo.

## 12. Ejecutar monitorizacion

Con los datos historicos disponibles:

    python -m src.monitoring.pipeline

Consultar las opciones:

    python -m src.monitoring.pipeline --help

Los informes se generan en:

reports/monitoring/

Cada ejecucion genera informes independientes.

Si no existen eventos operativos suficientes,
el sistema identifica la falta de datos.

Los resultados historicos no representan
incidentes de produccion.

## 13. Ejecutar orquestacion

Verificar primero los artefactos originales:

    python -c "from src.orchestration.integrity import verify_original_artifacts; print(verify_original_artifacts()['verified_artifact_count'])"

Resultado esperado con los artefactos originales:

    8

Ejecutar:

    python -m src.orchestration.pipeline

Alternativa mediante Docker:

    docker compose exec -T smartrecruit python -m src.orchestration.pipeline

Consultar las opciones:

    python -m src.orchestration.pipeline --help

Los informes se almacenan en:

reports/orchestration/

| Codigo de salida | Significado |
|---|---|
| 0 | Ejecucion tecnica completada |
| 1 | Fallo de ejecucion |
| 2 | Bloqueo por concurrencia |

El pipeline no reentrena modelos.

Los hashes originales constituyen un requisito
de integridad para esta version.

Una reconstruccion independiente puede no
superar esta comprobacion binaria.

No ejecutar simultaneamente el pipeline desde
Windows y Docker.

## 14. Automatizacion en Windows

Ejecutar manualmente el wrapper:

    powershell -NoProfile -File scripts/run_mlops_pipeline.ps1

Simular el registro del Scheduler:

    powershell -NoProfile -File scripts/register_mlops_task.ps1 -WhatIf

Registrar la tarea diaria:

    powershell -NoProfile -File scripts/register_mlops_task.ps1

La hora predeterminada es 06:00.

Consultar el estado:

    Get-ScheduledTask -TaskName SmartRecruit-AI-MLOps

Consultar la ultima ejecucion:

    Get-ScheduledTaskInfo -TaskName SmartRecruit-AI-MLOps

Ejecutar bajo demanda:

    Start-ScheduledTask -TaskName SmartRecruit-AI-MLOps

Los logs se almacenan en:

logs/scheduler/

Eliminar la tarea cuando ya no sea necesaria:

    powershell -NoProfile -File scripts/unregister_mlops_task.ps1

La ejecucion bajo demanda ha sido validada.

El disparo horario automatico sigue pendiente
de observacion.

El Scheduler depende del equipo y de una
sesion interactiva compatible.

## 15. Resolucion de incidencias

### Puerto 8510 ocupado

Consultar los procesos que escuchan:

    Get-NetTCPConnection -LocalPort 8510 -State Listen

Identificar el proceso antes de detenerlo.

No finalizar procesos desconocidos.

### Docker Desktop no disponible

Iniciar Docker Desktop y esperar a que
el servicio este operativo.

Comprobar:

    docker info

### Error de Gemini

Comprobar la configuracion local y la
disponibilidad del proveedor.

El cliente dispone de reintentos limitados
y fallback configurable.

No publicar la clave API en los logs.

### Artefactos originales ausentes

Comprobar los directorios locales:

- data/bronze/
- data/silver/
- data/gold/
- models/

La instalacion limpia no incluye todos
los artefactos cientificos.

### Error de integridad

No modificar los hashes esperados para
forzar una validacion positiva.

Recuperar los artefactos originales desde
una copia local de confianza.

### Scientific Quality Gate no superado

El resultado esperado del modelo academico
es 2 de 4 criterios superados.

La decision cientifica permanece en NO-GO.

No constituye necesariamente un fallo
de ejecucion de la infraestructura.

## 16. Documentacion y evidencias

- [Arquitectura integral](../architecture/architecture.md)
- [Documentacion tecnica MLOps](technical_documentation.md)
- [Evidencias Docker](../evidencias/mlops/01_docker/validacion.txt)
- [Evidencias LLMOps](../evidencias/mlops/02_llmops/validacion.txt)
- [Evidencias CI](../evidencias/mlops/03_ci_cd/validacion.md)
- [Evidencias Model Registry](../evidencias/mlops/04_model_registry/validacion.md)
- [Evidencias Monitoring](../evidencias/mlops/05_monitoring/validacion.md)
- [Evidencias Orquestacion](../evidencias/mlops/06_orchestration/validacion.md)

## 17. Version original y gobernanza

Etiqueta de la entrega original:

v2.0-tfm-final

Commit original:

9a1f7da2af57f4d5714c58d4df6abc87244218da

La ampliacion MLOps no modifica las conclusiones
cientificas originales.

No existe autorizacion para contratacion real.

No existe reentrenamiento automatico.

No existe promocion automatica de modelos.

La supervision humana es obligatoria.

Decision de despliegue: NO-GO.

---

[Consultar la auditoria de seguridad y calidad](../evidencias/mlops/07_security/security_audit.md)

[Consultar la validacion integral MLOps](../evidencias/mlops/08_final_validation/validation.md)
