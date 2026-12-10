# Entrega 04 - Frontal y experiencia de usuario

# SmartRecruit AI

**Autor:** Cesar Rodriguez Pablos

**Programa:** Master en Data Science e Inteligencia Artificial

**Proyecto:** Trabajo Final de Master - 2026

**Version:** 1.0.0-academic

---

## 1. Resumen ejecutivo

SmartRecruit AI es un prototipo funcional de investigacion
orientado al analisis retrospectivo de procesos historicos
de seleccion en el sector tecnologico.

El frontal permite explorar los datos, comparar modelos
predictivos, interpretar sus resultados y evaluar sus
limitaciones mediante una aplicacion interactiva.

La solucion integra los resultados obtenidos durante las
fases anteriores del proyecto y facilita su interpretacion
sin exponer informacion individual de los candidatos.

El modelo presenta una capacidad predictiva limitada.
Por tanto, el producto se restringe a investigacion
academica y no se considera apto para contratacion real.

## 2. Problema y propuesta de valor

Los resultados de un proyecto de Ciencia de Datos pueden
ser dificiles de interpretar cuando se encuentran
distribuidos entre scripts, informes y experimentos.

SmartRecruit AI centraliza esta informacion en una
interfaz que permite:

- Comprender la procedencia y calidad de los datos.
- Explorar la evolucion temporal de los resultados.
- Comparar algoritmos de Machine Learning.
- Consultar las metricas de evaluacion independiente.
- Analizar errores e importancia de variables.
- Interpretar la incertidumbre estadistica.
- Consultar riesgos y restricciones de uso.

La propuesta de valor consiste en transformar resultados
tecnicos en evidencia comprensible y trazable.

## 3. Usuario objetivo

El usuario principal es un analista de datos o evaluador
tecnico encargado de revisar la evidencia experimental.

Como usuarios secundarios se contemplan:

- Investigadores de Machine Learning.
- Profesionales de gobernanza de IA.
- Docentes y evaluadores academicos.

El frontal no esta destinado a reclutadores que necesiten
clasificar o seleccionar candidatos individuales.

## 4. Decision principal del usuario

La decision que debe facilitar la aplicacion es determinar
si la evidencia disponible justifica continuar investigando
el modelo y que aspectos necesitan mejorar.

La decision actual es:

- GO para continuar la investigacion academica.
- NO-GO para produccion y decisiones de contratacion.

Esta conclusion se fundamenta en las metricas obtenidas,
la incertidumbre estadistica y los riesgos identificados.

## 5. Alcance funcional

El MVP esta organizado en cinco modulos:

| Modulo | Finalidad |
|---|---|
| Vision general | Resumen ejecutivo del proyecto |
| Analisis de datos | Calidad, preparacion y exploracion |
| Machine Learning | Comparacion y evaluacion de modelos |
| Interpretabilidad | Variables, errores e incertidumbre |
| IA responsable | Gobernanza, riesgos y restricciones |

El producto no incorpora ranking de candidatos,
predicciones individuales ni decisiones automatizadas
de contratacion.

## 6. Arquitectura tecnologica

La aplicacion utiliza las siguientes tecnologias:

| Tecnologia | Funcion |
|---|---|
| Python | Lenguaje principal |
| Streamlit | Interfaz web interactiva |
| Plotly | Visualizaciones interactivas |
| Pandas | Manipulacion de informes |
| CSS | Personalizacion visual |
| JSON | Intercambio de resultados agregados |
| Pytest | Validacion automatizada |
| Git y GitHub | Control de versiones |

La arquitectura separa la generacion de resultados
del proceso de visualizacion.

    Dataset JTH
        |
        v
    Bronze - Silver - Gold
        |
        v
    Entrenamiento y evaluacion
        |
        v
    Informes JSON y figuras PNG
        |
        v
    Cargador de informes
        |
        v
    Dashboard Streamlit
        |
        v
    Evaluador tecnico

Esta separacion permite consultar los resultados sin
necesidad de ejecutar nuevamente el entrenamiento.

## 7. Organizacion del codigo

    app/
        dashboard.py
        data_loader.py
        __init__.py
        assets/
            styles.css
        components/
            overview.py
            data_analysis.py
            machine_learning.py
            interpretability.py
            responsible_ai.py
            __init__.py

El archivo dashboard.py coordina la navegacion.

El archivo data_loader.py centraliza el acceso a los
informes autorizados y a las figuras publicadas.

Los componentes implementan las funcionalidades de
cada modulo de manera independiente.

La hoja de estilos mantiene una identidad visual comun.

## 8. Flujo de navegacion

El usuario comienza en la vision general y puede acceder
a cualquiera de los cuatro modulos especializados.

El recorrido recomendado es:

1. Consultar los indicadores generales.
2. Revisar la calidad y preparacion de los datos.
3. Comparar los modelos experimentales.
4. Examinar la evaluacion independiente.
5. Interpretar errores e incertidumbre.
6. Consultar los riesgos y la evaluacion de preparacion.

El flujo completo se encuentra documentado en:

[Flujo de navegacion](../mockups/flujo_navegacion.md)

## 9. Diseno visual y experiencia de usuario

Se ha utilizado una identidad visual basada en azul
oscuro, turquesa, azul y gris.

| Color | Finalidad |
|---|---|
| Azul oscuro | Identidad y navegacion |
| Turquesa | Resultados destacados |
| Azul | Comparaciones |
| Gris | Referencias y baseline |
| Amarillo | Advertencias |
| Rojo | Restricciones de uso |

Las decisiones de diseno incluyen:

- Menu lateral persistente.
- Tarjetas con indicadores principales.
- Separacion entre resumen y detalle tecnico.
- Graficos interactivos.
- Tablas con valores exactos.
- Advertencias textuales complementarias al color.
- Descarga de determinados informes agregados.
- Consistencia visual entre modulos.

Los esquemas y mockups documentan retrospectivamente
la estructura del MVP implementado.

[Mockups y justificacion UX](../mockups/diseno_ux.md)

## 10. Modulo de vision general

Presenta los indicadores principales del proyecto:

| Indicador | Valor |
|---|---:|
| Procesos Gold | 5150 |
| Ofertas de desarrollo en la fuente | 1513 |
| Variables predictivas | 8 |
| Registros MLflow | 59 |
| Tasa positiva Gold | 15.71% |
| Procesos de test | 860 |
| Ofertas no vistas en test | 47 |

Incluye la distribucion de resultados, la comparacion
con el baseline y la evolucion temporal.

![Vision general](../evidencias/frontal/01_vision_general.png)

## 11. Modulo de analisis de datos

Permite comprender el origen, preparacion y calidad
del conjunto de datos Job Tracking History.

La reduccion de la poblacion es:

| Etapa | Procesos |
|---|---:|
| Procesos de desarrollo | 12302 |
| Resultados etiquetados | 5153 |
| Procesos Gold | 5150 |
| Resultados desconocidos | 7149 |

La cobertura etiquetada es del 41.89%.

El modulo incorpora:

- Arquitectura Bronze, Silver y Gold.
- Indicadores de calidad.
- Analisis de valores nulos.
- Exploracion temporal.
- Galeria de visualizaciones EDA.

![Analisis de datos](../evidencias/frontal/02_analisis_datos.png)

## 12. Modulo de Machine Learning

Este modulo presenta la metodologia experimental
y los resultados obtenidos durante la tercera entrega.

Se realizaron ocho experimentos iniciales,
50 configuraciones de hiperparametros y una
evaluacion final registrada en MLflow.

Los algoritmos comparados fueron:

- Dummy Classifier.
- Regresion logistica.
- Random Forest.
- XGBoost.

### 12.1. Comparacion de modelos

El usuario puede seleccionar metricas y conjuntos
de validacion para comparar los experimentos.

![Comparacion de modelos](../evidencias/frontal/03_comparacion_modelos.png)

### 12.2. Optimizacion

El modelo seleccionado fue Random Forest utilizando
Average Precision como criterio de seleccion.

| Hiperparametro | Valor |
|---|---|
| n_estimators | 200 |
| max_depth | 5 |
| min_samples_leaf | 25 |
| class_weight | None |

![Optimizacion](../evidencias/frontal/04_optimizacion.png)

### 12.3. Evaluacion independiente

La evaluacion final utiliza procesos de 2025.

| Metrica | Random Forest | Baseline |
|---|---:|---:|
| Average Precision | 0.0966 | 0.0837 |
| ROC-AUC | 0.5454 | 0.5000 |
| Balanced Accuracy | 0.5105 | 0.5000 |
| Recall | 0.1250 | 0.0000 |
| F1 | 0.1104 | 0.0000 |
| Accuracy | 0.8314 | 0.9163 |
| Brier Score | 0.1710 | 0.1150 |

La mejora relativa de Average Precision es del 15.36%.

Sin embargo, la capacidad discriminativa es limitada
y el modelo no mejora todas las metricas.

![Evaluacion final](../evidencias/frontal/05_evaluacion_final.png)

### 12.4. Generalizacion a ofertas no vistas

Se analizan 642 procesos correspondientes a 47 ofertas
ausentes del entrenamiento y la validacion.

| Metrica | Valor |
|---|---:|
| ROC-AUC | 0.5721 |
| Average Precision | 0.1346 |
| Average Precision baseline | 0.1012 |

Estos resultados constituyen una evaluacion complementaria,
no una validacion externa independiente.

![Ofertas no vistas](../evidencias/frontal/06_ofertas_no_vistas.png)

## 13. Modulo de interpretabilidad

El modulo facilita el analisis de las variables
predictivas y los errores del modelo.

### 13.1. Importancia de variables

Se presentan dos metodologias:

- Importancia interna de Random Forest.
- Importancia por permutacion.

La importancia predictiva no implica causalidad.

![Importancia de variables](../evidencias/frontal/07_importancia_variables.png)

### 13.2. Analisis por contrato

Se permite explorar el rendimiento en tres tipos
de contrato: permanent, freelance y fixed-term.

Las diferencias observadas muestran limitaciones
de generalizacion entre segmentos.

Este analisis no constituye una auditoria de equidad.

![Analisis por contrato](../evidencias/frontal/08_analisis_contrato.png)

### 13.3. Incertidumbre estadistica

Se realizaron 1000 iteraciones bootstrap por ofertas,
manteniendo juntos los procesos de cada oferta.

| Metrica | Estimacion | IC 95% |
|---|---:|---|
| Average Precision | 0.0966 | [0.0558, 0.1692] |
| ROC-AUC | 0.5454 | [0.4203, 0.6518] |
| Mejora absoluta AP | 0.0129 | [-0.0109, 0.0665] |

El intervalo de la mejora incluye el cero.

Por tanto, no se puede afirmar una superioridad
estadisticamente concluyente frente al baseline.

![Incertidumbre](../evidencias/frontal/09_incertidumbre.png)

### 13.4. Galeria de evidencias

La aplicacion permite consultar figuras generadas
durante el analisis del modelo.

![Galeria](../evidencias/frontal/14_galeria_interpretabilidad.png)

## 14. Modulo de IA responsable

Este modulo integra las consideraciones de privacidad,
transparencia, equidad y gobernanza.

### 14.1. Gobernanza y privacidad

La interfaz utiliza resultados agregados y no muestra
curriculos, identificadores ni perfiles individuales.

No se utilizan atributos personales como variables
predictivas del modelo.

Esto no garantiza la ausencia de sesgos.

![Gobernanza](../evidencias/frontal/10_gobernanza.png)

### 14.2. Matriz de riesgos

Se identifican riesgos asociados a:

- Sesgo historico.
- Cambio temporal.
- Resultados desconocidos.
- Capacidad predictiva limitada.
- Exposicion de datos personales.
- Errores en atributos inferidos.
- Interpretacion causal incorrecta.
- Generalizacion geografica.

La matriz permite filtrar riesgos y descargar
la informacion correspondiente en formato CSV.

![Matriz de riesgos](../evidencias/frontal/11_matriz_riesgos.png)

### 14.3. Ficha del modelo

La Model Card recoge la finalidad, poblacion,
variable objetivo, metricas y restricciones.

Puede descargarse en formato JSON.

![Model Card](../evidencias/frontal/12_model_card.png)

### 14.4. Evaluacion de preparacion

La aplicacion diferencia entre los requisitos
completados y las condiciones pendientes.

La decision es NO-GO para produccion y contratacion,
y GO para continuar la investigacion academica.

![Evaluacion de preparacion](../evidencias/frontal/13_evaluacion_preparacion.png)

## 15. Integracion con el pipeline de datos

El frontal consume nueve informes agregados:

- eda_summary.json
- silver_quality.json
- gold_quality.json
- split_summary.json
- initial_model_results.json
- tuning_results.json
- final_evaluation.json
- model_analysis.json
- mlflow_summary.json

Los informes se encuentran en reports/metrics.

Las figuras se encuentran en reports/figures.

El frontal no necesita cargar el dataset original
ni el modelo entrenado para mostrar los resultados.

Esta arquitectura facilita la distribucion del MVP
y reduce la exposicion de informacion individual.

## 16. Seguridad y privacidad

Se ha establecido una lista de informes autorizados.

Las pruebas automatizadas comprueban el rechazo
de archivos no autorizados y rutas incorrectas.

Los datos originales, archivos Parquet, modelos
serializados y bases de datos locales de MLflow
se excluyen del control de versiones.

Estas medidas reducen riesgos, pero no constituyen
una auditoria integral de seguridad.

## 17. Validacion automatizada

Se ha ejecutado una suite integral de 71 pruebas.

| Grupo | Pruebas superadas |
|---|---:|
| Pipeline de datos y Machine Learning | 30 |
| Frontal y experiencia funcional | 41 |
| Total | 71 |

Resultado observado:

    71 passed in 10.94s

Las pruebas del frontal verifican:

- Existencia de los componentes principales.
- Carga de informes autorizados.
- Rechazo de archivos no autorizados.
- Navegacion entre los cinco modulos.
- Renderizado de paginas.
- Interacciones con selectores y filtros.
- Consistencia de metricas.
- Comunicacion de incertidumbre.
- Restricciones de uso del modelo.

Adicionalmente, pip check no detecto dependencias
incompatibles y la compilacion de los archivos
Python finalizo sin errores.

[Evidencia de validacion integral](../evidencias/validacion_integral.txt)

## 18. Ejecucion del MVP

Desde la raiz del repositorio, utilizando Python 3.12:

    python -m venv .venv

En Windows PowerShell:

    .\.venv\Scripts\Activate.ps1

Instalar las dependencias:

    python -m pip install -r requirements-lock.txt

Ejecutar la aplicacion:

    python -m streamlit run app/dashboard.py

La aplicacion puede consultarse localmente en:

http://localhost:8501

Para ejecutar las pruebas del frontal:

    python -m pytest tests/test_frontend.py -v

Las pruebas integrales requieren generar previamente
los datos y modelos de las entregas anteriores.

## 19. Criterios de aceptacion

| Criterio | Estado |
|---|---|
| Usuario objetivo definido | Completado |
| Decision principal definida | Completado |
| Flujo de navegacion documentado | Completado |
| Mockups y justificacion UX | Completado |
| MVP funcional | Completado |
| Integracion con resultados reales | Completado |
| Visualizaciones interactivas | Completado |
| Interpretabilidad | Completado |
| Comunicacion de incertidumbre | Completado |
| Gobernanza y privacidad | Documentado |
| Pruebas automatizadas | 71 superadas |
| Evidencias visuales | 14 capturas |
| Estudio de usabilidad externo | No realizado |
| Auditoria formal de accesibilidad | No realizada |
| Validacion externa del modelo | Pendiente |
| Aprobacion para produccion | No aprobado |

## 20. Limitaciones

El proyecto presenta las siguientes limitaciones:

- Capacidad predictiva reducida.
- Superioridad estadistica no concluyente.
- Cambio temporal en la distribucion de resultados.
- Cobertura incompleta de etiquetas.
- Posibles sesgos historicos.
- Ausencia de validacion externa.
- Ausencia de estudios de usabilidad externos.
- Ausencia de auditoria formal de accesibilidad.
- Ausencia de auditoria legal independiente.

El frontal es un MVP de investigacion y no una
plataforma comercial de seleccion de personal.

## 21. Hoja de ruta futura

Las posibles lineas de trabajo incluyen:

1. Mejorar la calidad y cobertura de las etiquetas.
2. Obtener variables con trazabilidad temporal.
3. Investigar alternativas de calibracion.
4. Realizar una validacion externa independiente.
5. Evaluar riesgos de equidad y privacidad.
6. Realizar pruebas de usabilidad con usuarios.
7. Evaluar formalmente la accesibilidad.
8. Establecer mecanismos de supervision humana.

Estas actuaciones se plantean como trabajo futuro
y no como funcionalidades ya implementadas.

## 22. Conclusion

SmartRecruit AI integra las cuatro fases del proyecto
en un prototipo funcional de Ciencia de Datos e IA.

El MVP permite consultar de forma interactiva los
resultados de preparacion de datos, Machine Learning,
interpretabilidad y gobernanza.

La arquitectura modular, la trazabilidad experimental,
las pruebas automatizadas y las evidencias visuales
facilitan la revision academica del trabajo.

El principal resultado de la investigacion es que
las variables disponibles ofrecen una senal predictiva
limitada, insuficiente para justificar decisiones
individuales de contratacion.

El proyecto demuestra la importancia de evaluar
rigurosamente los modelos y comunicar sus limitaciones,
incluso cuando los resultados no permiten recomendar
su utilizacion operativa.

---

## Documentacion relacionada

- [Entrega 01 - Ideas de producto](01_ideas_producto.md)
- [Entrega 02 - Datos y preparacion](02_datos_y_preparacion.md)
- [Entrega 03 - Machine Learning](03_machine_learning.md)
- [Flujo de navegacion](../mockups/flujo_navegacion.md)
- [Diseno UX](../mockups/diseno_ux.md)

---

SmartRecruit AI | Trabajo Final de Master | 2026

Uso exclusivo de investigacion academica.
