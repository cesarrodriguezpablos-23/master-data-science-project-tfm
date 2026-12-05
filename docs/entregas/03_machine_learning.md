# SmartRecruit AI - Entrega 03: Machine Learning

**Autor:** Cesar Rodriguez Pablos

**Master:** Data Science & Artificial Intelligence

**Fecha:** 5 de diciembre de 2026

**Proyecto:** SmartRecruit AI

---

## 1. Resumen ejecutivo

SmartRecruit AI es un proyecto academico de analisis retrospectivo de procesos de seleccion de personal en el sector del desarrollo de software.

El objetivo de esta tercera entrega es construir, comparar y evaluar modelos de aprendizaje automatico capaces de identificar patrones asociados al avance historico de los procesos de seleccion.

El sistema no evalua la calidad profesional de los candidatos, no realiza rankings individuales y no automatiza decisiones de contratacion.

Se han desarrollado cuatro familias de modelos, dos estrategias de particion temporal, 50 pruebas de optimizacion, una evaluacion independiente, un analisis de interpretabilidad y un sistema de registro experimental mediante MLflow.

La evaluacion muestra una capacidad predictiva limitada. Por tanto, el modelo se considera exclusivamente un prototipo de investigacion academica.

## 2. Definicion del problema

El problema se formula como una clasificacion binaria supervisada.

La unidad de observacion es un proceso historico asociado a una oferta de desarrollo de software.

La variable objetivo representa si existe evidencia registrada de que el proceso alcanzo una entrevista o una etapa posterior.

- Clase 1: entrevista o etapa posterior registrada.
- Clase 0: proceso finalizado sin evidencia de entrevista.
- Resultado indeterminado: proceso sin evidencia suficiente para asignar una etiqueta fiable.

Los resultados indeterminados se excluyen del entrenamiento supervisado.

La variable objetivo no representa la competencia profesional, el talento ni la idoneidad de una persona.

## 3. Dataset de modelado

Se utiliza la capa Gold construida durante la segunda entrega.

| Indicador | Valor |
|---|---:|
| Procesos originales de desarrollo | 12.302 |
| Resultados indeterminados excluidos | 7.149 |
| Procesos excluidos por falta de fecha inicial | 3 |
| Observaciones finales | 5.150 |
| Clase positiva | 809 |
| Clase negativa | 4.341 |
| Proporcion positiva | 15,71 % |
| Variables predictoras | 8 |

El conjunto de datos presenta un importante desequilibrio de clases.

La exactitud por si sola no constituye una medida suficiente de calidad predictiva.

## 4. Ingenieria de variables

| Variable | Descripcion |
|---|---|
| required_skills_count | Numero de competencias registradas en la oferta |
| required_hard_skills_count | Numero de competencias tecnicas inferidas |
| required_programming_count | Numero de lenguajes de programacion requeridos |
| required_tools_count | Numero de herramientas tecnologicas requeridas |
| required_experience_years | Experiencia profesional requerida |
| contract_type | Tipo de contrato |
| expertise_count | Numero de areas de especializacion |
| job_age_days | Antiguedad de la oferta al inicio observado del proceso |

Se utilizan exclusivamente caracteristicas relacionadas con la oferta y su contexto temporal.

No se incorporan atributos personales de los candidatos, identificadores, nacionalidad, sexo, edad ni resultados posteriores como variables predictoras.

Las variables inferidas mediante modelos de lenguaje pueden contener errores y no existe una garantia completa de disponibilidad historica de todas las caracteristicas.

## 5. Prevencion de fugas de informacion

Se han aplicado las siguientes medidas:

- Exclusion de identificadores como predictores.
- Exclusion de fechas de resultados y etapas posteriores.
- Separacion cronologica de entrenamiento, validacion y prueba.
- Comprobacion de disponibilidad temporal de las etiquetas.
- Ajuste del preprocesamiento exclusivamente con entrenamiento.
- Seleccion de modelos mediante validacion de 2024.
- Reserva del conjunto de 2025 para evaluacion final.
- Evaluacion complementaria sobre ofertas no observadas previamente.

Estas medidas reducen el riesgo de fuga de informacion, pero no permiten garantizar su ausencia absoluta debido a las limitaciones temporales del dataset original.

## 6. Estrategia experimental

Se comparan dos estrategias de particion temporal.

| Particion | Experimento A | Experimento B |
|---|---:|---:|
| Entrenamiento | 746 | 2.280 |
| Validacion | 3.247 | 1.339 |
| Test | 860 | 860 |
| Excluidos por disponibilidad temporal | 297 | 671 |

El experimento A utiliza como fecha de corte el 1 de enero de 2024.

El experimento B utiliza como fecha de corte el 1 de julio de 2024.

La comparacion entre estrategias incorpora una ventana comun de validacion correspondiente al segundo semestre de 2024.

El conjunto de prueba de 2025 permanece reservado durante la seleccion y optimizacion de modelos.

Se selecciona el experimento B como base de la optimizacion.

## 7. Cambio de distribucion temporal

Se observa una importante variacion de la proporcion de resultados positivos.

| Periodo | Tasa positiva |
|---|---:|
| Entrenamiento A | 64,48 % |
| Validacion A | 7,45 % |
| Entrenamiento B | 27,94 % |
| Validacion B | 6,12 % |
| Test 2025 | 8,37 % |

Esta variacion constituye una limitacion relevante para la generalizacion temporal.

Puede estar relacionada con cambios en la composicion de los procesos, en las practicas de registro o en el funcionamiento historico del sistema de seleccion.

No es posible establecer su causa exacta con los datos disponibles.

![Evolucion temporal](../../reports/figures/06_evolucion_temporal.png)

![Tasa positiva anual](../../reports/figures/07_tasa_positiva_anual.png)

## 8. Arquitectura del pipeline

El preprocesamiento se integra con cada estimador mediante Pipeline y ColumnTransformer de scikit-learn.

Las variables numericas utilizan imputacion por mediana y estandarizacion.

Las variables categoricas utilizan imputacion por moda y codificacion One-Hot con tratamiento de categorias desconocidas.

```mermaid
flowchart TD
    A[Dataset Gold] --> B[Particion temporal]
    B --> C[Entrenamiento]
    B --> D[Validacion]
    B --> E[Test independiente]
    C --> F[Preprocesamiento]
    F --> G[Modelos candidatos]
    G --> H[Evaluacion en validacion]
    D --> H
    H --> I[Optimizacion]
    I --> J[Modelo seleccionado]
    J --> K[Evaluacion final]
    E --> K
    K --> L[Informes y graficos]
    L --> M[MLflow]
    L --> N[Frontal analitico]
```

Se establece una semilla reproducible de valor 42.

## 9. Modelos candidatos

### 9.1. Dummy Classifier

Modelo de referencia basado en la distribucion de clases del entrenamiento.

Permite determinar si los modelos complejos aportan informacion adicional.

### 9.2. Regresion logistica

Modelo lineal interpretable utilizado como primera alternativa supervisada.

### 9.3. Random Forest

Ensamblado de arboles de decision que permite representar relaciones no lineales e interacciones entre variables.

### 9.4. XGBoost

Modelo de gradient boosting utilizado como alternativa avanzada para datos tabulares.

Se realizan ocho entrenamientos iniciales correspondientes a cuatro modelos y dos estrategias temporales.

## 10. Metricas de evaluacion

La metrica principal de seleccion es Average Precision, especialmente relevante ante el desequilibrio de clases.

Tambien se calculan:

- Accuracy.
- Balanced Accuracy.
- Precision.
- Recall.
- F1-Score.
- ROC-AUC.
- Brier Score.
- Log Loss.
- Matriz de confusion.

El umbral de clasificacion se mantiene en 0,5.

No se modifica el umbral utilizando los resultados del conjunto de prueba.

## 11. Optimizacion de hiperparametros

Se realizan 50 configuraciones experimentales sobre los modelos supervisados.

| Modelo | AP inicial | AP optimizada |
|---|---:|---:|
| Regresion logistica | 0,0746 | 0,0771 |
| Random Forest | 0,0752 | 0,0884 |
| XGBoost | 0,0764 | 0,0883 |

Random Forest obtiene el mayor valor observado de Average Precision en validacion.

La diferencia respecto a XGBoost es minima y no demuestra superioridad estadistica.

### Configuracion seleccionada

| Hiperparametro | Valor |
|---|---|
| n_estimators | 200 |
| max_depth | 5 |
| min_samples_leaf | 25 |
| class_weight | None |
| random_state | 42 |

El modelo seleccionado se conserva sin reajustarlo despues de observar el test de 2025.

## 12. Evaluacion final independiente

El conjunto de prueba contiene 860 procesos, correspondientes a 67 ofertas.

De estos procesos, 72 pertenecen a la clase positiva y 788 a la negativa.

| Metrica | Random Forest | Dummy |
|---|---:|---:|
| Accuracy | 0,8314 | 0,9163 |
| Balanced Accuracy | 0,5105 | 0,5000 |
| Precision | 0,0989 | 0,0000 |
| Recall | 0,1250 | 0,0000 |
| F1-Score | 0,1104 | 0,0000 |
| ROC-AUC | 0,5454 | 0,5000 |
| Average Precision | 0,0966 | 0,0837 |
| Brier Score | 0,1710 | 0,1150 |
| Log Loss | 0,5266 | 0,4070 |

Random Forest obtiene una mejora relativa aproximada del 15,36 % en Average Precision frente al baseline.

Sin embargo, la capacidad discriminativa es reducida y las metricas probabilisticas son inferiores a las del baseline.

![Comparacion de modelos](../../reports/figures/12_comparacion_final_modelos.png)

### 12.1. Matriz de confusion

| Resultado | Numero |
|---|---:|
| Verdaderos negativos | 706 |
| Falsos positivos | 82 |
| Falsos negativos | 63 |
| Verdaderos positivos | 9 |

![Matriz de confusion](../../reports/figures/09_matriz_confusion_test.png)

El modelo identifica solamente 9 de los 72 resultados positivos.

Este rendimiento impide recomendar su utilizacion en decisiones reales de seleccion.

### 12.2. Curva ROC

![Curva ROC](../../reports/figures/10_curva_roc_test.png)

El ROC-AUC de 0,5454 refleja una capacidad de discriminacion cercana a la referencia aleatoria.

### 12.3. Curva Precision-Recall

![Curva Precision Recall](../../reports/figures/11_curva_precision_recall_test.png)

La mejora observada en Average Precision es limitada y debe interpretarse junto con su incertidumbre estadistica.

## 13. Generalizacion a ofertas no observadas

Se realiza una evaluacion adicional excluyendo las ofertas presentes en entrenamiento o validacion.

| Indicador | Valor |
|---|---:|
| Procesos evaluados | 642 |
| Ofertas no observadas | 47 |
| Average Precision Random Forest | 0,1346 |
| Average Precision Dummy | 0,1012 |
| Mejora relativa aproximada | 32,97 % |

Este resultado constituye evidencia exploratoria de generalizacion, pero no demuestra que el modelo sea suficientemente fiable para un entorno operativo.

## 14. Interpretabilidad

Se utilizan dos tecnicas complementarias:

- Importancia interna por reduccion de impureza de Random Forest.
- Permutation Importance con 30 repeticiones por variable.

![Importancia interna](../../reports/figures/13_importancia_variables.png)

![Permutation Importance](../../reports/figures/14_permutation_importance.png)

El numero de herramientas tecnologicas requeridas presenta la mayor importancia por permutacion observada.

Algunas variables presentan importancias negativas, lo que indica una contribucion predictiva inestable en el conjunto evaluado.

La importancia de variables no implica causalidad.

## 15. Analisis de errores

Se realiza un analisis agregado por tipo de contrato.

| Contrato | Procesos | ROC-AUC | Average Precision | Recall |
|---|---:|---:|---:|---:|
| Indefinido | 417 | 0,6136 | 0,1546 | 0,1957 |
| Freelance | 358 | 0,4261 | 0,0601 | 0,0000 |
| Temporal | 85 | 0,3675 | 0,0272 | 0,0000 |

![Rendimiento por contrato](../../reports/figures/15_rendimiento_por_contrato.png)

El rendimiento presenta diferencias relevantes entre tipos de contrato.

Este analisis no constituye una auditoria de equidad ni permite establecer relaciones causales.

## 16. Incertidumbre estadistica

Se aplica bootstrap agrupado por oferta con 1.000 iteraciones validas.

El agrupamiento pretende considerar la dependencia entre procesos correspondientes a una misma vacante.

| Metrica | Limite inferior 95 % | Limite superior 95 % |
|---|---:|---:|
| Average Precision | 0,05583 | 0,16923 |
| ROC-AUC | 0,42028 | 0,65180 |
| Mejora AP frente al baseline | -0,01094 | 0,06652 |

El intervalo de confianza de la mejora de Average Precision incluye el cero.

Por tanto, no existe evidencia suficiente para afirmar una superioridad estadisticamente significativa frente al baseline.

Los intervalos son aproximados y pueden verse afectados por dependencias entre candidatos repetidos y ofertas.

## 17. MLOps y seguimiento experimental

Se utiliza MLflow para registrar retrospectivamente los experimentos ejecutados.

| Elemento | Cantidad |
|---|---:|
| Entrenamientos iniciales | 8 |
| Pruebas de optimizacion | 50 |
| Evaluaciones finales | 1 |
| Total de registros | 59 |
| Metricas de la evaluacion final | 87 |
| Graficos registrados | 15 |
| Informes JSON registrados como artefactos | 5 |

El registro incluye hiperparametros, metricas, resultados agregados y artefactos.

No se publican datos originales ni predicciones individuales.

El registro retrospectivo no equivale a seguimiento en tiempo real del entrenamiento.

El modelo no esta aprobado para produccion.

![Experimentos MLflow](../evidencias/mlflow_experimentos.png)

![Evaluacion final MLflow](../evidencias/mlflow_evaluacion_final.png)

![Artefactos MLflow](../evidencias/mlflow_artefactos.png)

## 18. Validacion automatizada

Se desarrolla una suite de pruebas mediante Pytest.

Los tests comprueban:

- Integridad y dimensiones del dataset Gold.
- Unicidad de identificadores.
- Distribucion de la variable objetivo.
- Variables predictoras permitidas.
- Separacion temporal y disponibilidad de etiquetas.
- Ausencia de identificadores de procesos compartidos.
- Funcionamiento de los cuatro pipelines.
- Tratamiento de valores ausentes y categorias desconocidas.
- Validez de probabilidades.
- Coherencia de metricas.
- Reproduccion de resultados del modelo guardado.
- Coherencia de informes de bootstrap y MLflow.
- Existencia de los graficos generados.

Resultado obtenido:

```text
30 passed in 5.44s
```

La compilacion de los scripts y la comprobacion de dependencias tambien finalizan correctamente.

Estas pruebas verifican propiedades tecnicas y resultados concretos, pero no garantizan la ausencia absoluta de sesgos o fugas de informacion.

## 19. Reproducibilidad

Desde la raiz del repositorio y con el entorno virtual activado:

```powershell
python -m pip install -r requirements-lock.txt

python src/download_data.py
python src/inspect_data.py
python src/audit_data.py
python src/validate_cohort.py
python src/build_silver.py
python src/run_eda.py
python src/build_gold.py

python src/audit_modelling.py
python src/split_data.py
python src/model_pipeline.py
python src/train_models.py
python src/tune_models.py
python src/evaluate_final.py
python src/analyze_model.py
python src/track_experiments.py

python -m pytest tests -v
```

Los datos y modelos se generan localmente y permanecen excluidos del repositorio publico.

Los informes agregados, scripts, graficos y evidencias se incluyen en GitHub.

La repeticion del registro de MLflow puede generar ejecuciones adicionales en la base de datos local.

## 20. Informes y evidencias

### Informes de Machine Learning

- [Particiones temporales](../../reports/metrics/split_summary.json)
- [Entrenamientos iniciales](../../reports/metrics/initial_model_results.json)
- [Optimizacion](../../reports/metrics/tuning_results.json)
- [Evaluacion final](../../reports/metrics/final_evaluation.json)
- [Interpretabilidad y bootstrap](../../reports/metrics/model_analysis.json)
- [Resumen MLflow](../../reports/metrics/mlflow_summary.json)

### Evidencias tecnicas

- [Auditoria previa](../evidencias/auditoria_modelling.txt)
- [Validacion de particiones](../evidencias/validacion_particiones.txt)
- [Validacion del pipeline](../evidencias/validacion_pipeline.txt)
- [Entrenamiento inicial](../evidencias/entrenamiento_inicial.txt)
- [Optimizacion](../evidencias/optimizacion_modelos.txt)
- [Evaluacion final](../evidencias/evaluacion_final.txt)
- [Analisis del modelo](../evidencias/analisis_modelo.txt)
- [Validacion MLflow](../evidencias/validacion_mlflow.txt)
- [Tests automatizados](../evidencias/validacion_tests.txt)

## 21. Limitaciones y consideraciones eticas

| Limitacion | Implicacion |
|---|---|
| Desequilibrio de clases | Dificultad para identificar resultados positivos |
| Cambio temporal de distribucion | Menor estabilidad predictiva |
| Resultados indeterminados excluidos | Posible sesgo de seleccion de observaciones |
| Variables inferidas mediante LLM | Posibles errores de representacion |
| Ausencia de versiones historicas completas | Incertidumbre sobre disponibilidad temporal |
| Dependencia entre procesos | Incertidumbre estadistica adicional |
| Resultados historicos de seleccion | Posible reproduccion de sesgos previos |
| Capacidad discriminativa limitada | Modelo no apto para decisiones operativas |

El uso previsto es exclusivamente academico y retrospectivo.

No se permite utilizar el prototipo para clasificar candidatos, recomendar contrataciones o automatizar decisiones laborales.

## 22. Continuidad hacia el frontal

La siguiente fase desarrollara una interfaz analitica mediante Streamlit.

El frontal permitira:

- Consultar indicadores agregados del dataset.
- Visualizar resultados del analisis exploratorio.
- Comparar modelos y metricas.
- Examinar matrices de confusion y curvas de evaluacion.
- Consultar importancia de variables.
- Visualizar incertidumbre estadistica.
- Comprender las limitaciones del sistema.

El frontal no ofrecera puntuaciones individuales de candidatos ni recomendaciones de contratacion.

## 23. Conclusiones

La tercera entrega demuestra la construccion de un pipeline completo de Machine Learning, desde la preparacion de datos hasta la evaluacion independiente, interpretabilidad, seguimiento experimental y validacion automatizada.

Se han realizado 58 entrenamientos, 59 registros experimentales en MLflow, 1.000 iteraciones de bootstrap y 30 pruebas automatizadas superadas.

Random Forest obtiene el mejor resultado observado en validacion y una mejora puntual frente al baseline en el conjunto de prueba.

Sin embargo, la incertidumbre estadistica y la limitada capacidad predictiva impiden recomendar su implantacion operativa.

La principal aportacion del proyecto reside en la metodologia experimental, la reproducibilidad, el analisis critico de resultados y la incorporacion de principios de inteligencia artificial responsable.

SmartRecruit AI se mantiene como un prototipo academico de analisis retrospectivo.
