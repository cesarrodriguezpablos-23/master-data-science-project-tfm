# Arquitectura integral de SmartRecruit AI

## Arquitectura funcional y MLOps

```mermaid
flowchart TD

    subgraph DATA["01 - Data Engineering"]
        JTH["JTH Dataset - Zenodo"]
        B["Bronze - CSV"]
        S["Silver - Parquet"]
        G["Gold - 5150 procesos"]
        JTH --> B --> S --> G
    end

    subgraph ML["02 - Machine Learning"]
        SPLIT["Particiones temporales"]
        TRAIN["Entrenamiento y optimizacion"]
        EVAL["Evaluacion e incertidumbre"]
        RF["Random Forest seleccionado"]
        TRACK["MLflow Tracking - 59 runs"]
        REG["Model Registry - academic_reference"]
        METRICS["Informes cientificos agregados"]
        SPLIT --> TRAIN --> EVAL
        EVAL --> RF
        EVAL --> METRICS
        EVAL --> TRACK
        RF --> REG
        TRACK --> REG
    end

    G --> SPLIT

    subgraph APP["03 - Aplicacion Streamlit"]
        UI["Dashboard - 7 modulos"]
        ANALYTICS["Analisis e interpretabilidad"]
        COPILOT["Recruitment Copilot"]
        TALENT["Talent Pool - SQLite"]
        PDF["Documentos ficticios e informes PDF"]
        UI --> ANALYTICS
        UI --> COPILOT
        UI --> TALENT
        TALENT --> PDF
        COPILOT --> TALENT
    end

    METRICS --> ANALYTICS

    subgraph LLM["04 - LLMOps"]
        CLIENT["Cliente generativo resiliente"]
        PRIMARY["Gemini 3.5 Flash"]
        FALLBACK["Gemini 3.5 Flash-Lite"]
        EVENTS["Eventos operativos sanitizados"]
        CLIENT --> PRIMARY
        CLIENT --> FALLBACK
        CLIENT --> EVENTS
    end

    COPILOT --> CLIENT

    subgraph MON["05 - Monitoring"]
        OPS["Metricas operativas"]
        DRIFT["Drift historico - KS y TV"]
        ALERTS["Politicas de alertas"]
        REPORTS["Informes persistentes"]
        OPS --> ALERTS
        DRIFT --> ALERTS
        ALERTS --> REPORTS
    end

    EVENTS --> OPS
    G --> DRIFT

    subgraph ORCH["06 - Orquestacion"]
        TRIGGER["CLI / Windows Task Scheduler"]
        LOCK["Bloqueo de concurrencia"]
        PRE["Validacion SHA256 inicial"]
        MONITOR["Tarea de monitorizacion"]
        GATE["Scientific Quality Gate"]
        POST["Verificacion final SHA256"]
        AUDIT["Informe de orquestacion"]
        TRIGGER --> LOCK --> PRE
        PRE --> MONITOR
        PRE --> GATE
        MONITOR --> POST
        GATE --> POST
        POST --> AUDIT
    end

    MONITOR --> OPS
    MONITOR --> DRIFT
    METRICS --> GATE

    subgraph INFRA["07 - Infraestructura transversal"]
        DOCKER["Docker y Docker Compose"]
        CI["GitHub Actions"]
        TESTS["Pytest - 598 casos"]
        RUFF["Ruff y compilacion"]
        CI --> TESTS
        CI --> RUFF
        CI --> DOCKER
    end

    DOCKER -.-> UI
    DOCKER -.-> MONITOR

    subgraph GOV["08 - Gobernanza"]
        POLICY["NO-GO para contratacion real"]
        HUMAN["Supervision humana"]
        RESTRICT["Sin reentrenamiento ni promocion automatica"]
        POLICY --> HUMAN
        POLICY --> RESTRICT
    end

    GATE --> POLICY
    REG -.-> POLICY

    classDef data fill:#dbeafe,stroke:#2563eb,color:#172554
    classDef ml fill:#ede9fe,stroke:#7c3aed,color:#2e1065
    classDef app fill:#ccfbf1,stroke:#0d9488,color:#134e4a
    classDef ops fill:#fef3c7,stroke:#d97706,color:#78350f
    classDef gov fill:#fee2e2,stroke:#dc2626,color:#7f1d1d

    class JTH,B,S,G data
    class SPLIT,TRAIN,EVAL,RF,TRACK,REG,METRICS ml
    class UI,ANALYTICS,COPILOT,TALENT,PDF,CLIENT,PRIMARY,FALLBACK app
    class EVENTS,OPS,DRIFT,ALERTS,REPORTS,TRIGGER,LOCK,PRE,MONITOR,GATE,POST,AUDIT ops
    class POLICY,HUMAN,RESTRICT gov
```

## Interpretacion

La arquitectura separa la investigacion cientifica,
la aplicacion documental generativa y la infraestructura
operativa.

El modelo registrado tiene finalidad academica.
No existe un endpoint de inferencia para contratacion real.

El pipeline periodico verifica los artefactos originales,
ejecuta monitorizacion y aplica las restricciones de
gobernanza sin reentrenar ni modificar el modelo.

Docker permite ejecutar manualmente la orquestacion.
Windows Task Scheduler proporciona la programacion local.

GitHub Actions valida el codigo y las pruebas independientes
sin utilizar credenciales ni artefactos privados.

## Restricciones

- No existe despliegue productivo autorizado.
- No existe reentrenamiento automatico.
- No existe promocion automatica de modelos.
- El asistente utiliza perfiles ficticios.
- Las alertas historicas no son incidentes de produccion.
- El bloqueo cruzado Windows-Linux no esta validado.
- El disparo horario automatico sigue pendiente de observacion.
