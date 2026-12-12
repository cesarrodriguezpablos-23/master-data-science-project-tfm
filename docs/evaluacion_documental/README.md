# Evaluación experimental de evidencias documentales

## 1. Objetivo

Esta evaluación forma parte de las mejoras de SmartRecruit AI
realizadas a partir de las observaciones del tutor del TFM.

Los objetivos principales son:

- Facilitar la consulta de evidencias y páginas del CV.
- Diferenciar competencias declaradas y experiencia descrita.
- Identificar coincidencias incorrectas y evidencias omitidas.
- Mantener visibles los requisitos pendientes de verificación.
- Facilitar la preparación de entrevistas profesionales.
- Garantizar la supervisión humana.

## 2. Metodología

Se han generado diez currículums completamente ficticios,
sin utilizar datos personales de candidatos reales.

Se han establecido dos conjuntos diferenciados:

| Conjunto | Documentos | Combinaciones |
|---|---:|---:|
| Desarrollo | 6 | 60 |
| Validación adicional | 4 | 40 |
| Total | 10 | 100 |

Cada documento contiene anotaciones de referencia definidas
antes de ejecutar su evaluación.

Las anotaciones especifican las competencias esperadas
y las páginas donde aparecen.

Los casos incluyen:

- Experiencia profesional explícita.
- Competencias técnicas enumeradas.
- Conocimientos básicos.
- Negaciones e intereses formativos.
- Sinónimos y abreviaturas.
- Experiencias atribuidas a terceros.
- Tecnologías con denominaciones similares.
- Documentos en inglés.
- Evidencias distribuidas en varias páginas.

## 3. Clasificación documental

El extractor diferencia tres categorías:

### Experiencia documentada

El CV describe una actividad relacionada con la competencia.
No constituye una acreditación independiente de experiencia.

### Competencia declarada

La competencia aparece declarada en el documento, pero no
se ha localizado contexto suficiente de experiencia práctica.

### Mención no acreditada

La referencia puede corresponder a una negación, un interés
formativo o una experiencia atribuida a terceros.

Las dos primeras categorías computan como referencias positivas
para el cálculo de cobertura documental.

La tercera categoría requiere verificación adicional.

## 4. Cobertura documental

La cobertura se calcula como el porcentaje de requisitos
seleccionados que presentan alguna referencia positiva.

Se mantiene el umbral mínimo del 70 % para la consulta
documental de perfiles.

Este umbral no representa una probabilidad de contratación,
una puntuación de idoneidad ni una acreditación profesional.

También se presenta una cobertura contextual diferenciada,
basada en referencias asociadas a actividades descritas.

## 5. Resultados experimentales

| Métrica | Baseline | Iteración 1 | Iteración 2 | Holdout |
|---|---:|---:|---:|---:|
| Precisión | 91,89 % | 100 % | 100 % | 92,00 % |
| Recall | 89,47 % | 94,74 % | 100 % | 100 % |
| F1-score | 90,67 % | 97,30 % | 100 % | 95,83 % |
| Accuracy | 88,33 % | 96,67 % | 100 % | 95,00 % |
| Precisión de páginas | 92,11 % | 100 % | 100 % | 92,00 % |
| Recall de páginas | 89,74 % | 92,31 % | 100 % | 100 % |
| Exactitud del filtro | 83,33 % | 100 % | 100 % | 100 % |
| Verdaderos positivos | 34 | 36 | 38 | 23 |
| Verdaderos negativos | 19 | 22 | 22 | 15 |
| Falsos positivos | 3 | 0 | 0 | 2 |
| Falsos negativos | 4 | 2 | 0 | 0 |

La precisión mide la proporción de referencias positivas
detectadas que coinciden con las anotaciones.

El recall mide la proporción de referencias positivas
esperadas que han sido recuperadas.

El F1-score representa la media armónica de precisión y recall.

La evaluación de páginas compara los conjuntos de páginas
positivas esperadas y recuperadas para cada requisito.

La exactitud del filtro compara la inclusión o exclusión
esperada de cada documento con el resultado del umbral del 70 %.

## 6. Análisis de errores iniciales

La evaluación inicial identificó siete errores:

| Documento | Requisito | Error | Causa |
|---|---|---|---|
| CV 04 | AWS | FN | Sinónimo no reconocido |
| CV 04 | ETL | FN | Denominación desarrollada no reconocida |
| CV 04 | Kubernetes | FN | Abreviatura K8s no reconocida |
| CV 05 | SQL | FN | Conocimientos básicos descartados |
| CV 05 | AWS | FP | Experiencia de otro departamento |
| CV 05 | Docker | FP | Negación situada en otra línea |
| CV 05 | Airflow | FP | Experiencia atribuida al equipo |

La primera iteración incorporó sinónimos controlados,
conocimientos básicos y análisis contextual entre líneas.

Esta modificación introdujo dos falsos negativos y una
omisión de página por una delimitación incorrecta del contexto.

La segunda iteración corrigió la separación entre frases
independientes y eliminó los errores del conjunto de desarrollo.

## 7. Validación adicional

El conjunto holdout no se utilizó para ajustar las reglas
del extractor evaluado.

Se obtuvieron 38 aciertos sobre 40 combinaciones.

Los dos errores restantes fueron falsos positivos:

- validation_03: AWS gestionado exclusivamente por compañeros.
- validation_04: AWS, no dispongo de experiencia.

Estos casos muestran que las reglas todavía pueden interpretar
incorrectamente determinadas negaciones y experiencias de terceros.

Se ha decidido conservar estos resultados sin reajustar
el extractor sobre el conjunto holdout.

El filtro del 70 % coincidió con las anotaciones en los cuatro
documentos adicionales, aunque persistieron errores de cobertura.

## 8. Mejoras de interfaz e informes

La interfaz presenta:

- Fragmentos documentales.
- Número de página del CV.
- Consulta del texto extraído de la página correspondiente.
- Clasificación orientativa de cada evidencia.
- Requisitos pendientes de comprobación.
- Cobertura documental y contextual diferenciadas.

Los informes PDF y el resumen ejecutivo incorporan estas
distinciones y mantienen las advertencias de supervisión humana.

El asistente de entrevistas recibe instrucciones para no
interpretar menciones no acreditadas como competencias demostradas.

## 9. Reproducibilidad

Desde la raíz del repositorio:

    python scripts/generate_evidence_benchmark.py
    python scripts/generate_evidence_holdout.py
    python scripts/evaluate_documentary_evidence.py
    python scripts/evaluate_documentary_evidence.py --holdout

Los resultados experimentales se conservan en:

- reports/metrics/documentary_baseline/
- reports/metrics/documentary_iteration_1/
- reports/metrics/documentary_iteration_2/
- reports/metrics/documentary_holdout/

Las versiones históricas del extractor se conservan como snapshots.

Las pruebas específicas se encuentran en:

    tests/test_documentary_evidence.py

Validación de regresión:

    python -m pytest tests/test_recruitment.py tests/test_frontend.py tests/test_documentary_evidence.py -q

Resultado registrado: 116 pruebas superadas.

## 10. Limitaciones

- El tamaño de la muestra es reducido.
- Los documentos son sintéticos y tienen formatos sencillos.
- Las anotaciones requieren revisión humana.
- No existe una validación externa con candidatos reales.
- El conjunto de desarrollo se utilizó para ajustar las reglas.
- El 100 % obtenido en desarrollo no demuestra generalización.
- El extractor utiliza reglas heurísticas y sinónimos controlados.
- Una coincidencia textual no acredita años de experiencia.
- No se garantiza la interpretación correcta de requisitos compuestos.
- La consulta de páginas muestra texto extraído, no el PDF original.
- La evaluación mide recuperación documental, no idoneidad profesional.
- No se han evaluado aquí todas las respuestas generativas de Gemini.
- Los resultados no deben utilizarse para decisiones automatizadas
  de contratación.

## 11. Conclusiones

Las mejoras han incrementado el F1-score del conjunto de desarrollo
del 90,67 % al 100 %.

La validación adicional obtuvo un F1-score del 95,83 %,
identificando limitaciones que permanecen abiertas.

La solución proporciona mayor trazabilidad documental,
diferencia los tipos de evidencia y facilita la revisión
de requisitos pendientes durante la entrevista.

La valoración profesional y cualquier decisión de contratación
corresponden exclusivamente a las personas responsables.
