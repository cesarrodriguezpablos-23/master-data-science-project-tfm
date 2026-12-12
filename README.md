# SmartRecruit AI V2

### Data Engineering | Data Analytics | Machine Learning | UX/UI | Generative AI | MLOps & LLMOps

![Python](https://img.shields.io/badge/Python-3.12-3776AB)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B)
![Machine Learning](https://img.shields.io/badge/Machine%20Learning-Scikit--learn-F7931E)
![MLflow](https://img.shields.io/badge/MLflow-59%20runs-0194E2)
![Tests](https://img.shields.io/badge/Tests-598%20cases-success)
![Status](https://img.shields.io/badge/Status-Academic%20MVP-0D9488)
![Gemini](https://img.shields.io/badge/Generative%20AI-Gemini-4285F4)
![SQLite](https://img.shields.io/badge/Database-SQLite-003B57)
![Production](https://img.shields.io/badge/Production-NO--GO-red)
![Docker](https://img.shields.io/badge/Docker-Validated-2496ED)
![MLOps](https://img.shields.io/badge/MLOps-Implemented-7C3AED)
![LLMOps](https://img.shields.io/badge/LLMOps-Resilient-0D9488)
![CI](https://github.com/cesarrodriguezpablos-23/master-data-science-project-tfm/actions/workflows/quality-gate.yml/badge.svg?branch=main)

**Autor:** Cesar Rodriguez Pablos

**Programa:** Master en Data Science e Inteligencia Artificial

**Proyecto:** Trabajo Final de Master

**Ano:** 2026

**Version original:** 2.0.0-academic

**Ampliacion:** Infraestructura MLOps y LLMOps

**Estado:** Prototipo academico validado en Windows y Docker Linux

---

## 1. Presentacion del proyecto

SmartRecruit AI V2 es un prototipo academico de Ciencia
de Datos e Inteligencia Artificial aplicado al ambito
de la seleccion de perfiles tecnologicos.

El proyecto integra tres lineas complementarias:

### Research Analytics

- Ingenieria y preparacion de datos.
- Analisis exploratorio.
- Machine Learning supervisado.
- Evaluacion temporal.
- Interpretabilidad e incertidumbre.
- Trazabilidad experimental con MLflow.

### Recruitment Copilot

- Analisis inteligente de ofertas de empleo.
- Explicacion de requisitos y tecnologias.
- Base de talento persistente en SQLite.
- Incorporacion de curriculums PDF ficticios.
- Busqueda de evidencias documentales.
- Cobertura documental configurable.
- Comparativa de perfiles ficticios.
- Resumen ejecutivo avanzado con Gemini.
- Preparacion de entrevistas personalizadas.
- Generacion de informes PDF.
- Gestion de vacantes.

### MLOps y LLMOps

- Contenerizacion mediante Docker y Docker Compose.
- Integracion continua mediante GitHub Actions.
- Cliente generativo con reintentos y fallback.
- Registro y versionado de modelos con MLflow.
- Quality Gates cientificos y operativos.
- Monitorizacion de errores, latencias y disponibilidad.
- Deteccion de drift historico.
- Politicas de alertas configurables.
- Orquestacion mediante un DAG ligero.
- Automatizacion con Windows Task Scheduler.
- Verificacion de integridad mediante SHA-256.
- Persistencia de informes y evidencias reproducibles.

Las dos lineas funcionales se integran en una aplicacion
web desarrollada con Streamlit. La infraestructura MLOps
proporciona soporte transversal de calidad, trazabilidad,
monitorizacion y automatizacion.

El modelo predictivo historico no se utiliza para
clasificar candidatos ni generar recomendaciones
individuales de contratacion.

> Uso exclusivo de investigacion y demostracion academica.
> El asistente utiliza perfiles ficticios.
> El producto no esta aprobado para contratacion real.

![SmartRecruit AI](docs/evidencias/frontal/01_vision_general.png)

[Consultar documentacion del asistente V2](docs/entregas/05_asistente_seleccion_ia.md)

---

## 2. Resumen ejecutivo

| Indicador | Resultado |
|---|---:|
| Candidatos en el dataset original | 37554 |
| Ofertas en el dataset original | 6011 |
| Procesos originales | 42288 |
| Eventos historicos | 78195 |
| Ofertas del area de desarrollo | 1513 |
| Procesos del area de desarrollo | 12302 |
| Procesos finales Gold | 5150 |
| Variables predictivas | 8 |
| Algoritmos comparados | 4 |
| Experimentos iniciales | 8 |
| Configuraciones de hiperparametros | 50 |
| Registros MLflow | 59 |
| Procesos de evaluacion final | 860 |
| Iteraciones bootstrap | 1000 |
| Casos de prueba automatizados | 598 |
| Pruebas superadas en Windows | 597 |
| Pruebas superadas en Docker Linux | 595 |
| Pruebas independientes superadas en CI local | 565 |
| Nuevos casos de prueba respecto al TFM original | 474 |
| Artefactos originales protegidos por SHA-256 | 8 |
| Cobertura del modulo de orquestacion en Windows | 97% |
| Modelo registrado en MLflow | 1 version academica |
| Modulos del frontal | 7 |
| Pruebas especificas del asistente | 51 |
| Perfiles ficticios de demostracion | 3 |
| Figuras analiticas | 15 |
| Capturas del frontal original | 14 |

---

## 3. Entregas oficiales

El proyecto se ha desarrollado de manera incremental
mediante cuatro entregas academicas.

| Entrega | Contenido | Documento |
|---|---|---|
| 01 | Ideas y propuesta de producto | [Consultar entrega](docs/entregas/01_ideas_producto.md) |
| 02 | Datos y preparacion | [Consultar entrega](docs/entregas/02_datos_y_preparacion.md) |
| 03 | Machine Learning | [Consultar entrega](docs/entregas/03_machine_learning.md) |
| 04 | Frontal y experiencia de usuario | [Consultar entrega](docs/entregas/04_diseno_frontal_ux.md) |

### Documentacion complementaria

- [Ampliacion V2 - Asistente inteligente de seleccion](docs/entregas/05_asistente_seleccion_ia.md)
- [Artefactos de demostracion](docs/demo/)

- [Flujo de navegacion](docs/mockups/flujo_navegacion.md)
- [Mockups y diseno UX](docs/mockups/diseno_ux.md)
- [Validacion integral](docs/evidencias/validacion_integral.txt)
- [Evaluacion final del modelo](reports/metrics/final_evaluation.json)
- [Analisis e incertidumbre](reports/metrics/model_analysis.json)
- [Trazabilidad MLflow](reports/metrics/mlflow_summary.json)

---

## 4. Evolucion de la propuesta

Durante la primera fase se estudiaron tres alternativas:

- SmartRecruit AI.
- SupplyVision AI.
- HealthPredict AI.

Se selecciono SmartRecruit AI y se redujo su alcance
para establecer un problema medible y evaluable.

La propuesta inicial contemplaba diferentes funcionalidades
de apoyo a la seleccion de personal.

La primera version se centro en el analisis retrospectivo
de procesos de seleccion asociados a ofertas del area
de desarrollo tecnologico.

Esta delimitacion permite profundizar en la metodologia,
la evaluacion temporal y las limitaciones del modelo.

SmartRecruit AI V2 incorpora posteriormente una capa
independiente de asistencia documental con IA generativa.

La ampliacion conserva las conclusiones cientificas
originales y recupera parte de la propuesta funcional
mediante una demostracion con perfiles ficticios.

---

## 5. Problema de Machine Learning

### Tipo de problema

Clasificacion binaria supervisada.

### Unidad de analisis

Proceso historico de seleccion asociado a una oferta
del area de desarrollo tecnologico.

### Variable objetivo

- Clase 1: avance registrado a entrevista o etapa posterior.
- Clase 0: proceso cerrado sin evidencia de dicho avance.

Los procesos sin resultado suficientemente conocido
se excluyen del entrenamiento supervisado.

La variable objetivo representa un resultado historico
del proceso, no la competencia profesional del candidato.

### Variables predictivas

| Variable | Descripcion |
|---|---|
| required_skills_count | Numero de habilidades requeridas |
| required_hard_skills_count | Numero de habilidades tecnicas |
| required_programming_count | Numero de lenguajes requeridos |
| required_tools_count | Numero de herramientas requeridas |
| required_experience_years | Experiencia requerida |
| contract_type | Tipo de contrato |
| expertise_count | Numero de areas de especializacion |
| job_age_days | Antiguedad aproximada de la oferta |

No se utilizan atributos individuales de los candidatos
como variables predictivas.

---

## 6. Fuente de datos

El proyecto utiliza Job Tracking History (JTH),
un conjunto de datos de investigacion sobre procesos
historicos de seleccion y recomendacion de empleo.

- [Dataset original en Zenodo](https://zenodo.org/records/21390581)
- [Repositorio original JTH](https://github.com/Aunsiels/JTH)
- [Publicacion cientifica](https://doi.org/10.1145/3773078.3831846)

### Caracteristicas

| Propiedad | Valor |
|---|---|
| Ambito geografico | Francia |
| Periodo historico | 2018-2025 |
| Version utilizada | 1.0 |
| Licencia del dataset | CC BY-NC 4.0 |
| Naturaleza | Datos historicos pseudonimizados |

El dataset presenta limitaciones relacionadas con
el registro historico, los atributos inferidos,
la cobertura de etiquetas y los cambios temporales.

Los datos originales no se redistribuyen en este
repositorio.

---

## 7. Arquitectura del proyecto

### Arquitectura integral actualizada

[Consultar el diagrama completo de arquitectura MLOps](docs/architecture/architecture.md)

La arquitectura actual incorpora ocho dominios:

| Dominio | Responsabilidad |
|---|---|
| Data Engineering | Adquisicion, calidad y capas Bronze, Silver y Gold |
| Machine Learning | Entrenamiento, evaluacion e incertidumbre |
| Aplicacion | Dashboard Streamlit y asistencia documental |
| LLMOps | Resiliencia y control de llamadas generativas |
| Monitoring | Metricas operativas, drift y alertas |
| Orquestacion | DAG, integridad y automatizacion |
| Infraestructura | Docker, GitHub Actions y pruebas |
| Gobernanza | Restricciones cientificas y supervision humana |

### Arquitectura cientifica original

    Fuente JTH - Zenodo
            |
            v
    Descarga y verificacion de integridad
            |
            v
    BRONZE - Datos originales
            |
            v
    SILVER - Limpieza y normalizacion
            |
            v
    GOLD - Poblacion y variables predictivas
            |
            v
    Particiones temporales
            |
            v
    Entrenamiento y optimizacion
            |
            v
    Evaluacion independiente
            |
            +---------------------+
            |                     |
            v                     v
    MLflow Tracking       Interpretabilidad
            |                     |
            +----------+----------+
                       |
                       v
              Informes agregados
                       |
                       v
              Dashboard Streamlit

La arquitectura separa la generacion de resultados
de su visualizacion.

El frontal puede ejecutarse utilizando los informes
publicados, sin descargar el dataset ni entrenar modelos.

---

## 8. Preparacion y calidad de datos

Se ha implementado una arquitectura Bronze, Silver y Gold.

| Capa | Responsabilidad |
|---|---|
| Bronze | Descarga, integridad y conservacion de origen |
| Silver | Limpieza, normalizacion y validacion |
| Gold | Poblacion analitica y variables predictivas |

### Construccion de la poblacion

| Concepto | Procesos |
|---|---:|
| Procesos de desarrollo | 12302 |
| Resultados etiquetados | 5153 |
| Resultados desconocidos | 7149 |
| Procesos finales Gold | 5150 |
| Clase positiva Gold | 809 |
| Clase negativa Gold | 4341 |

La cobertura inicial de etiquetas es del 41.89%.

La tasa positiva de Gold es del 15.71%.

![Distribucion de resultados](reports/figures/01_distribucion_resultados.png)

![Evolucion temporal](reports/figures/07_tasa_positiva_anual.png)

---

## 9. Metodologia experimental

Se han comparado cuatro algoritmos:

- Dummy Classifier.
- Logistic Regression.
- Random Forest.
- XGBoost.

Se utilizaron dos configuraciones de particion temporal
para estudiar el efecto de los periodos de entrenamiento
y validacion.

La configuracion seleccionada fue el experimento B.

| Conjunto | Procesos |
|---|---:|
| Entrenamiento | 2280 |
| Validacion | 1339 |
| Test | 860 |

El conjunto de test corresponde a procesos de 2025
y no se utilizo para seleccionar los hiperparametros.

Se realizaron 50 configuraciones de optimizacion.

La metrica principal de seleccion fue Average Precision,
debido al desequilibrio de clases.

### Modelo seleccionado

Random Forest.

| Hiperparametro | Valor |
|---|---|
| n_estimators | 200 |
| max_depth | 5 |
| min_samples_leaf | 25 |
| class_weight | None |
| random_state | 42 |

![Comparacion de modelos](docs/evidencias/frontal/03_comparacion_modelos.png)

---

## 10. Resultados finales

### Evaluacion temporal independiente

| Metrica | Random Forest | Baseline |
|---|---:|---:|
| Average Precision | 0.0966 | 0.0837 |
| ROC-AUC | 0.5454 | 0.5000 |
| Balanced Accuracy | 0.5105 | 0.5000 |
| Precision | 0.0989 | 0.0000 |
| Recall | 0.1250 | 0.0000 |
| F1 | 0.1104 | 0.0000 |
| Accuracy | 0.8314 | 0.9163 |
| Brier Score | 0.1710 | 0.1150 |

La mejora relativa de Average Precision es del 15.36%.

El modelo presenta una mejora descriptiva respecto al
baseline en determinadas metricas, pero no en todas.

Su capacidad discriminativa es limitada.

### Matriz de confusion

| Resultado | Procesos |
|---|---:|
| Verdaderos negativos | 706 |
| Falsos positivos | 82 |
| Falsos negativos | 63 |
| Verdaderos positivos | 9 |

![Matriz de confusion](reports/figures/09_matriz_confusion_test.png)

![Precision Recall](reports/figures/11_curva_precision_recall_test.png)

### Evaluacion de ofertas no vistas

Se evaluaron 642 procesos correspondientes a 47 ofertas
ausentes del entrenamiento y la validacion.

| Metrica | Resultado |
|---|---:|
| Average Precision | 0.1346 |
| Average Precision baseline | 0.1012 |
| ROC-AUC | 0.5721 |

Esta evaluacion complementaria no constituye una
validacion externa independiente.

---

## 11. Interpretabilidad e incertidumbre

Se utilizaron dos metodologias de importancia:

- Importancia interna de Random Forest.
- Importancia por permutacion.

Tambien se analizaron los resultados por tipo de contrato.

![Importancia por permutacion](reports/figures/14_permutation_importance.png)

Se realizaron 1000 iteraciones bootstrap agrupadas
por oferta para estimar la incertidumbre.

| Metrica | Estimacion | IC 95% |
|---|---:|---|
| Average Precision | 0.0966 | [0.0558, 0.1692] |
| ROC-AUC | 0.5454 | [0.4203, 0.6518] |
| Mejora absoluta AP | 0.0129 | [-0.0109, 0.0665] |

El intervalo de confianza de la mejora incluye el cero.

No existe evidencia estadistica concluyente de
superioridad frente al baseline.

La importancia de variables no implica causalidad.

![Incertidumbre estadistica](docs/evidencias/frontal/09_incertidumbre.png)

---

## 12. Trazabilidad experimental con MLflow

Se registraron retrospectivamente 59 ejecuciones:

| Categoria | Registros |
|---|---:|
| Experimentos iniciales | 8 |
| Optimizacion | 50 |
| Evaluacion final | 1 |
| Total | 59 |

El seguimiento incluye parametros, metricas,
informes y figuras agregadas.

No se registraron datos originales ni predicciones
individuales en MLflow.

![MLflow](docs/evidencias/mlflow_experimentos.png)

![Evaluacion MLflow](docs/evidencias/mlflow_evaluacion_final.png)

---

## 13. Aplicacion web

El MVP se ha desarrollado mediante Streamlit y Plotly.

### Modulos disponibles

| Modulo | Funcionalidad |
|---|---|
| Vision general | Indicadores y resumen ejecutivo |
| Analisis de datos | Preparacion, calidad y EDA |
| Machine Learning | Comparacion, optimizacion y evaluacion |
| Interpretabilidad | Variables, contratos e incertidumbre |
| IA responsable | Gobernanza, riesgos y Model Card |
| Asistente de seleccion | Analisis documental e IA generativa |
| Talent Pool | Gestion de documentos ficticios |

### Analisis de datos

![Analisis de datos](docs/evidencias/frontal/02_analisis_datos.png)

### Evaluacion de Machine Learning

![Evaluacion final](docs/evidencias/frontal/05_evaluacion_final.png)

### Interpretabilidad

![Interpretabilidad](docs/evidencias/frontal/07_importancia_variables.png)

### IA responsable

![IA responsable](docs/evidencias/frontal/13_evaluacion_preparacion.png)

---

### Asistente inteligente de seleccion

El asistente concentra cinco etapas de trabajo:

| Etapa | Funcionalidad |
|---|---|
| Job Description | Analisis estructurado de ofertas |
| Talent Discovery | Incorporacion y busqueda de documentos |
| Comparativa | Revision simultanea de evidencias |
| Interview Copilot | Resumen avanzado y entrevista |
| Gestion de vacantes | Persistencia y seguimiento documental |

### Arquitectura del asistente

    Oferta de empleo
            |
            v
    Analisis estructurado con Gemini
            |
            v
    Requisitos y terminos de busqueda
            |
            v
    Talent Pool SQLite
            |
            v
    Evidencias documentales por pagina
            |
            v
    Filtro de cobertura configurable
            |
            v
    Revision y comparativa humana
            |
            v
    Resumen avanzado y entrevista
            |
            v
    Informe PDF

### Cobertura documental

El umbral inicial es del 70%, configurable entre 0 y 100.

La cobertura representa la proporcion de requisitos
seleccionados para los que se localizan referencias
textuales en un documento.

No constituye una puntuacion de idoneidad,
probabilidad de exito ni recomendacion de contratacion.

### Talent Pool

La base de talento utiliza SQLite para conservar
metadatos y textos extraidos de documentos ficticios.

La deteccion de archivos duplicados utiliza SHA-256.

El lector admite documentos PDF de hasta 10 MB
y un maximo de 20 paginas.

### Informes profesionales

Los informes PDF pueden incluir resumen ejecutivo,
referencias documentales, requisitos pendientes,
entrevista personalizada y advertencias de uso.

La exportacion no requiere una llamada adicional
a Gemini.

[Documentacion tecnica completa](docs/entregas/05_asistente_seleccion_ia.md)

---

## 14. Tecnologias utilizadas

| Categoria | Tecnologias |
|---|---|
| Lenguaje | Python 3.12 |
| Ingenieria de datos | Pandas, NumPy, PyArrow |
| Machine Learning | Scikit-learn, XGBoost |
| Estadistica | SciPy |
| Visualizacion | Matplotlib, Seaborn, Plotly |
| Aplicacion web | Streamlit, CSS |
| Experimentacion | MLflow |
| Persistencia local | Parquet, JSON, Joblib, SQLite |
| Testing | Pytest, Streamlit AppTest |
| Control de versiones | Git, GitHub |
| IA generativa | Google Gemini, Google Gen AI SDK |
| Procesamiento documental | pypdf |
| Generacion de informes | ReportLab |
| Configuracion segura | python-dotenv |
| Deteccion de duplicados | SHA-256 |
| Contenerizacion | Docker, Docker Compose |
| Integracion continua | GitHub Actions |
| Calidad de codigo | Ruff, compileall |
| Cobertura | pytest-cov |
| Registro de modelos | MLflow Model Registry |
| Resiliencia generativa | Google Gen AI SDK, httpx |
| Monitorizacion | JSONL, logging, SciPy |
| Deteccion de drift | Kolmogorov-Smirnov, Total Variation |
| Orquestacion | Python DAG, pathlib, dataclasses |
| Automatizacion | PowerShell, Windows Task Scheduler |
| Concurrencia | msvcrt, fcntl |
| Arquitectura documentada | Mermaid |

Las dependencias se gestionan mediante:

- requirements.txt: dependencias principales.
- requirements-lock.txt: entorno Windows bloqueado.
- requirements-docker.txt: entorno Linux del contenedor.
- requirements-dev.txt: herramientas de calidad y pruebas.

---

## 15. Estructura del repositorio

    master-data-science-project-tfm/
        .streamlit/
            config.toml
        app/
            dashboard.py
            data_loader.py
            assets/
            components/
        data/
            bronze/
            silver/
            gold/
            recruitment/ (generado localmente)
        docs/
            entregas/
            evidencias/
            mockups/
            demo/
        models/
        notebooks/
        reports/
            figures/
            metrics/
        src/
            recruitment/
            monitoring/
            orchestration/
            model_quality_gate.py
            model_registry.py
            audit_registry.py
        tests/
            test_project.py
            test_frontend.py
            test_recruitment.py
        scripts/
            run_mlops_pipeline.ps1
            register_mlops_task.ps1
            unregister_mlops_task.ps1
        .github/
            workflows/
                quality-gate.yml
        Dockerfile
        docker-compose.yml
        .dockerignore
        ruff.toml
        requirements-docker.txt
        requirements-dev.txt
        .gitignore
        .env.example
        requirements.txt
        requirements-lock.txt
        README.md

Los directorios de datos y modelos se generan localmente.

Los informes agregados, figuras y documentos
se encuentran disponibles en el repositorio.

---

## 16. Instalacion y ejecucion rapida

### Requisitos

- Python 3.12.
- Git.
- Conexion a Internet para instalar dependencias.

### Clonar el repositorio

    git clone https://github.com/cesarrodriguezpablos-23/master-data-science-project-tfm.git

    cd master-data-science-project-tfm

### Crear entorno virtual

    python -m venv .venv

### Activar entorno en Windows PowerShell

    .\.venv\Scripts\Activate.ps1

### Activar entorno en Linux o macOS

    source .venv/bin/activate

### Instalar dependencias

Actualizar pip:

    python -m pip install --upgrade pip

Windows:

    python -m pip install -r requirements-lock.txt

Linux, utilizando las dependencias del contenedor:

    python -m pip install -r requirements-docker.txt

Herramientas de desarrollo:

    python -m pip install -r requirements-dev.txt

La instalacion nativa en Linux y macOS no dispone de
una validacion integral equivalente a Docker Linux.

### Configurar Gemini

Para utilizar las funcionalidades generativas,
crear una configuracion local desde la plantilla.

En Windows PowerShell:

    if (-not (Test-Path .env)) {
        Copy-Item .env.example .env
    }

Configurar dentro del archivo .env:

    GEMINI_API_KEY=TU_CLAVE_PRIVADA
    GEMINI_MODEL=gemini-3.5-flash
    GEMINI_FALLBACK_MODEL=gemini-3.5-flash-lite

El archivo .env esta excluido del control de versiones.

No publicar claves reales ni introducir datos
personales en el entorno de demostracion.

Las funcionalidades generativas requieren conexion
a Internet y acceso valido al proveedor.

El dashboard analitico original no necesita Gemini.

### Ejecutar el dashboard

    python -m streamlit run app/dashboard.py

Abrir en el navegador:

http://localhost:8501

Para visualizar el MVP no es necesario descargar
los datos originales ni entrenar los modelos.

El archivo de dependencias bloqueadas se ha generado
y validado en Windows con Python 3.12.10.

La ampliacion MLOps se ha validado en Windows y en
contenedores Linux con Python 3.12.10.

### Ejecutar mediante Docker

Crear previamente el archivo .env desde .env.example.

Para el entorno completo, disponer de los datos y modelos
locales generados mediante el pipeline cientifico.

    docker compose config --quiet
    docker compose build smartrecruit
    docker compose up -d
    docker compose ps

Abrir:

http://127.0.0.1:8510

Consultar el estado:

    docker compose logs --tail 50 smartrecruit

Detener el entorno:

    docker compose down

Docker utiliza una imagen multietapa, dependencias
bloqueadas, usuario no root y comprobacion de salud.

Los datos cientificos y modelos se montan en modo
de solo lectura. SQLite, registros operativos e
informes utilizan almacenamiento persistente.

No se incluyen credenciales en la imagen.

---

## 17. Reproducibilidad completa

Los siguientes comandos permiten reconstruir
el pipeline desde los datos originales.

IMPORTANTE: realizar la reconstruccion en una copia
independiente del proyecto. Algunos comandos regeneran
informes cientificos y modelos.

La orquestacion MLOps protege los ocho artefactos
originales mediante hashes SHA-256. Una reconstruccion
puede producir archivos con hashes diferentes.

No ejecutar el entrenamiento como parte de una
comprobacion operativa periodica.

### Fase 1 - Adquisicion y preparacion

    python src/download_data.py
    python src/inspect_data.py
    python src/audit_data.py
    python src/validate_cohort.py
    python src/build_silver.py
    python src/run_eda.py
    python src/build_gold.py

### Fase 2 - Machine Learning

    python src/audit_modelling.py
    python src/split_data.py
    python src/model_pipeline.py
    python src/train_models.py
    python src/tune_models.py
    python src/evaluate_final.py
    python src/analyze_model.py

### Fase 3 - Seguimiento experimental

    python src/track_experiments.py

Para consultar MLflow:

    mlflow ui --backend-store-uri sqlite:///mlflow.db --host 127.0.0.1 --port 5000

Abrir:

http://127.0.0.1:5000

La repeticion del registro retrospectivo puede
generar ejecuciones adicionales en MLflow.

### Fase 4 - Validacion y frontal

    python -m pytest tests -v

    python -m streamlit run app/dashboard.py

Los tiempos de ejecucion pueden variar segun
el hardware y el entorno utilizado.

---

## 18. Pruebas automatizadas

SmartRecruit AI V2 dispone actualmente de 598 casos
de prueba automatizados.

### Resultados de la ampliacion MLOps

| Entorno | Superadas | Omitidas | Fallidas |
|---|---:|---:|---:|
| Windows completo | 597 | 1 | 0 |
| Docker Linux completo | 595 | 3 | 0 |
| Docker limpio independiente | 565 | 3 | 0 |
| Orquestacion Windows | 172 | 1 | 0 |
| Orquestacion Docker Linux | 170 | 3 | 0 |

Las omisiones corresponden a diferencias de plataforma.

La suite independiente contiene 568 casos de prueba.
Los otros 30 requieren datos y modelos locales.

GitHub Actions ha validado los dos trabajos del
workflow actualizado en la ejecucion numero 6.

- Python quality and independent tests: correcto.
- Docker build and runtime validation: correcto.
- Duracion total: 3 minutos y 40 segundos.
- Artefactos generados: 2.

[Consultar GitHub Actions](https://github.com/cesarrodriguezpablos-23/master-data-science-project-tfm/actions)

### Resultados historicos del TFM original

La entrega original disponia de 124 pruebas superadas.
Se conserva a continuacion su desglose original.

| Suite | Pruebas superadas |
|---|---:|
| Datos, Machine Learning y frontal | 73 |
| Funcionalidades del asistente | 29 |
| Integracion SQLite y Gemini simulado | 10 |
| Validacion del contenido PDF | 6 |
| Validacion del lector PDF | 6 |
| Total | 124 |

Resultado observado en la validacion local:

    124 passed in 12.03s

Suite especifica del asistente:

    51 passed in 1.41s

Las pruebas cubren, entre otros aspectos:

- Calidad y estructura de datos.
- Particiones temporales.
- Prevencion de determinadas fugas de informacion.
- Consistencia de metricas.
- Navegacion del dashboard.
- Restricciones de acceso a informes.
- Cobertura documental.
- Persistencia SQLite.
- Deteccion de documentos duplicados.
- Busqueda y recuperacion de documentos.
- Validacion de respuestas generativas.
- Gestion de respuestas incorrectas.
- Generacion y contenido de informes PDF.
- Restricciones del lector de documentos.

### Ejecutar las pruebas del asistente

    python -m pytest tests/test_recruitment.py -v

### Ejecutar las pruebas del frontal

    python -m pytest tests/test_frontend.py -v

### Ejecutar todas las pruebas

    python -m pytest -q

La suite completa requiere generar previamente
los datos y modelos locales de las fases anteriores.

Las pruebas de integracion generativa utilizan
respuestas simuladas y no requieren una API key.

### Comprobaciones adicionales

    python -m ruff check .

    python -m pip check

    python -m compileall -q src app tests

Superar todas las pruebas ejecutadas no implica
una cobertura completa del codigo ni una
certificacion integral de seguridad.

[Validacion de la version original](docs/evidencias/validacion_integral.txt)

[Documentacion de validacion V2](docs/entregas/05_asistente_seleccion_ia.md)

---

## 19. Privacidad, etica e IA responsable

El proyecto aplica las siguientes restricciones:

- No utiliza atributos individuales como predictores.
- No publica datos originales de candidatos.
- El dashboard analitico no muestra perfiles individuales reales.
- El asistente utiliza exclusivamente perfiles ficticios.
- No genera rankings de candidatos.
- No automatiza decisiones de contratacion.
- No registra predicciones individuales en MLflow.
- No publica credenciales ni entornos virtuales.
- Excluye la base de talento local del control de versiones.
- Requiere confirmacion de uso ficticio para generar entrevistas.
- Utiliza referencias documentales verificables por el usuario.
- Mantiene la supervision humana.
- No interpreta la cobertura documental como idoneidad.
- Comunica expresamente la incertidumbre del modelo.

Estas medidas reducen riesgos, pero no garantizan
la ausencia de sesgos ni sustituyen una auditoria
legal, de seguridad o de equidad.

![Matriz de riesgos](docs/evidencias/frontal/11_matriz_riesgos.png)

![Model Card](docs/evidencias/frontal/12_model_card.png)

---

### Revision inicial de seguridad

Se analizaron 84 archivos textuales mediante patrones
habituales de credenciales.

No se detectaron coincidencias con los patrones
analizados.

Se verificaron las reglas de exclusion de archivos
de configuracion y bases de datos locales.

Se inspeccionaron los tres curriculums ficticios
y un fragmento del informe PDF de demostracion.

Estas comprobaciones no sustituyen una auditoria
integral de seguridad, privacidad o equidad.

---

## 20. Limitaciones

- Capacidad predictiva limitada.
- Desequilibrio de clases.
- Cobertura incompleta de etiquetas.
- Cambio temporal en los resultados historicos.
- Posibles sesgos del proceso de seleccion.
- Incertidumbre de los atributos inferidos.
- Ausencia de historicos completos de atributos.
- Ausencia de validacion externa independiente.
- Ausencia de auditoria formal de equidad.
- Ausencia de estudios de usabilidad externos.
- Ausencia de auditoria formal de accesibilidad.
- Posibles errores en respuestas generativas.
- Dependencia de la disponibilidad de Gemini.
- Ausencia de OCR.
- Busqueda basada en coincidencias textuales.
- Ausencia de evaluacion generativa externa.
- Restriccion a perfiles ficticios.

La ausencia de atributos individuales en el modelo
no garantiza que las decisiones historicas esten
libres de sesgos.

---

## 21. Evaluacion de preparacion

| Ambito | Estado |
|---|---|
| Investigacion academica | GO |
| Pipeline reproducible | Implementado |
| Evaluacion temporal | Completada |
| Trazabilidad experimental | Implementada |
| Frontal interactivo | Implementado |
| Pruebas automatizadas | 598 casos |
| Docker | Validado |
| Integracion continua | Validada |
| Model Registry | Version academica registrada |
| Monitoring y Data Drift | Implementados |
| Orquestacion | Validada en Windows y Linux |
| Scheduler bajo demanda | Validado |
| Disparo horario automatico | Pendiente de observacion |
| Quality Gate cientifico | 2 de 4 criterios |
| Asistente generativo | Implementado |
| Talent Pool SQLite | Implementado |
| Informes PDF | Implementados |
| Demostracion con perfiles ficticios | GO |
| Validacion externa | Pendiente |
| Uso operativo en contratacion | NO-GO |
| Despliegue en produccion | No aprobado |

La conclusion metodologica del proyecto es que
los resultados disponibles no justifican utilizar
el modelo para decisiones individuales de contratacion.

---

## 22. Trabajo futuro

Las siguientes lineas se plantean como posibles
ampliaciones de la investigacion:

1. Mejorar la cobertura de etiquetas.
2. Obtener atributos con trazabilidad temporal.
3. Evaluar nuevas variables de las ofertas.
4. Comparar atributos manuales e inferidos.
5. Ampliar las evaluaciones con particiones agrupadas.
6. Investigar tecnicas de calibracion.
7. Realizar validaciones externas.
8. Evaluar formalmente equidad y privacidad.
9. Realizar estudios de usabilidad y accesibilidad.
10. Evaluar sistematicamente las respuestas generativas.
11. Medir precision y exhaustividad documental.
12. Investigar resistencia a prompt injection.
13. Incorporar OCR y mejorar la recuperacion documental.

Estas actuaciones no forman parte de las
funcionalidades actualmente validadas.

---

## 23. Conclusion

SmartRecruit AI V2 demuestra el desarrollo integral
de un proyecto de Ciencia de Datos e IA, desde
la definicion del problema hasta la construccion
de un prototipo web funcional.

El proyecto integra:

- Ingenieria de datos.
- Analisis exploratorio.
- Machine Learning.
- Optimizacion de hiperparametros.
- Evaluacion temporal.
- Interpretabilidad.
- Incertidumbre estadistica.
- Trazabilidad experimental.
- Desarrollo de interfaces.
- Pruebas automatizadas.
- Gobernanza de IA.
- Inteligencia artificial generativa.
- Procesamiento documental.
- Persistencia SQLite.
- Entrevistas personalizadas.
- Generacion de informes PDF.

El principal resultado cientifico es que las
caracteristicas disponibles ofrecen una senal
predictiva limitada sobre los resultados historicos
de los procesos de seleccion.

El valor del proyecto reside en la metodologia,
la reproducibilidad, la transparencia y la capacidad
de comunicar tanto los resultados como sus limites.

La segunda version complementa la investigacion
mediante un asistente documental funcional.

La ampliacion MLOps incorpora contenerizacion,
integracion continua, resiliencia generativa, registro
de modelos, monitorizacion y automatizacion.

El proyecto evoluciona desde un prototipo academico
hacia una infraestructura experimental reproducible
con controles operativos y cientificos.

La ampliacion no demuestra una mejora de la capacidad
predictiva del modelo original.

La decision final es GO para demostracion academica
con perfiles ficticios y NO-GO para contratacion real
o despliegue en produccion.

---

## 24. Infraestructura MLOps y LLMOps

[Consultar el manual de instalacion y reproduccion](docs/mlops/reproduction_guide.md)

[Consultar la documentacion tecnica completa MLOps](docs/mlops/technical_documentation.md)

### 24.1. Docker y reproducibilidad

La aplicacion dispone de una imagen multietapa basada
en Python 3.12.10, dependencias bloqueadas, usuario
no privilegiado y comprobacion de salud.

Se ha validado la persistencia de SQLite y de los
informes generados por los pipelines.

[Consultar evidencias Docker](docs/evidencias/mlops/01_docker/validacion.txt)

### 24.2. Resiliencia generativa

El cliente LLM centraliza las llamadas a Gemini.

Incluye:

- Modelo principal y modelo alternativo configurable.
- Reintentos limitados con espera exponencial.
- Gestion de errores HTTP y de transporte.
- Presupuesto compartido de llamadas.
- Registro sanitizado de operaciones.
- Medicion de latencia por intento.

La resiliencia operativa no garantiza la exactitud
semantica de las respuestas generativas.

[Consultar validacion LLMOps](docs/evidencias/mlops/02_llmops/validacion.txt)

[Consultar pruebas reales del proveedor](docs/evidencias/mlops/02_llmops/validaciones_reales.md)

### 24.3. Integracion continua

GitHub Actions ejecuta dos trabajos dependientes:

1. Calidad Python, compilacion y pruebas independientes.
2. Construccion y validacion del contenedor Docker.

La validacion no requiere credenciales, datos Gold,
modelos entrenados ni bases de datos privadas.

El proyecto no dispone de despliegue automatico
a un entorno productivo.

[Consultar evidencias CI](docs/evidencias/mlops/03_ci_cd/validacion.md)

### 24.4. MLflow Model Registry

| Propiedad | Valor |
|---|---|
| Modelo | SmartRecruit_AI_RandomForest |
| Version | 1 |
| Alias | academic_reference |
| Estado tecnico | READY |
| Trazabilidad | 59 ejecuciones retrospectivas |
| Uso autorizado | Investigacion academica |
| Despliegue productivo | NO-GO |

Se ha comprobado la integridad del modelo y la
equivalencia de sus predicciones sobre ejemplos
sinteticos antes y despues del registro.

El estado READY no constituye una autorizacion
de despliegue productivo.

[Consultar evidencias Model Registry](docs/evidencias/mlops/04_model_registry/validacion.md)

### 24.5. Scientific Quality Gate

| Criterio | Resultado |
|---|---|
| Average Precision superior al baseline | Superado |
| Limite inferior del IC de mejora superior a cero | No superado |
| ROC-AUC superior a 0.5 | Superado |
| Brier Score igual o inferior al baseline | No superado |

Resultado: 2 de 4 criterios.

No se autoriza el uso del modelo para decisiones
reales de contratacion.

### 24.6. Monitoring y Data Drift

La infraestructura registra eventos operativos
sanitizados y genera indicadores agregados:

- Tasa de errores.
- Tasa de reintentos.
- Uso del modelo alternativo.
- Latencia media y percentiles.
- Distribucion por modelo y operacion.

El analisis historico utiliza las particiones del
experimento B como referencia.

| Comparacion | Variables con drift |
|---|---:|
| Train frente a validacion | 4 de 8 (50%) |
| Train frente a test | 5 de 8 (62.5%) |

| Particion | Tasa positiva |
|---|---:|
| Entrenamiento | 27.94% |
| Validacion | 6.12% |
| Test | 8.37% |

El drift historico no demuestra concept drift
ni constituye un incidente de produccion.

Las alertas requieren interpretacion humana.

Ejecutar monitorizacion:

    python -m src.monitoring.pipeline

[Consultar evidencias de monitorizacion](docs/evidencias/mlops/05_monitoring/validacion.md)

### 24.7. Orquestacion y automatizacion

El motor DAG ejecuta cuatro tareas:

1. Validacion inicial de integridad.
2. Monitorizacion.
3. Scientific Quality Gate.
4. Verificacion final de integridad.

Las tareas dependientes de una tarea fallida
se omiten de manera controlada.

Ejecutar en Windows:

    python -m src.orchestration.pipeline

Ejecutar en Docker:

    docker compose exec -T smartrecruit python -m src.orchestration.pipeline

| Codigo de salida | Significado |
|---|---|
| 0 | Ejecucion tecnica completada |
| 1 | Fallo de ejecucion o infraestructura |
| 2 | Ejecucion bloqueada por concurrencia |

La finalizacion tecnica no implica aprobacion
cientifica del modelo.

El programador de Windows permite configurar
una ejecucion diaria a las 06:00, modificable.

    powershell -NoProfile -File scripts/register_mlops_task.ps1

La ejecucion bajo demanda se ha validado.
El disparo horario automatico no se ha observado.

No ejecutar simultaneamente la orquestacion
desde Windows y Docker: el bloqueo cruzado
entre ambos entornos no esta validado.

[Consultar evidencias de orquestacion](docs/evidencias/mlops/06_orchestration/validacion.md)

### 24.8. Proteccion de la entrega original

La entrega original se conserva mediante la etiqueta:

    v2.0-tfm-final

Commit original:

    9a1f7da2af57f4d5714c58d4df6abc87244218da

La ampliacion verifica ocho artefactos mediante SHA-256:

- Dataset Gold.
- Modelo Random Forest seleccionado.
- Seis informes cientificos originales.

La ampliacion no modifica las conclusiones
cientificas ni demuestra una mejora predictiva.

### 24.9. Limitaciones operativas

- No existe despliegue productivo autorizado.
- No existe servicio distribuido de orquestacion.
- No existe reentrenamiento automatico.
- No existe promocion automatica de modelos.
- No se ha validado el bloqueo cruzado Windows-Linux.
- El Scheduler depende del equipo y de la sesion.
- No existe auditoria externa integral de seguridad.
- No existe evaluacion generativa externa.
- No existe validacion de carga en produccion.

## 25. Referencias y atribucion

Romero, J., Millet, Y. y Behar, E. (2026).

JTH: A Dataset for Evaluating Cold-Start and Temporal
Dynamics in Job Recommendation.

ACM RecSys 2026.

DOI: https://doi.org/10.1145/3773078.3831846

Dataset: https://zenodo.org/records/21390581

Licencia de los datos: CC BY-NC 4.0.

La licencia del dataset no implica automaticamente
una licencia equivalente para el codigo del proyecto.

---

## Autor

**Cesar Rodriguez Pablos**

Master en Data Science e Inteligencia Artificial

[GitHub](https://github.com/cesarrodriguezpablos-23)

---

**SmartRecruit AI V2 | TFM 2026**

Proyecto academico de Ciencia de Datos e Inteligencia Artificial.

Desarrollado con criterios de reproducibilidad,
transparencia y responsabilidad.

---

[Consultar la auditoria de seguridad y calidad](docs/evidencias/mlops/07_security/security_audit.md)

[Consultar la validacion integral MLOps](docs/evidencias/mlops/08_final_validation/validation.md)

## Python Packaging and Distribution

SmartRecruit AI V2 includes an installable Python package
with five console entry points, centralized workspace
configuration and independent installation validation.

- Package version: 2.1.0.
- Distribution formats: Wheel and Source Distribution.
- Full local test suite: 629 passed, 1 skipped.
- Global local coverage: 54.39%.
- Independent local coverage: 52.47%.
- Scientific deployment decision: NO-GO.

See the [Python Packaging technical guide](docs/mlops/python_packaging.md)
and [validation evidence](docs/evidencias/mlops_maturity/02_packaging/packaging_validation.json).

---

## Licensing, Contribution and Security

SmartRecruit AI V2 maintains a documented governance
framework covering software licensing, scientific
integrity, collaboration and security.

### Software licensing

The original software code owned by the project author
is distributed under the MIT License.

- [MIT License](LICENSE)
- [Legal notices and third-party attribution](NOTICE.md)

The MIT License does not grant rights over the original
JTH dataset, derived data, trained models or third-party
resources.

The JTH dataset remains subject to CC BY-NC 4.0
and its documented restrictions.

### Contribution guidelines

The project follows a structured development workflow
based on feature branches, automated testing,
continuous integration and scientific integrity.

See [CONTRIBUTING.md](CONTRIBUTING.md) for:

- Development environment configuration.
- Git and pull request workflow.
- Automated testing requirements.
- Minimum test coverage of 51 percent.
- MLOps and LLMOps governance.
- Data protection and licensing requirements.

### Security policy

See [SECURITY.md](SECURITY.md) for:

- Responsible vulnerability reporting.
- Credential management.
- Data protection.
- Generative AI security.
- Model artifact security.
- Container and dependency security.
- Incident response procedures.

### Python distribution metadata

The Python package declares MIT using the SPDX
license identifier in pyproject.toml.

The distribution configuration includes LICENSE
and NOTICE.md as package license files.

The source distribution configuration also includes
the contribution guide and security policy.

Restricted datasets, trained model binaries,
credentials and local databases remain excluded.

### Scientific and operational governance

Software licensing and technical quality validation
do not imply scientific suitability for production
recruitment.

The original scientific deployment decision remains
NO-GO.

Human supervision remains essential.

The original academic results and conclusions
are preserved.

The project does not authorize autonomous employment
decisions or automatic production model promotion.
## Reproducible Exploratory Data Analysis

SmartRecruit AI V2 includes an executed Jupyter
notebook reproducing the original exploratory data
analysis and temporal partitioning experiments.

### Notebook and validation evidence

- [Executed EDA notebook](notebooks/01_smartrecruit_eda.ipynb)
- [Technical validation](docs/evidencias/mlops_maturity/04_eda/validacion.md)
- [Machine-readable evidence](docs/evidencias/mlops_maturity/04_eda/eda_validation.json)

| Validation indicator | Result |
|---|---:|
| Analytical sections | 19 |
| Executed code cells | 16/16 |
| Generated figures | 13 |
| Scientific checks passed | 11/11 |
| Execution errors | 0 |
| Verified original datasets | 4/4 |
| Unresolved automated privacy findings | 0 |

The notebook includes saved outputs for direct
inspection without requiring local execution.

Re-execution requires the original datasets and
the project Python environment.

The analysis preserves the original scientific
results and the NO-GO deployment decision.

The notebook was validated locally. Automated
privacy checks and representative visual inspection
do not constitute an exhaustive privacy assessment.

## Academic Model Serving with FastAPI

SmartRecruit AI V2 includes an independent academic
REST API for its original Random Forest reference model.

Features:

- FastAPI and typed Pydantic contracts.
- Single and bounded batch inference.
- Model SHA256 verification and readiness checks.
- Swagger UI and OpenAPI documentation.
- Privacy-preserving telemetry and latency metrics.
- Optional restricted Docker Compose service.
- 254 independent serving tests passed in Docker.
- 99.29% serving statement coverage.
- 56.96% independent global coverage.

Synthetic benchmark validation processed 10200
records across 780 measured requests in
Windows and Docker without measured request failures.

The API is restricted to controlled academic experiments.
The original scientific deployment decision remains
**NO-GO** for real recruitment and production use.

See:

- [Model serving documentation](docs/mlops/model_serving.md)
- [Validation evidence](docs/evidencias/mlops_maturity/05_serving/validacion.md)

## MLOps Maturity - Model Registry and Lifecycle

This extension strengthens academic model governance,
historical lineage, scientific model comparison and
controlled model lifecycle management.

### Registry components

| Component | Responsibility |
|---|---|
| Baseline Registry | Retrospective baseline registration |
| Champion/Challenger | Scientific model comparison |
| Promotion Policy | Controlled promotion assessment |
| Registry Lifecycle | Synthetic promotion and rollback |

### Registered academic models

| Model | Version | Alias |
|---|---:|---|
| SmartRecruit_AI_DummyBaseline | 1 | academic_baseline |
| SmartRecruit_AI_RandomForest | 1 | academic_reference |

Both models are registered for academic research only.

### Scientific governance

The Random Forest challenger improves Average Precision
by 15.36 percent relative to the baseline, but its Brier
Score deteriorates by 48.67 percent.

The bootstrap confidence interval includes zero.

- Scientific quality criteria satisfied: 2 of 4.
- Academic promotion: REJECTED.
- Academic reference recommendation: Dummy Baseline.
- Production deployment: NO-GO.
- Automatic promotion: disabled.
- Human review: required.
- Automated recruitment decisions: not authorized.

### Controlled lifecycle demonstration

A separate synthetic MLflow registry demonstrates:

- Explicit manual promotion approval.
- Version consistency validation.
- Rejection of stale transitions.
- Promotion from version 1 to version 2.
- Rollback from version 2 to version 1.
- Restoration of original synthetic predictions.
- Traceable lifecycle events.

Scientific model aliases remain unchanged.

This demonstration does not implement production-grade
authentication, authorization or atomic concurrent promotion.

### Validation results

| Suite | Passed | Failed | Skipped | Coverage |
|---|---:|---:|---:|---:|
| Model Registry | 336 | 0 | 0 | 100.00% |
| Full project | 1219 | 0 | 1 | 62.16% |
| Independent project | 1188 | 0 | 1 | 60.57% |
| Docker Registry | 335 | 0 | 0 | Not measured |

The four new registry modules cover 402 of 402 statements.

Both independent CI suites contain 30 test files.

Local validation and Docker registry validation passed.
Remote execution of the updated workflow is pending
at the time of this report.

### Integrity and reproducibility

An unintended MLflow tracking run created during testing
was investigated and recovered through a validated
SQLite recovery copy.

The historical logical records were preserved, although
the original pre-incident byte-level checksum was not
restored.

The recovered database remained unchanged throughout
subsequent validation.

Original scientific models and evaluation reports were
not replaced by this extension.

### Documentation and evidence

- [Model Registry architecture](docs/mlops/model_registry.md)
- [Validation report](docs/evidencias/mlops_maturity/06_model_registry/validacion.md)
- [Validation summary](docs/evidencias/mlops_maturity/06_model_registry/validation_summary.json)
- [Promotion assessment](docs/evidencias/mlops_maturity/06_model_registry/promotion_assessment.json)
- [Synthetic lifecycle evidence](docs/evidencias/mlops_maturity/06_model_registry/lifecycle_validation.json)
- [MLflow incident recovery](docs/evidencias/mlops_maturity/06_model_registry/incident_recovery.md)
- [Evidence integrity manifest](docs/evidencias/mlops_maturity/06_model_registry/evidence_manifest.json)
- [EDA notebook maintenance](docs/evidencias/mlops_maturity/04_eda/notebook_correction.json)

## Advanced LLMOps maturity

SmartRecruit AI includes versioned prompts, structured
LLM telemetry, configurable token cost estimation and
deterministic generative quality evaluation.

| Capability | Implementation |
|---|---|
| Prompt versioning | Semantic versions and SHA256 |
| Request tracing | Request IDs, retries and fallback |
| Usage monitoring | Token counts and estimated costs |
| Event compatibility | Schemas 1.0.0 and 1.1.0 |
| Generative evaluation | Six deterministic controls |
| Automated testing | 75 new LLMOps tests |
| Global local coverage | 67.00% |
| New LLMOps module coverage | 100% |

Evaluation uses synthetic fixtures and does not authorize
automated hiring decisions or production deployment.

Detailed documentation and validation evidence:

- [LLMOps documentation](docs/evidencias/mlops_maturity/09_llmops/validacion.md)
- [Validation summary](docs/evidencias/mlops_maturity/09_llmops/validation-summary.json)

## Public distribution - SmartRecruit AI 2.2.0

SmartRecruit AI is available through two public distribution channels:

- [PyPI](https://pypi.org/project/smartrecruit-ai/2.2.0/)
- [Docker Hub](https://hub.docker.com/r/cesarrodriguezpablos/smartrecruit-ai)

### Python installation

Requires Python 3.12.

```bash
pip install smartrecruit-ai==2.2.0
smartrecruit --help
```

The Python dashboard requires an authorized external workspace.

### Docker installation

```bash
docker pull cesarrodriguezpablos/smartrecruit-ai:2.2.0
docker run --rm -p 127.0.0.1:8510:8510 --cap-drop ALL --security-opt no-new-privileges:true cesarrodriguezpablos/smartrecruit-ai:2.2.0
```

Open http://localhost:8510 in your browser.

### Release validation

- PyPI wheel and source distribution SHA256 verified.
- Docker Hub remote image digest verified.
- Non-root container execution (UID 10001).
- 84 application files audited.
- Dependency consistency check passed.
- Seven dashboard sections passed initial rendering tests.
- Container health and HTTP endpoints validated.

### Distribution limitations

The public Docker image excludes scientific datasets,
trained models, reports and API credentials.

Scientific pages require authorized external resources.
Live Gemini operations require additional configuration
and were not tested in the public image.

The scientific deployment decision remains NO-GO.
This release is intended for academic research,
not production recruitment or autonomous hiring decisions.

Release evidence:

[Publication validation](docs/evidencias/mlops_maturity/10_training_lineage/release-publication.json)


## SmartRecruit AI 2.3.0 - Public distribution

### Release status

Version 2.3.0 is prepared for public distribution.
Publication verification is pending.

### Python installation after publication

Requires Python 3.12.

    pip install smartrecruit-ai==2.3.0
    smartrecruit --public

The public dashboard uses an independent local workspace.
The academic CLI remains available with SMARTRECRUIT_HOME.

### Docker installation after publication

    docker pull cesarrodriguezpablos/smartrecruit-ai:2.3.0
    docker run --rm -p 127.0.0.1:8510:8510 --cap-drop ALL --security-opt no-new-privileges:true cesarrodriguezpablos/smartrecruit-ai:2.3.0

Open http://localhost:8510 in your browser.

### Public dashboard

- Overview.
- Data analysis.
- Machine learning.
- Interpretability.
- Responsible AI.
- Recruitment assistant.
- Talent pool.

The release candidate includes nine aggregate scientific
reports and fifteen figures from the original research.

These resources represent historical research results,
not newly trained models or live evaluation results.

Raw datasets, trained models, private databases and
API credentials are excluded from public distribution.

### Documentary evidence evaluation

- Six synthetic development CVs.
- Four additional synthetic holdout CVs.
- Development F1-score: 100%.
- Synthetic holdout F1-score: 95.83%.
- Two false positives remain in the holdout.

See [Documentary evaluation](docs/evaluacion_documental/README.md).

### Research provenance and governance

The scientific resources originate from research using
the JTH dataset, licensed under CC BY-NC 4.0.

Dataset source:
https://doi.org/10.5281/zenodo.21390581

See NOTICE.md for attribution and licensing conditions.

Redistribution of derived scientific resources remains
subject to applicable third-party rights.

The scientific deployment decision remains NO-GO.
No autonomous hiring or production recruitment is authorized.
