# Fase 06 - Automatizaci?n y orquestaci?n MLOps

## 1. Objetivo

Implementar un sistema reproducible de orquestaci?n para
SmartRecruit AI que permita automatizar las comprobaciones
operativas sin modificar los resultados cient?ficos originales.

La infraestructura tiene finalidad acad?mica y no autoriza
el uso del modelo para decisiones reales de contrataci?n.

## 2. Arquitectura

El motor implementa un DAG ligero mediante Python:

- artifact_validation: comprobaci?n inicial de integridad.
- monitoring: monitorizaci?n operativa y drift hist?rico.
- quality_gate: evaluaci?n de las restricciones cient?ficas.
- final_verification: comprobaci?n final de integridad.

Las dependencias se validan antes de ejecutar el DAG.
Se detectan ciclos, dependencias inexistentes y nombres duplicados.

Las tareas dependientes de una tarea fallida no se ejecutan.

## 3. Integridad y gobernanza

Se protegen ocho artefactos originales mediante SHA256:

- Dataset Gold.
- Modelo Random Forest seleccionado.
- Seis informes cient?ficos originales.

Se comprueba su integridad antes y despu?s de la ejecuci?n.

La pol?tica de gobernanza mantiene:

- deployment_approved: false.
- deployment_decision: NO-GO.
- automatic_retraining_allowed: false.
- automatic_promotion_allowed: false.
- human_review_required: true.

La ejecuci?n t?cnica satisfactoria no implica aprobaci?n
cient?fica ni autorizaci?n de despliegue.

## 4. Control de concurrencia

Se implementa bloqueo de archivos mediante:

- msvcrt en Windows.
- fcntl en Linux.

El bloqueo se libera al finalizar la ejecuci?n, incluso
cuando se produce una excepci?n.

Una ejecuci?n concurrente bloqueada devuelve c?digo 2.

Se ha comprobado el bloqueo entre procesos dentro de cada
plataforma, pero no su interoperabilidad entre Windows
y Docker.

## 5. Automatizaci?n en Windows

Se incluyen scripts PowerShell versionados para ejecutar,
registrar y eliminar la tarea programada.

Configuraci?n validada:

- Nombre: SmartRecruit-AI-MLOps.
- Frecuencia: diaria.
- Hora local: 06:00, configurable.
- Tiempo m?ximo: 15 minutos.
- Permisos limitados.
- Sesi?n interactiva.
- Pol?tica de concurrencia: IgnoreNew.

La ejecuci?n bajo demanda desde Windows Task Scheduler
ha finalizado correctamente con c?digo 0.

El disparo autom?tico a la hora configurada todav?a
no ha sido observado.

## 6. Integraci?n con Docker

Los informes de monitorizaci?n y orquestaci?n se almacenan
en directorios persistentes del equipo anfitri?n.

La aplicaci?n se ejecuta con un usuario no privilegiado.

Se ha validado una ejecuci?n real con los artefactos
originales:

- Cuatro tareas ejecutadas correctamente.
- Ocho artefactos originales verificados.
- Cuatro informes de monitorizaci?n.
- Un informe de orquestaci?n.
- Duraci?n del DAG: 0.310882 segundos.
- C?digo de salida: 0.

Los cinco informes conservaron sus hashes SHA256 despu?s
de recrear el contenedor.

## 7. Pruebas automatizadas

| Entorno | Superadas | Omitidas | Fallidas |
|---|---:|---:|---:|
| Windows completo | 597 | 1 | 0 |
| Docker Linux completo | 595 | 3 | 0 |
| Windows orquestaci?n | 172 | 1 | 0 |
| Docker Linux orquestaci?n | 170 | 3 | 0 |
| Docker limpio independiente | 565 | 3 | 0 |

Total de casos de prueba: 598.

Cobertura del m?dulo de orquestaci?n en Windows: 97 %.

Las pruebas omitidas corresponden a diferencias de plataforma.

Se mantienen dos advertencias no bloqueantes de dependencias
utilizadas por MLflow.

## 8. Integraci?n continua

El workflow quality-gate.yml incorpora 18 archivos de
pruebas independientes.

Se valida la ejecuci?n sin credenciales, dataset Gold,
modelo entrenado, base MLflow ni registros operativos.

Las 30 pruebas dependientes de artefactos originales
se ejecutan en los entornos completos.

La validaci?n local del contenedor limpio ha sido satisfactoria.
La ejecuci?n remota del workflow actualizado est? pendiente
en el momento de redactar este documento.

## 9. Validaci?n fail-safe

Se ha ejecutado el pipeline sin los artefactos originales.

Resultado:

- C?digo de salida: 1.
- Tareas fallidas: 1.
- Tareas omitidas por dependencia: 3.
- Integridad inicial: no verificada.
- Despliegue autorizado: false.
- Decisi?n: NO-GO.

El comportamiento observado coincide con el dise?o esperado.

## 10. C?digos de salida

| C?digo | Significado |
|---|---|
| 0 | Ejecuci?n t?cnica completada |
| 1 | Fallo de ejecuci?n o infraestructura |
| 2 | Ejecuci?n bloqueada por concurrencia |

## 11. Limitaciones

- Orquestaci?n local y secuencial, no distribuida.
- No se utiliza Apache Airflow ni un servicio cloud.
- La programaci?n requiere disponibilidad del equipo
  y de la sesi?n de Windows correspondiente.
- No se ha observado todav?a el disparo horario autom?tico.
- No se ha validado el bloqueo cruzado Windows-Linux.
- No existe reentrenamiento ni promoci?n autom?tica.
- Las alertas hist?ricas no equivalen a incidentes en producci?n.
- La monitorizaci?n no demuestra concept drift.
- El Quality Gate cient?fico supera dos de cuatro criterios.
- La decisi?n NO-GO permanece vigente.

## 12. Conclusi?n

La infraestructura permite automatizar las comprobaciones
operativas, preservar los artefactos cient?ficos y generar
evidencias reproducibles en Windows y Docker.

La ampliaci?n mejora la ingenier?a del proyecto sin alterar
las conclusiones cient?ficas de la entrega original.
