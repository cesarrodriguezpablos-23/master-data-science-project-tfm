# SmartRecruit AI - Auditoria de seguridad y calidad

## 1. Identificacion

- Fecha: 10 de diciembre de 2026.
- Proyecto: SmartRecruit AI V2.
- Rama: feature/mlops.
- Alcance: ampliacion MLOps y LLMOps.
- Entorno: Windows y Docker Linux.
- Decision de despliegue: NO-GO.

## 2. Resumen ejecutivo

Se ha realizado una auditoria tecnica de seguridad,
calidad, dependencias, documentacion e integridad
de los resultados cientificos originales.

Las comprobaciones automatizadas ejecutadas
han finalizado satisfactoriamente dentro
de su alcance definido.

No constituye una certificacion externa
ni una autorizacion de uso productivo.

## 3. Resultados consolidados

| Comprobacion | Resultado |
|---|---|
| Archivos rastreados analizados | 222 |
| Archivos protegidos detectados | 0 |
| Exclusiones Git verificadas | 15/15 |
| Archivos de texto analizados | 177 |
| Posibles secretos en texto | 0 |
| Commits historicos analizados | 14 |
| Objetos historicos de texto | 193 |
| Objetos binarios historicos omitidos | 45 |
| Posibles secretos historicos | 0 |
| Documentos PDF verificados | 4/4 |
| Paginas PDF analizadas | 6 |
| Paginas PDF sin texto | 0 |
| Imagenes PNG verificadas | 44/44 |
| Errores de procesamiento documental | 0 |
| Posibles secretos documentales | 0 |
| Vulnerabilidades Python conocidas Windows | 0 |
| Vulnerabilidades Python conocidas Docker | 0 |
| Ruff | PASS |
| Compilacion Python | PASS |
| Consistencia de dependencias Windows | PASS |
| Consistencia de dependencias Docker | PASS |
| Artefactos originales verificados | 8/8 |
| Cambios en metricas y figuras originales | 0 |

## 4. Proteccion del repositorio

Se han verificado las exclusiones correspondientes a:

- Credenciales y archivos de configuracion privada.
- Datos Bronze, Silver y Gold.
- Bases de datos SQLite locales.
- Modelos entrenados.
- Artefactos internos de MLflow.
- Logs operativos.
- Informes de ejecucion.
- Entornos virtuales.

No se han identificado archivos protegidos
entre los archivos rastreados analizados.

## 5. Seguridad del contenedor

| Control | Resultado |
|---|---|
| Usuario no root | UID 10001 |
| Grupo no root | GID 10001 |
| Usuario de ejecucion | smartrecruit |
| No new privileges | Activado |
| Linux capabilities | ALL eliminadas |
| Modo privilegiado | Desactivado |
| Healthcheck | Healthy |

### Permisos de almacenamiento

| Directorio | Permiso |
|---|---|
| /app/models | Solo lectura |
| /app/data/bronze | Solo lectura |
| /app/data/silver | Solo lectura |
| /app/data/gold | Solo lectura |
| /app/data/recruitment | Lectura y escritura |
| /app/logs | Lectura y escritura |
| /app/reports/monitoring | Lectura y escritura |
| /app/reports/orchestration | Lectura y escritura |

Los permisos de escritura se reservan para
los componentes que necesitan persistencia.

## 6. Auditoria de credenciales

Se han analizado patrones reconocibles de:

- Google API keys.
- GitHub tokens.
- GitHub fine-grained tokens.
- AWS access keys.
- OpenAI API keys.
- Claves privadas.
- Slack tokens.

El analisis incluyo los archivos de texto
actuales y los objetos de texto historicos
accesibles desde las referencias locales.

No se han detectado coincidencias.

Los valores de posibles credenciales no
se imprimen durante las comprobaciones.

## 7. Auditoria de dependencias

Herramienta utilizada:

pip-audit 2.10.1

La herramienta se instalo en un entorno
virtual temporal independiente.

Archivos analizados:

- requirements-lock.txt
- requirements-docker.txt

Comandos utilizados:

    python -m pip_audit -r requirements-lock.txt --no-deps --progress-spinner off

    python -m pip_audit -r requirements-docker.txt --no-deps --progress-spinner off

Resultado de ambas auditorias:

    No known vulnerabilities found

Codigo de salida en ambos casos: 0.

No se modificaron las dependencias originales.

La herramienta recomendo incorporar hashes
a las dependencias fijadas como mejora futura.

## 8. Calidad estatica

Comprobaciones ejecutadas:

    python -m ruff check .

    python -m compileall -q src app tests

    python -m pip check

    docker compose exec -T smartrecruit python -m pip check

    git diff --check

Todas las comprobaciones finalizaron
sin errores detectados.

## 9. Auditoria documental

Se verificaron:

- 3 curriculums PDF de demostracion.
- 1 informe PDF de demostracion.
- 12 capturas del asistente V2.
- 14 capturas del dashboard.
- 3 capturas de MLflow.
- 15 figuras cientificas.

Se analizaron el texto extraible de los PDF
y los metadatos de los documentos e imagenes.

Tambien se verifico la estructura de los PNG.

Resultado:

- 48 archivos procesados.
- 6 paginas PDF con texto extraible.
- 0 errores de procesamiento.
- 0 coincidencias de patrones de secretos.

El analisis no incluye reconocimiento
del texto visible dentro de las imagenes.

## 10. Integridad cientifica

Se verificaron los ocho artefactos protegidos
mediante sus hashes SHA-256 originales.

Resultado: 8/8.

La comparacion Git de reports/metrics/
y reports/figures/ frente a la etiqueta
original finalizo con codigo de salida 0.

Commit original:

9a1f7da2af57f4d5714c58d4df6abc87244218da

Etiqueta:

v2.0-tfm-final

La rama main y la etiqueta original
permanecian intactas durante la auditoria.

La ampliacion MLOps no altera las metricas,
figuras ni conclusiones cientificas originales.

## 11. Gobernanza y privacidad

La arquitectura mantiene:

- Supervision humana obligatoria.
- Decision cientifica NO-GO.
- Prohibicion de promocion automatica.
- Prohibicion de reentrenamiento automatico.
- Monitorizacion sin contenido documental bruto.
- Uso de perfiles ficticios en demostraciones.
- Separacion entre datos operativos y cientificos.
- Proteccion de credenciales locales.

La aprobacion tecnica de la infraestructura
no implica aprobacion del modelo para
procesos reales de contratacion.

## 12. Limitaciones

La auditoria presenta las siguientes limitaciones:

- La deteccion por patrones no garantiza
  la ausencia absoluta de secretos.
- No se ha realizado una auditoria visual
  exhaustiva de todas las capturas.
- No se han analizado todos los objetos
  binarios historicos.
- pip-audit no analiza vulnerabilidades
  del sistema operativo de Docker.
- No se ha realizado una prueba de penetracion.
- No se ha realizado una auditoria externa.
- No existe certificacion de cumplimiento
  normativo o de privacidad.
- No se ha realizado una auditoria completa
  de la cadena de suministro de software.
- Las dependencias no incluyen hashes
  individuales de todos los paquetes.
- Los resultados de vulnerabilidades pueden
  cambiar cuando se publican nuevos avisos.

## 13. Mejoras futuras

- Incorporar un escaner especializado de secretos.
- Automatizar auditorias de dependencias en CI.
- Analizar vulnerabilidades de la imagen Docker.
- Incorporar un inventario SBOM.
- Fijar dependencias mediante hashes.
- Realizar una revision visual documental.
- Evaluar seguridad y privacidad externamente.
- Ampliar las pruebas de seguridad adversarial.

## 14. Conclusion

Resultado de las comprobaciones ejecutadas:

PASS

La infraestructura presenta controles tecnicos
de seguridad, aislamiento, trazabilidad,
proteccion de datos e integridad cientifica.

Los resultados son satisfactorios dentro
del alcance de la auditoria realizada.

La decision de despliegue permanece en NO-GO.
