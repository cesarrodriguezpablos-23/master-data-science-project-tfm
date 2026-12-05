# SmartRecruit AI - Flujo de navegacion

## Usuario objetivo

Analista de datos, investigador o evaluador tecnico.

## Decision principal

Determinar si la evidencia disponible justifica continuar
la investigacion del modelo predictivo, sin utilizarlo
para decisiones individuales de contratacion.

## Flujo de navegacion

```mermaid
flowchart TD
    A[SmartRecruit AI] --> B[Vision general]
    B --> C[Analisis de datos]
    B --> D[Machine Learning]
    B --> E[Interpretabilidad]
    B --> F[IA responsable]

    C --> C1[Bronze Silver Gold]
    C --> C2[Calidad y valores nulos]
    C --> C3[Exploracion temporal]
    C --> C4[Galeria EDA]

    D --> D1[Comparacion de modelos]
    D --> D2[Optimizacion]
    D --> D3[Evaluacion final]
    D --> D4[Ofertas no vistas]

    E --> E1[Importancia de variables]
    E --> E2[Analisis por contrato]
    E --> E3[Incertidumbre estadistica]
    E --> E4[Evidencias graficas]

    F --> F1[Gobernanza y privacidad]
    F --> F2[Matriz de riesgos]
    F --> F3[Ficha del modelo]
    F --> F4[Evaluacion de preparacion]

    F4 --> H[GO para investigacion]
    F4 --> I[NO-GO para contratacion]

    classDef principal fill:#102338,color:#fff
    classDef modulo fill:#0d9488,color:#fff
    classDef permitido fill:#dcfce7,color:#166534
    classDef restringido fill:#fee2e2,color:#991b1b

    class A,B principal
    class C,D,E,F modulo
    class H permitido
    class I restringido
```

## Principios de navegacion

- Menu lateral persistente.
- Acceso directo a los cinco modulos.
- Indicadores principales visibles.
- Graficos interactivos y tablas.
- Advertencias sobre las limitaciones.
- Ausencia de predicciones individuales.
- Descarga de informes agregados.
- Separacion entre investigacion y uso operativo.

## Resultado esperado

El usuario puede comprender los datos, comparar modelos,
examinar errores e incertidumbre y consultar los riesgos.

La aplicacion no permite seleccionar, clasificar ni
descartar candidatos reales.

## Evidencias de implementacion

- [Vision general](../evidencias/frontal/01_vision_general.png)
- [Evaluacion final](../evidencias/frontal/05_evaluacion_final.png)
- [Evaluacion de preparacion](../evidencias/frontal/13_evaluacion_preparacion.png)
