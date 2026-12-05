# SmartRecruit AI - Mockups y diseno UX

## 1. Objetivo del diseno

Facilitar la interpretacion de los resultados de investigacion
mediante una interfaz clara, coherente e interactiva.

## 2. Usuario objetivo

- Analistas de datos.
- Investigadores de Machine Learning.
- Evaluadores tecnicos.
- Responsables de gobernanza de IA.

## 3. Sistema visual

| Elemento | Color | Finalidad |
|---|---|---|
| Azul oscuro | #102338 | Identidad y navegacion |
| Verde turquesa | #0D9488 | Resultados destacados |
| Azul | #3776AB | Comparaciones |
| Gris | #94A3B8 | Referencias y baseline |
| Amarillo | Advertencia | Limitaciones |
| Rojo | Restriccion | Usos no permitidos |

La interfaz mantiene una estructura visual consistente,
con menu lateral, tarjetas KPI, graficos y tablas.

## 4. Mockup 1 - Vision general

    +-----------+--------------------------------------+
    |           | SmartRecruit AI                      |
    |           +--------------------------------------+
    |           | KPI 1 | KPI 2 | KPI 3 | KPI 4        |
    |   MENU    +--------------------------------------+
    |  LATERAL  | Distribucion  | Rendimiento          |
    |           +--------------------------------------+
    |           | Evolucion temporal                   |
    |           +--------------------------------------+
    |           | Estado y limitaciones                |
    +-----------+--------------------------------------+

Finalidad: proporcionar una vision ejecutiva del proyecto.

![Vision general](../evidencias/frontal/01_vision_general.png)

## 5. Mockup 2 - Analisis de datos

    +-----------+--------------------------------------+
    |           | Analisis de datos                    |
    |           +--------------------------------------+
    |           | Indicadores de calidad               |
    |   MENU    +--------------------------------------+
    |  LATERAL  | Preparacion | Calidad | EDA          |
    |           +--------------------------------------+
    |           | Bronze - Silver - Gold               |
    |           +--------------------------------------+
    |           | Graficos y tablas                    |
    +-----------+--------------------------------------+

Finalidad: comprender la procedencia, calidad y
transformacion de los datos.

![Analisis de datos](../evidencias/frontal/02_analisis_datos.png)

## 6. Mockup 3 - Machine Learning

    +-----------+--------------------------------------+
    |           | Machine Learning                     |
    |           +--------------------------------------+
    |           | Modelos | Ensayos | MLflow | Modelo  |
    |   MENU    +--------------------------------------+
    |  LATERAL  | Comparacion | Optimizacion | Test    |
    |           +--------------------------------------+
    |           | Selectores y graficos                |
    |           +--------------------------------------+
    |           | Metricas y matriz de confusion       |
    +-----------+--------------------------------------+

Finalidad: comparar alternativas y evaluar el modelo
seleccionado frente al baseline.

![Comparacion](../evidencias/frontal/03_comparacion_modelos.png)

![Evaluacion](../evidencias/frontal/05_evaluacion_final.png)

## 7. Mockup 4 - Interpretabilidad

    +-----------+--------------------------------------+
    |           | Interpretabilidad                    |
    |           +--------------------------------------+
    |           | Variables | Contratos | Bootstrap    |
    |   MENU    +--------------------------------------+
    |  LATERAL  | Importancia | Errores | Incertidumbre|
    |           +--------------------------------------+
    |           | Graficos interactivos                |
    |           +--------------------------------------+
    |           | Interpretacion y advertencias        |
    +-----------+--------------------------------------+

Finalidad: facilitar el analisis de variables, errores
e incertidumbre estadistica.

![Importancia](../evidencias/frontal/07_importancia_variables.png)

![Incertidumbre](../evidencias/frontal/09_incertidumbre.png)

## 8. Mockup 5 - IA responsable

    +-----------+--------------------------------------+
    |           | IA responsable                       |
    |           +--------------------------------------+
    |           | Finalidad | Privacidad | Supervision|
    |   MENU    +--------------------------------------+
    |  LATERAL  | Advertencia de uso                   |
    |           +--------------------------------------+
    |           | Gobernanza | Riesgos | Model Card    |
    |           +--------------------------------------+
    |           | Evaluacion GO / NO-GO                |
    +-----------+--------------------------------------+

Finalidad: comunicar los riesgos, restricciones y
condiciones necesarias para futuras investigaciones.

![Gobernanza](../evidencias/frontal/10_gobernanza.png)

![Riesgos](../evidencias/frontal/11_matriz_riesgos.png)

![Preparacion](../evidencias/frontal/13_evaluacion_preparacion.png)

## 9. Justificacion de experiencia de usuario

- Navegacion persistente para reducir la carga cognitiva.
- Jerarquia visual mediante indicadores y encabezados.
- Separacion entre resumen ejecutivo y detalle tecnico.
- Graficos interactivos para explorar resultados.
- Tablas para consultar valores exactos.
- Advertencias textuales que complementan los colores.
- Descarga de informacion agregada seleccionada.
- Coherencia visual entre los cinco modulos.
- Ausencia de perfiles y puntuaciones individuales.

## 10. Continuidad hacia el MVP

Los esquemas anteriores documentan retrospectivamente
la estructura del MVP funcional desarrollado en Streamlit.

La aplicacion utiliza informes JSON agregados y figuras
generadas por el pipeline de Ciencia de Datos.

No necesita acceder a los datos originales ni cargar
el modelo entrenado para mostrar los resultados.

La implementacion se ha validado mediante pruebas
automatizadas de navegacion, carga de informes,
interacciones y restricciones de acceso.

## 11. Limitaciones del diseno

No se han realizado estudios de usabilidad con usuarios
externos ni una auditoria formal de accesibilidad.

La validacion disponible es tecnica y visual.

El MVP esta destinado exclusivamente a investigacion
academica y no a decisiones reales de contratacion.
