# Validacion de cobertura y Quality Gate

## Identificacion

- Proyecto: SmartRecruit AI V2
- Rama: feature/mlops-maturity
- Commit validado: f89286a
- GitHub Actions: ejecucion numero 11
- Fecha: 2026-12-10
- Entorno CI: Ubuntu 24.04
- Python: 3.12.10

## Objetivo

Acreditar una cobertura global superior al 50% y establecer
un umbral obligatorio de cobertura en integracion continua.

## Resultados

| Indicador | Resultado |
|---|---:|
| Cobertura historica | 35.22% |
| Cobertura completa local | 53.99% |
| Cobertura independiente local | 52.14% |
| Cobertura oficial CI | 51.23% |
| Umbral obligatorio CI | 51% |
| Tests ejecutados en CI | 568 |
| Tests superados | 565 |
| Tests omitidos | 3 |
| Fallos | 0 |
| Errores | 0 |

## Quality Gate

El workflow incorpora el parametro `--cov-fail-under=51`.

La ejecucion falla si la cobertura es inferior al umbral.
La medicion incluye los directorios `src` y `app`.

## Validacion de infraestructura

- Python quality and independent tests: SUCCESS.
- Docker build and runtime validation: SUCCESS.
- Duracion total del workflow: 3 minutos y 49 segundos.
- Dos advertencias no bloqueantes de Node.js.

## Evidencias originales

- [Informe de cobertura](quality-gate/coverage.xml)
- [Resultados de pytest](quality-gate/pytest-results.xml)
- [Logs de Docker](docker-validation/docker-logs.txt)
- [Estado del contenedor](docker-validation/docker-status.txt)

## Limitaciones

La cobertura local completa incluye pruebas que requieren
artefactos cientificos no disponibles en CI.

El umbral inicial es del 51%. Se ampliara la cobertura
mediante pruebas adicionales, sin excluir artificialmente
modulos del calculo.

## Conclusion

Los requisitos de cobertura superior al 50% y umbral
obligatorio en CI quedan acreditados para el commit validado.

No se han modificado los resultados cientificos, los modelos
originales ni el frontend del proyecto.
