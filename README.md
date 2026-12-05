# SmartRecruit AI

### Research Analytics | Data Science & Artificial Intelligence

![Python](https://img.shields.io/badge/Python-3.12-3776AB)
![Streamlit](https://img.shields.io/badge/Streamlit-Dashboard-FF4B4B)
![Machine Learning](https://img.shields.io/badge/Machine%20Learning-Scikit--learn-F7931E)
![MLflow](https://img.shields.io/badge/MLflow-59%20runs-0194E2)
![Tests](https://img.shields.io/badge/Tests-71%20passed-success)
![Status](https://img.shields.io/badge/Status-Academic%20MVP-0D9488)
![Production](https://img.shields.io/badge/Production-NO--GO-red)

**Autor:** Cesar Rodriguez Pablos

**Programa:** Master en Data Science e Inteligencia Artificial

**Proyecto:** Trabajo Final de Master

**Ano:** 2026

**Version:** 1.0.0-academic

---

## 1. Presentacion del proyecto

SmartRecruit AI es un prototipo funcional de Ciencia de Datos
e Inteligencia Artificial orientado al analisis retrospectivo
de procesos historicos de seleccion en el sector tecnologico.

El proyecto integra ingenieria de datos, analisis exploratorio,
Machine Learning, interpretabilidad, trazabilidad experimental
y una aplicacion web interactiva.

Su finalidad es estudiar si las caracteristicas disponibles
de las ofertas de empleo permiten identificar patrones
asociados al avance historico de los procesos de seleccion.

El producto esta destinado a analistas, investigadores y
evaluadores tecnicos.

No constituye un sistema de seleccion automatizada de personal.

> Uso exclusivo de investigacion academica.
> El modelo no esta aprobado para decisiones de contratacion.

![SmartRecruit AI](docs/evidencias/frontal/01_vision_general.png)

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
| Pruebas automatizadas superadas | 71 |
| Modulos del frontal | 5 |
| Figuras analiticas | 15 |
| Capturas del frontal | 14 |

---

## 3. Entregas oficiales

El proyecto se ha desarrollado de manera incremental
mediante cuatro entregas academicas.

| Entrega | Contenido | Documento |
|---|---|---|
| 01 | Ideas y propuesta de producto | [Consultar entrega](docs/entregas/01_ideas_producto.md) |
| 02 | Datos y preparacion | [Consultar entrega](docs/entregas/02_datos_y_preparacion.md) |
| 03 | Machine Learning | [Consultar entrega](docs/entregas/03_machine_learning.md) |
| 04 | Frontal y experiencia de usuario | [Consultar entrega](docs/entregas/04_frontal_ux.md) |

### Documentacion complementaria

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

El proyecto definitivo se centra exclusivamente en el
analisis retrospectivo de procesos de seleccion asociados
a ofertas del area de desarrollo tecnologico.

Esta delimitacion permite profundizar en la metodologia,
la evaluacion temporal y las limitaciones del modelo.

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

### Analisis de datos

![Analisis de datos](docs/evidencias/frontal/02_analisis_datos.png)

### Evaluacion de Machine Learning

![Evaluacion final](docs/evidencias/frontal/05_evaluacion_final.png)

### Interpretabilidad

![Interpretabilidad](docs/evidencias/frontal/07_importancia_variables.png)

### IA responsable

![IA responsable](docs/evidencias/frontal/13_evaluacion_preparacion.png)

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

Las versiones concretas de las dependencias se
encuentran en requirements-lock.txt.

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
        docs/
            entregas/
            evidencias/
            mockups/
        models/
        notebooks/
        reports/
            figures/
            metrics/
        src/
        tests/
            test_project.py
            test_frontend.py
        .gitignore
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

    python -m pip install --upgrade pip

    python -m pip install -r requirements-lock.txt

### Ejecutar el dashboard

    python -m streamlit run app/dashboard.py

Abrir en el navegador:

http://localhost:8501

Para visualizar el MVP no es necesario descargar
los datos originales ni entrenar los modelos.

El archivo de dependencias bloqueadas se ha generado
y validado en Windows con Python 3.12.10.

La compatibilidad completa con otros sistemas operativos
no se ha verificado experimentalmente.

---

## 17. Reproducibilidad completa

Los siguientes comandos permiten reconstruir
el pipeline desde los datos originales.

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

El proyecto dispone de 71 pruebas automatizadas.

| Suite | Pruebas superadas |
|---|---:|
| Datos y Machine Learning | 30 |
| Frontal y funcionalidad | 41 |
| Total | 71 |

Resultado observado en la validacion local:

    71 passed in 10.94s

Las pruebas verifican:

- Calidad y estructura de los datos.
- Definicion de la variable objetivo.
- Particiones temporales.
- Disponibilidad temporal de etiquetas.
- Prevencion de determinadas fugas de informacion.
- Funcionamiento de los pipelines.
- Consistencia de metricas.
- Reproduccion de resultados del modelo.
- Navegacion del dashboard.
- Renderizado de los cinco modulos.
- Interacciones y filtros.
- Restricciones de acceso a informes.
- Comunicacion de incertidumbre y limitaciones.

### Ejecutar solo las pruebas del frontal

    python -m pytest tests/test_frontend.py -v

### Ejecutar todas las pruebas

    python -m pytest tests -v

La suite completa requiere generar previamente
los datos y modelos locales.

### Comprobaciones adicionales

    python -m pip check

    python -m compileall -q src app tests

[Evidencia completa de validacion](docs/evidencias/validacion_integral.txt)

---

## 19. Privacidad, etica e IA responsable

El proyecto aplica las siguientes restricciones:

- No utiliza atributos individuales como predictores.
- No publica datos originales de candidatos.
- No muestra perfiles individuales.
- No genera rankings de candidatos.
- No automatiza decisiones de contratacion.
- No registra predicciones individuales en MLflow.
- No publica credenciales ni entornos virtuales.
- Comunica expresamente la incertidumbre del modelo.

Estas medidas reducen riesgos, pero no garantizan
la ausencia de sesgos ni sustituyen una auditoria
legal, de seguridad o de equidad.

![Matriz de riesgos](docs/evidencias/frontal/11_matriz_riesgos.png)

![Model Card](docs/evidencias/frontal/12_model_card.png)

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
| Pruebas automatizadas | 71 superadas |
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

Estas actuaciones no forman parte de las
funcionalidades actualmente validadas.

---

## 23. Conclusion

SmartRecruit AI demuestra el desarrollo integral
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

El principal resultado cientifico es que las
caracteristicas disponibles ofrecen una senal
predictiva limitada sobre los resultados historicos
de los procesos de seleccion.

El valor del proyecto reside en la metodologia,
la reproducibilidad, la transparencia y la capacidad
de comunicar tanto los resultados como sus limites.

---

## 24. Referencias y atribucion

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

**SmartRecruit AI | TFM 2026**

Proyecto academico de Ciencia de Datos e Inteligencia Artificial.

Desarrollado con criterios de reproducibilidad,
transparencia y responsabilidad.
