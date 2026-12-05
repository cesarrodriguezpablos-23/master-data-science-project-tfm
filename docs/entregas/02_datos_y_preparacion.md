# SmartRecruit AI
## Entrega 02 — Datos y preparación

**Autor:** César Rodríguez Pablos

**Máster:** Data Science & Artificial Intelligence
**Fecha:** 5 de diciembre de 2026

**Proyecto:** Trabajo Fin de Máster


---

## 1. Contexto y delimitación del proyecto

SmartRecruit AI nace como una propuesta de aplicación de técnicas de
Data Science e Inteligencia Artificial al ámbito de la selección de
personal.

Tras las observaciones recibidas en la primera entrega, se ha reducido
el alcance funcional del proyecto para abordar un problema concreto,
medible y técnicamente evaluable.

El proyecto se centra en el análisis retrospectivo de los procesos
de selección asociados a ofertas de desarrollo de software.

La finalidad es estudiar la relación entre las características de
las ofertas y el avance histórico de los procesos hasta una entrevista
o etapa posterior.

El sistema constituye un prototipo académico de análisis de procesos.
No está diseñado para clasificar candidatos individuales ni automatizar
decisiones de contratación o rechazo.

## 2. Fuente de datos

Se utiliza JTH (Job Tracking History), un conjunto de datos reales
procedentes de procesos profesionales de selección realizados
principalmente en Francia entre 2018 y 2025.

### 2.1. Identificación de la fuente

| Elemento | Descripción |
|---|---|
| Dataset | JTH - Job Tracking History |
| Plataforma | Zenodo |
| Identificador del registro descargado | 21390581 |
| Versión indicada en la ficha | JTH v1.0 |
| Licencia | CC BY-NC 4.0 |
| Naturaleza | Datos reales pseudonimizados |
| Ámbito geográfico | Francia |
| Periodo | 2018-2025 |
| Fecha de adquisición | 05/12/2026 |

Fuente de adquisición:
https://zenodo.org/records/21390581

Licencia:
https://creativecommons.org/licenses/by-nc/4.0/

Repositorio de referencia:
https://github.com/Aunsiels/JTH

Referencia bibliográfica indicada por la ficha del dataset:

Romero, J., Millet, Y. y Behar, E. (2026).
JTH: A Dataset for Evaluating Cold-Start and Temporal Dynamics
in Job Recommendation. RecSys 2026.
DOI: 10.1145/3773078.3831846.

### 2.2. Justificación de la elección

La fuente resulta adecuada para el proyecto porque contiene:

- Procesos históricos de selección reales.
- Características profesionales de candidatos y ofertas.
- Identificadores que permiten relacionar las tablas.
- Eventos temporales del proceso de selección.
- Información sobre las etapas alcanzadas.
- Una licencia compatible con la investigación no comercial.

Frente a un dataset sintético, JTH permite estudiar problemas reales
de calidad, desbalance, información ausente y cambios temporales.

## 3. Estructura de los datos originales

| Tabla | Registros | Variables |
|---|---:|---:|
| Candidates | 37.554 | 54 |
| Jobs | 6.011 | 34 |
| History | 42.288 | 16 |
| Total | 85.853 | 104 |

La unidad de observación de History es el proceso de selección,
identificado mediante application_id.

### 3.1. Modelo relacional

```mermaid
erDiagram
    CANDIDATES ||--o{ HISTORY : participates
    JOBS ||--o{ HISTORY : contains

    CANDIDATES {
        string candidate_id PK
        string skills
        string expertise_area
    }

    JOBS {
        string job_id PK
        string skills
        string expertise_area
        string contract_type
    }

    HISTORY {
        string application_id PK
        string candidate_id FK
        string job_id FK
        date first_interview_date
        string last_stage_reached
    }
```

La representación utiliza nombres descriptivos. En el fichero
original, la fecha de primera entrevista se denomina
1st_interview_date.

La auditoría confirma que las claves primarias son únicas y que
todos los registros históricos tienen correspondencia en las tablas
de candidatos y ofertas.

## 4. Arquitectura de datos

Se ha implementado una arquitectura de tres capas para separar
los datos originales, los datos normalizados y los datos analíticos.

```mermaid
flowchart TD
    A[Zenodo - JTH] --> B[Descarga y verificacion MD5]
    B --> C[Bronze - CSV originales]
    C --> D[Inspeccion y auditoria]
    D --> E[Silver - Parquet normalizado]
    E --> F[Analisis exploratorio]
    E --> G[Gold - Dataset analitico]
    G --> H[Evaluacion Machine Learning]
    H --> I[Dashboard analitico]
```

### 4.1. Capa Bronze

La adquisición se realiza mediante un script Python que consulta
la API de Zenodo, descarga los archivos y comprueba su integridad.

Controles implementados:

- Validación de la licencia.
- Comprobación de los archivos esperados.
- Validación del tamaño de cada archivo.
- Verificación de las sumas MD5.
- Descarga mediante archivos temporales.
- Generación de un manifiesto de adquisición.
- Reutilización de archivos previamente verificados.

Se han descargado y verificado cinco archivos.

El manifiesto conserva la procedencia, la fecha de adquisición,
la licencia, el tamaño y las sumas de comprobación.

Script: `src/download_data.py`.

Evidencia: [Manifest Bronze](../evidencias/manifest_bronze.json).

### 4.2. Capa Silver

En esta capa se realizan las operaciones de limpieza,
normalización y validación estructural.

Transformaciones aplicadas:

- Selección de variables relevantes.
- Conversión de identificadores a cadenas.
- Conversión de fechas a tipos temporales.
- Normalización de textos a minúsculas.
- Eliminación de espacios innecesarios.
- Normalización de listas de habilidades.
- Eliminación de elementos repetidos dentro de listas.
- Conservación explícita de valores ausentes.
- Exclusión de atributos personales innecesarios.
- Conversión a Parquet con compresión Snappy.

| Tabla | Filas | Columnas Silver | Tamaño en bytes |
|---|---:|---:|---:|
| Candidates | 37.554 | 11 | 1.959.254 |
| Jobs | 6.011 | 11 | 202.635 |
| History | 42.288 | 15 | 790.957 |

Se conservan los 85.853 registros originales y se reduce
el número total de columnas de 104 a 37.

El tamaño conjunto de los tres CSV originales es de
25.023.662 bytes. Los tres archivos Silver ocupan
2.952.846 bytes, lo que supone una reducción aproximada
del 88,2 %.

Script: `src/build_silver.py`.

Informe: [Calidad Silver](../../reports/metrics/silver_quality.json).

### 4.3. Capa Gold

La capa Gold contiene los procesos de desarrollo de software
con un resultado histórico determinado y fechas suficientes
para su análisis temporal.

Incluye ocho características analíticas, cinco campos de
trazabilidad y una variable objetivo binaria.

Los identificadores se reservan para la trazabilidad y el
control de las particiones. No se utilizarán como predictores.

Script: `src/build_gold.py`.

Informe: [Calidad Gold](../../reports/metrics/gold_quality.json).

## 5. Auditoría de calidad

La auditoría se ha ejecutado sobre los archivos originales.

| Control | Resultado |
|---|---:|
| Claves primarias nulas | 0 |
| Claves primarias duplicadas | 0 |
| Filas completamente duplicadas | 0 |
| Referencias a candidatos inexistentes | 0 |
| Referencias a ofertas inexistentes | 0 |
| Fechas inválidas en History | 0 |
| Pares candidato-oferta repetidos | 980 |
| Etapas posteriores sin primera entrevista registrada | 321 |
| Procesos sin fecha de finalización | 31.240 |

Los pares candidato-oferta repetidos no se eliminan automáticamente,
ya que poseen identificadores de proceso diferentes.

La ausencia de una fecha de entrevista no implica necesariamente
que esta no se haya producido. Por ello, se consideran también
las etapas posteriores y la última etapa registrada.

Se han detectado discrepancias entre la ficha descriptiva y
los valores ausentes observados en los archivos descargados.

Por ejemplo, la categoría manual de las ofertas presenta un
78,56 % de valores ausentes frente al porcentaje aproximado
indicado en la documentación.

Se priorizan los resultados obtenidos mediante inspección
directa de la versión descargada.

Evidencia: [Auditoría de calidad](../evidencias/auditoria_calidad.txt).

## 6. Definición de la población

Se seleccionan las ofertas cuyo campo manual expertise_area
contiene exactamente la categoría development.

Esta decisión reduce el alcance a un segmento profesional
concreto y evita depender exclusivamente de categorías
inferidas mediante modelos de lenguaje.

| Indicador | Resultado |
|---|---:|
| Ofertas de desarrollo | 1.513 |
| Procesos asociados | 12.302 |
| Candidatos únicos | 8.566 |
| Ofertas con procesos | 1.071 |
| Pares candidato-oferta repetidos | 494 |

La población representa únicamente los procesos observados
en el dataset para este segmento profesional.

No representa necesariamente a todos los profesionales del
desarrollo de software ni al conjunto del mercado laboral.

## 7. Definición de la variable objetivo

Se establece una variable binaria denominada target.

### Clase positiva: target = 1

Existe evidencia registrada de una entrevista o una etapa
posterior del proceso de selección.

Se considera tanto la presencia de fechas de entrevista u
oferta como la última etapa alcanzada.

### Clase negativa: target = 0

Existe una fecha de finalización del proceso y no se dispone
de evidencia registrada de entrevista ni de etapas posteriores.

Esta clase no equivale necesariamente a un rechazo explícito
ni a una valoración negativa de las capacidades profesionales.

### Procesos indeterminados

No existe evidencia de entrevista o etapa posterior y tampoco
se dispone de una fecha de finalización.

Estos procesos se excluyen del dataset supervisado para evitar
asignarles una etiqueta negativa sin evidencia suficiente.

| Resultado inicial | Procesos |
|---|---:|
| Positivos | 812 |
| Negativos | 4.341 |
| Indeterminados | 7.149 |
| Total | 12.302 |

Se obtienen inicialmente 5.153 procesos etiquetados, equivalentes
al 41,89 % de la población seleccionada.

La exclusión de los procesos indeterminados puede introducir
un sesgo de selección que deberá considerarse al interpretar
los resultados.

## 8. Análisis exploratorio

El análisis exploratorio se genera automáticamente mediante
el script `src/run_eda.py`.

### 8.1. Distribución de resultados

![Distribución de resultados](../../reports/figures/01_distribucion_resultados.png)

Se observa una elevada proporción de procesos indeterminados,
lo que justifica una definición conservadora de la etiqueta.

### 8.2. Distribución de la variable objetivo

![Variable objetivo](../../reports/figures/02_variable_objetivo.png)

La población etiquetada inicial presenta un 15,76 % de
resultados positivos y un 84,24 % de resultados negativos.

Existe un desbalance relevante entre las clases.

### 8.3. Valores ausentes en candidatos

![Nulos candidatos](../../reports/figures/03_nulos_candidatos.png)

La experiencia profesional introducida manualmente presenta
un 83,50 % de valores ausentes.

Las habilidades manuales presentan un 11,37 % de ausencia.

### 8.4. Valores ausentes en ofertas

![Nulos ofertas](../../reports/figures/04_nulos_ofertas.png)

La experiencia requerida manualmente presenta un 88,87 %
de valores ausentes.

La categoría profesional manual presenta un 78,56 %.

Estas limitaciones justifican una selección cuidadosa de
variables y la evaluación de características derivadas.

### 8.5. Etapas de selección

![Etapas de selección](../../reports/figures/05_etapas_seleccion.png)

Las etapas más frecuentes dentro de la población seleccionada
son Shortlist y Qualification.

La última etapa registrada describe el histórico observado,
pero no garantiza que el proceso haya concluido.

### 8.6. Evolución temporal

![Evolución temporal](../../reports/figures/06_evolucion_temporal.png)

La distribución de registros etiquetados no es homogénea
a lo largo del periodo analizado.

Existe una concentración importante de procesos en 2024.

### 8.7. Tasa positiva anual observada

![Tasa positiva anual](../../reports/figures/07_tasa_positiva_anual.png)

| Año | Tasa positiva observada |
|---|---:|
| 2018 | 78,95 % |
| 2019 | 67,09 % |
| 2020 | 49,35 % |
| 2021 | 81,89 % |
| 2022 | 80,79 % |
| 2023 | 35,36 % |
| 2024 | 7,29 % |
| 2025 | 8,37 % |

Se identifica un cambio considerable en la distribución
temporal de la variable objetivo.

Las diferencias podrían estar relacionadas con cambios en
la composición de la población, la cobertura de etiquetas
o los procedimientos de registro.

No se establece una relación causal.

Estas tasas se calculan exclusivamente sobre los procesos
etiquetados de cada año. Algunos años presentan tamaños
muestrales reducidos y 2025 tiene cobertura parcial.

### 8.8. Áreas profesionales

![Áreas profesionales](../../reports/figures/08_areas_profesionales.png)

El desarrollo de software constituye el área manual con
mayor representación entre las ofertas analizadas.

Informe completo:
[Resumen EDA](../../reports/metrics/eda_summary.json).

## 9. Ingeniería de características

Se han construido ocho variables analíticas relacionadas
con las características de las ofertas.

| Variable | Descripción | Nulos Gold |
|---|---|---:|
| required_skills_count | Número de habilidades manuales requeridas | 0,04 % |
| required_hard_skills_count | Número de habilidades técnicas inferidas | 0,00 % |
| required_programming_count | Número de lenguajes requeridos inferidos | 1,48 % |
| required_tools_count | Número de herramientas requeridas inferidas | 2,23 % |
| required_experience_years | Experiencia requerida inferida | 0,00 % |
| contract_type | Tipo de contrato | 0,00 % |
| expertise_count | Número de áreas profesionales | 0,00 % |
| job_age_days | Días desde la creación de la oferta hasta el primer evento observado | 0,00 % |

Los recuentos se calculan sobre elementos únicos normalizados.

Los indicadores de categorías infrecuentes no se contabilizan
como habilidades concretas.

Los valores ausentes se mantienen como tales y se tratarán
dentro del pipeline de Machine Learning.

La imputación y las transformaciones que requieran aprendizaje
se ajustarán exclusivamente con los datos de entrenamiento.

Las características inferidas mediante LLM se consideran
aproximaciones sujetas a errores de extracción.

## 10. Dataset analítico definitivo

Durante la construcción Gold se excluyen tres procesos
etiquetados sin fecha inicial registrada.

| Indicador | Resultado |
|---|---:|
| Procesos originales de desarrollo | 12.302 |
| Procesos indeterminados excluidos | 7.149 |
| Procesos sin fecha inicial excluidos | 3 |
| Inconsistencias temporales detectadas | 0 |
| Antigüedades negativas detectadas | 0 |
| Registros Gold | 5.150 |
| Clase positiva | 809 |
| Clase negativa | 4.341 |
| Tasa positiva | 15,71 % |
| Variables analíticas | 8 |
| Fechas de disponibilidad de etiqueta ausentes | 0 |
| Tamaño del archivo Parquet | 124.976 bytes |

El periodo de los primeros eventos observados abarca desde
el 28 de marzo de 2018 hasta el 21 de abril de 2025.

La variable objetivo está disponible para todos los registros
Gold, de acuerdo con las reglas de etiquetado establecidas.

## 11. Prevención de fuga de información

Para evitar resultados artificialmente optimistas se
establecen los siguientes principios:

- Excluir los identificadores de los predictores.
- Excluir las etapas finales y las fechas de entrevista
  de las variables de entrada.
- Utilizar las fechas de disponibilidad de etiqueta
  para controlar la separación temporal.
- Evitar el ajuste de transformaciones con datos de prueba.
- Analizar la presencia de candidatos y ofertas repetidos
  entre particiones.
- Comparar resultados temporales con evaluaciones agrupadas.
- Mantener un conjunto de prueba independiente.

Existe una limitación adicional: los atributos de las ofertas
son perfiles estáticos y no se dispone de todas sus versiones
históricas.

Por tanto, no puede garantizarse completamente que cada
atributo estuviera disponible en el instante original del
proceso de selección.

El estudio se interpreta como una evaluación retrospectiva,
no como una validación de un sistema predictivo operativo.

## 12. Privacidad, ética y licencia

Los datos originales están pseudonimizados y sujetos a
la licencia CC BY-NC 4.0.

El proyecto se limita a fines académicos y no comerciales.

Se aplican principios de minimización de datos:

- Exclusión de sexo, nacionalidad y edad.
- Exclusión de salarios personales y aficiones.
- Exclusión de atributos personales no necesarios.
- Ausencia de puntuaciones individuales de candidatos.
- Publicación de resultados agregados.
- Exclusión de los datasets originales y transformados
  del repositorio mediante .gitignore.
- Prohibición de intentos de reidentificación.

La pseudonimización no garantiza por sí sola el anonimato
completo.

Los resultados históricos pueden reflejar sesgos humanos,
organizativos o derivados de los sistemas de registro.

La exclusión de atributos sensibles no demuestra por sí
misma que el análisis esté libre de sesgos.

El prototipo no debe utilizarse para decidir la contratación,
el rechazo o la priorización de personas reales.

## 13. Riesgos y medidas de mitigación

| Riesgo | Impacto | Mitigación |
|---|---|---|
| Desbalance de clases | Alto | PR-AUC, Recall, F1 y comparación con baseline |
| Cambio temporal | Alto | Evaluación cronológica y análisis por periodos |
| Procesos indeterminados | Alto | Exclusión explícita y análisis de cobertura |
| Perfiles estáticos | Alto | Limitación documentada y análisis retrospectivo |
| Pares repetidos | Alto | Control de grupos y solapamientos |
| Sesgos históricos | Alto | Interpretación prudente y ausencia de decisiones individuales |
| Errores de extracción LLM | Medio-alto | Comparación con variables manuales |
| Valores ausentes | Medio | Imputación dentro del pipeline |
| Riesgos de privacidad | Alto | Minimización y no publicación de registros |
| Generalización geográfica | Medio-alto | Delimitación del ámbito francés |
| Licencia no comercial | Alto | Uso exclusivamente académico |

## 14. Reproducibilidad

El proyecto utiliza Python 3.12.10 y un entorno virtual
independiente.

Las dependencias se encuentran en requirements.txt y
requirements-lock.txt.

La preparación completa de los datos puede reproducirse
desde la raíz del repositorio mediante:

```powershell
python -m pip install -r requirements-lock.txt
python src/download_data.py
python src/inspect_data.py
python src/audit_data.py
python src/validate_cohort.py
python src/build_silver.py
python src/run_eda.py
python src/build_gold.py
```

Los informes de calidad y las figuras se generan
automáticamente.

La descarga requiere conexión a Internet y disponibilidad
del registro de Zenodo.

Los datos y modelos generados se conservan localmente,
mientras que el repositorio contiene el código, la
documentación y las evidencias agregadas.

## 15. Conclusiones y continuidad

La fase de datos y preparación ha permitido transformar
una fuente real de 42.288 procesos históricos en un
dataset analítico de 5.150 observaciones etiquetadas.

Se ha implementado una arquitectura Bronze-Silver-Gold,
con controles de integridad, trazabilidad, minimización
de datos y generación reproducible de informes.

El análisis exploratorio identifica tres desafíos principales:

1. Desbalance entre clases.
2. Elevada proporción de procesos indeterminados.
3. Cambios importantes en la distribución temporal.

La siguiente fase evaluará si las características de las
ofertas aportan información útil sobre los resultados
históricos registrados.

Se compararán modelos de referencia y modelos alternativos,
utilizando métricas adecuadas al desbalance y controles
específicos de fuga de información.

La utilidad final del prototipo se evaluará mediante un
dashboard de análisis agregado de procesos de selección.

---

**SmartRecruit AI — Trabajo Fin de Máster**
