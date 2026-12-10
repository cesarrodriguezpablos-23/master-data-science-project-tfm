# Entrega complementaria 05 - Asistente inteligente de seleccion

# SmartRecruit AI V2

**Autor:** Cesar Rodriguez Pablos

**Programa:** Master en Data Science e Inteligencia Artificial

**Proyecto:** Trabajo Final de Master - 2026

**Version:** 2.0.0-academic

**Fecha:** 9 de diciembre de 2026

---

## 1. Resumen ejecutivo

SmartRecruit AI V2 amplía el prototipo original mediante
un asistente inteligente de revision documental orientado
a procesos de seleccion de perfiles tecnologicos.

La ampliacion integra inteligencia artificial generativa,
procesamiento local de documentos PDF, persistencia SQLite,
busqueda de evidencias, preparacion de entrevistas y
generacion de informes profesionales.

El objetivo es facilitar la comprension de ofertas de
empleo y organizar la informacion documental disponible,
manteniendo la supervision humana.

El sistema se restringe a demostraciones academicas
con perfiles ficticios.

No constituye una plataforma aprobada para contratacion
real ni modifica las conclusiones cientificas obtenidas
durante la fase de Machine Learning.

## 2. Evolucion del producto

La primera version se centraba en el analisis retrospectivo
de procesos historicos de seleccion.

La segunda version incorpora una capa funcional adicional
de asistencia documental mediante IA generativa.

| Capacidad | Version inicial | Version 2 |
|---|---|---|
| Ingenieria de datos | Implementada | Conservada |
| Machine Learning | Implementado | Conservado |
| Interpretabilidad | Implementada | Conservada |
| IA responsable | Implementada | Conservada |
| Analisis de ofertas | No disponible | Implementado |
| Base de talento | No disponible | Implementada |
| Procesamiento de PDF | No disponible | Implementado |
| Busqueda documental | No disponible | Implementada |
| Resumen ejecutivo | No disponible | Implementado |
| Entrevistas personalizadas | No disponible | Implementadas |
| Informes individuales ficticios | No disponible | Implementados |

La ampliacion no utiliza las predicciones del modelo
historico para clasificar candidatos.

## 3. Problema y propuesta de valor

La revision manual de ofertas y curriculums puede
requerir un esfuerzo considerable, especialmente
cuando existen numerosos requisitos tecnicos.

Los profesionales pueden necesitar interpretar
tecnologias desconocidas, localizar evidencias y
preparar preguntas especificas para una entrevista.

SmartRecruit AI V2 centraliza estas actividades
en una interfaz comun.

Su propuesta de valor consiste en organizar
informacion documental y facilitar su interpretacion,
sin sustituir el criterio profesional.

## 4. Usuario objetivo

El usuario objetivo de la ampliacion es un profesional
de seleccion o evaluador tecnico que participa en
una demostracion academica con perfiles ficticios.

El asistente facilita:

- Comprender una oferta tecnologica.
- Identificar requisitos profesionales.
- Interpretar conceptos tecnicos.
- Consultar una base documental.
- Localizar referencias relevantes.
- Preparar preguntas de entrevista.
- Elaborar informes de revision.

El usuario conserva la responsabilidad sobre
la interpretacion de toda la informacion.

## 5. Alcance funcional

La aplicacion incorpora siete modulos principales.

| Modulo | Finalidad |
|---|---|
| Vision general | Resumen del proyecto |
| Analisis de datos | Calidad y exploracion |
| Machine Learning | Evaluacion experimental |
| Interpretabilidad | Explicacion de resultados |
| IA responsable | Gobernanza y limitaciones |
| Asistente de seleccion | Asistencia documental generativa |
| Talent Pool | Gestion de documentos ficticios |

El asistente de seleccion concentra cinco etapas:

1. Job Description.
2. Talent Discovery.
3. Comparativa.
4. Interview Copilot.
5. Gestion de vacantes.

## 6. Arquitectura tecnologica

La arquitectura conserva los componentes originales
e incorpora una capa independiente de asistencia.

    Oferta de empleo
            |
            v
    Analisis estructurado con Gemini
            |
            v
    Requisitos y conceptos tecnicos
            |
            v
    Consulta de Talent Pool SQLite
            |
            v
    Recuperacion de evidencias documentales
            |
            v
    Filtro documental configurable
            |
            v
    Revision y comparativa humana
            |
            v
    Resumen ejecutivo y entrevista con Gemini
            |
            v
    Informe PDF
            |
            v
    Revision profesional

La rama de Machine Learning historico permanece
separada del flujo de asistencia documental.

## 7. Tecnologias utilizadas

| Tecnologia | Finalidad |
|---|---|
| Python 3.12 | Lenguaje principal |
| Streamlit | Interfaz interactiva |
| Plotly | Visualizaciones |
| Google Gemini | Generacion de contenido estructurado |
| Google Gen AI SDK | Comunicacion con Gemini |
| SQLite | Persistencia local |
| pypdf | Extraccion de texto PDF |
| ReportLab | Generacion de informes |
| SHA-256 | Identificacion de archivos duplicados |
| python-dotenv | Configuracion del entorno |
| Pytest | Validacion automatizada |
| Git y GitHub | Control de versiones |

Las versiones concretas de las dependencias se
encuentran en requirements-lock.txt.

## 8. Organizacion del codigo

    app/
        dashboard.py
        components/
            recruitment_assistant.py
            recruitment_copilot.py
            talent_pool.py

    src/
        recruitment/
            ai_extractor.py
            database.py
            demo_data.py
            evidence.py
            interview_copilot.py
            job_analyzer.py
            job_description.py
            pdf_reader.py
            report.py
            talent_analysis.py
            talent_pool.py
            vacancies.py

    tests/
        test_project.py
        test_frontend.py
        test_recruitment.py

    docs/
        demo/
        entregas/
        evidencias/

La separacion modular facilita el mantenimiento,
las pruebas y la evolucion independiente de
los componentes.

## 9. Analisis inteligente de ofertas

El asistente transforma una descripcion de empleo
en informacion estructurada.

El resultado incluye:

- Titulo de la vacante.
- Resumen ejecutivo.
- Explicacion comprensible de la oferta.
- Responsabilidades profesionales.
- Requisitos tecnicos.
- Prioridad de los requisitos.
- Referencias al texto original.
- Glosario de conceptos.
- Preguntas de aclaracion.

Los requisitos pueden identificarse como obligatorios,
deseables o no especificados.

La validacion de la respuesta comprueba su estructura
y la presencia de referencias al texto original.

Esta validacion reduce determinados errores,
pero no garantiza la exactitud semantica de
todas las interpretaciones generadas.

## 10. Talent Pool

La base de talento permite gestionar perfiles
ficticios mediante persistencia SQLite.

Las funcionalidades incluyen:

- Registro de perfiles.
- Incorporacion de documentos PDF.
- Consulta de documentos almacenados.
- Busqueda textual.
- Filtrado por area profesional.
- Recuperacion de referencias.
- Eliminacion de registros.

La incorporacion de documentos se centraliza
en el flujo del asistente de seleccion.

El modulo Talent Pool permite consultar y
administrar la informacion almacenada.

## 11. Procesamiento de documentos PDF

Los documentos se procesan localmente mediante pypdf.

Se extrae el texto conservando la referencia
a la pagina correspondiente.

El lector establece las siguientes restricciones:

| Restriccion | Valor |
|---|---|
| Formato permitido | PDF |
| Tamano maximo | 10 MB |
| Numero maximo de paginas | 20 |
| Documentos protegidos | No admitidos |
| Documentos vacios | No admitidos |
| Documentos sin texto extraible | No admitidos |

El sistema no incorpora OCR.

Los documentos escaneados sin una capa textual
no pueden analizarse mediante el lector actual.

El PDF original no se conserva en la base de datos,
aunque se almacenan sus textos extraidos y metadatos.

## 12. Persistencia y duplicados

La persistencia se realiza mediante SQLite.

Las principales entidades documentales son:

- Candidatos ficticios.
- Documentos.
- Paginas de documentos.

La gestion de vacantes permite conservar
informacion adicional del flujo de revision.

Cada documento dispone de una huella SHA-256
calculada sobre su contenido binario.

Si se incorpora nuevamente el mismo archivo,
el sistema recupera su registro existente.

El mecanismo detecta archivos identicos incluso
cuando cambia su nombre.

No constituye un mecanismo de identificacion
biometrica ni garantiza detectar versiones
diferentes del curriculum de una misma persona.

## 13. Busqueda de evidencias

La busqueda documental utiliza los requisitos
extraidos de la oferta y sus terminos asociados.

El procedimiento comprende:

1. Normalizacion del texto.
2. Normalizacion de los terminos de busqueda.
3. Localizacion de coincidencias textuales.
4. Recuperacion del fragmento correspondiente.
5. Identificacion de la pagina.
6. Organizacion de resultados por requisito.

Cada requisito puede presentar referencias
localizadas o quedar pendiente de verificar.

La ausencia de una referencia no demuestra
la ausencia de conocimientos o experiencia.

La presencia de una referencia tampoco
acredita por si sola una competencia.

## 14. Cobertura documental configurable

El usuario puede seleccionar los requisitos
que desea revisar y establecer un umbral
de cobertura documental.

El umbral inicial es del 70 por ciento.

La cobertura se calcula mediante:

    Cobertura documental =
        Requisitos seleccionados con referencias
        ---------------------------------------- x 100
        Total de requisitos seleccionados

Por ejemplo, siete requisitos con referencias
sobre diez seleccionados producen una cobertura
documental del 70 por ciento.

El umbral puede modificarse entre 0 y 100.

Cuando no se seleccionan requisitos, no se
calcula un porcentaje de cobertura.

Los requisitos duplicados no incrementan
artificialmente el denominador.

El porcentaje representa exclusivamente
la presencia de referencias documentales.

No representa una probabilidad de exito,
una puntuacion de idoneidad ni una
recomendacion de contratacion.

El filtro puede ocultar documentos relevantes
que utilicen terminologia diferente.

Por ello, el usuario debe revisar los criterios
seleccionados y puede modificar el umbral.

## 15. Comparativa documental

La comparativa permite consultar varios
documentos ficticios simultaneamente.

La informacion se organiza por requisitos,
referencias localizadas y aspectos pendientes.

El usuario puede consultar los fragmentos
documentales que sustentan las coincidencias.

No se establece una clasificacion automatica
de candidatos por idoneidad.

La comparativa facilita la revision humana
de las evidencias disponibles.

## 16. Resumen ejecutivo

El sistema incorpora dos niveles de resumen.

### 16.1. Resumen documental determinista

Se construye mediante los resultados
de la busqueda documental.

Incluye:

- Identificacion del perfil ficticio.
- Vacante analizada.
- Cobertura documental.
- Requisitos con referencias.
- Requisitos pendientes.
- Advertencias de interpretacion.

### 16.2. Resumen avanzado con Gemini

El resumen avanzado organiza las evidencias
en una explicacion mas detallada.

Incluye:

- Descripcion profesional documental.
- Relacion entre las referencias y la oferta.
- Evidencias localizadas.
- Aspectos pendientes de verificar.
- Orientacion para la entrevista.

La generacion avanzada requiere configuracion
de Gemini y confirmacion del uso de
informacion ficticia.

Los resultados generativos deben contrastarse
con los documentos originales.

## 17. Interview Copilot

El asistente genera entrevistas personalizadas
a partir de los requisitos de la oferta y
las evidencias documentales recuperadas.

La respuesta debe contener entre seis
y diez preguntas estructuradas.

Cada pregunta incorpora:

- Requisito relacionado.
- Pregunta tecnica.
- Justificacion.
- Referencia documental.
- Explicacion para el entrevistador.
- Conceptos tecnicos.
- Pregunta de seguimiento.

La finalidad es preparar una conversacion
profesional y facilitar la comprobacion
humana de los conocimientos.

No se generan decisiones automaticas
de aceptacion o rechazo.

## 18. Generacion de informes PDF

El asistente permite exportar informes
profesionales mediante ReportLab.

El informe puede incluir:

1. Identificacion del perfil y la vacante.
2. Resumen ejecutivo.
3. Cobertura documental.
4. Evidencias por requisito.
5. Aspectos pendientes.
6. Entrevista personalizada.
7. Supervision humana y limitaciones.

La generacion del PDF utiliza los resultados
ya disponibles en la aplicacion.

No requiere una nueva llamada a Gemini
para exportar la informacion.

El informe puede generarse aunque todavia
no exista una entrevista personalizada.

## 19. Gestion de vacantes

La aplicacion permite conservar vacantes
y recuperar informacion de revision.

La persistencia facilita continuar
una demostracion en otro momento.

El usuario puede relacionar documentos
ficticios con las vacantes y registrar
observaciones de revision.

Estas observaciones no constituyen
decisiones automatizadas de contratacion.

## 20. Experiencia de usuario

El flujo de trabajo se organiza de manera
secuencial dentro del asistente.

El usuario puede:

1. Introducir una oferta.
2. Comprender sus requisitos.
3. Consultar la base de talento.
4. Incorporar documentos adicionales.
5. Configurar la cobertura documental.
6. Consultar evidencias.
7. Comparar documentos.
8. Preparar una entrevista.
9. Descargar un informe.
10. Guardar la vacante.

La aplicacion mantiene la identidad visual
del prototipo original.

La separacion entre resultados documentales,
contenido generativo y advertencias facilita
la interpretacion de la informacion.

No se han realizado estudios externos
de usabilidad o accesibilidad.

## 21. Pruebas automatizadas

La validacion local de SmartRecruit AI V2
ha completado 124 pruebas automatizadas.

| Grupo | Pruebas superadas |
|---|---:|
| Suites de datos, ML y frontal | 73 |
| Funcionalidades del asistente | 29 |
| Integracion SQLite y Gemini simulado | 10 |
| Contenido de informes PDF | 6 |
| Validacion de documentos PDF | 6 |
| Total | 124 |

Resultado observado:

    124 passed in 12.03s

La suite especifica del asistente contiene
51 pruebas automatizadas.

Resultado observado:

    51 passed in 1.41s

Las pruebas verifican:

- Umbrales de cobertura documental.
- Requisitos duplicados.
- Requisitos pendientes.
- Base de talento vacia.
- Resumen ejecutivo.
- Validacion estructural de entrevistas.
- Confirmacion de uso ficticio.
- Persistencia SQLite.
- Deteccion de documentos duplicados.
- Recuperacion y busqueda documental.
- Eliminacion de registros.
- Integracion simulada con Gemini.
- Gestion de respuestas vacias.
- Gestion de JSON incorrecto.
- Generacion y contenido de informes.
- Restricciones del lector PDF.

Las pruebas de integracion utilizan bases
de datos temporales y respuestas simuladas.

No requieren consumir tokens de Gemini.

La superacion de todas las pruebas ejecutadas
no implica una cobertura completa del codigo.

## 22. Seguridad y privacidad

Se han establecido medidas de proteccion
para el entorno de demostracion.

| Medida | Estado |
|---|---|
| Exclusiones de archivos .env | Configuradas |
| Exclusiones de secretos Streamlit | Configuradas |
| Exclusiones de bases de datos locales | Configuradas |
| Consultas SQL parametrizadas | Implementadas |
| Limites de documentos PDF | Implementados |
| Confirmacion de uso ficticio | Implementada |
| Supervision humana | Documentada |
| Deteccion de duplicados | Implementada |

Durante la revision inicial se analizaron
84 archivos textuales mediante patrones
habituales de credenciales.

No se detectaron coincidencias con los
patrones analizados.

Tambien se inspeccionaron tres curriculums
ficticios y un fragmento del informe
PDF de demostracion.

La comprobacion de dependencias mediante
pip check no detecto incompatibilidades.

Estas comprobaciones no constituyen una
auditoria integral de seguridad.

No se ha completado una auditoria del
historial de Git ni una evaluacion
independiente de privacidad.

La aplicacion no debe recibir curriculums
reales ni informacion personal sensible.

## 23. IA responsable

El sistema mantiene los siguientes principios:

- Supervision humana.
- Transparencia de las referencias.
- Separacion entre evidencia e interpretacion.
- Comunicacion de incertidumbre.
- Ausencia de decisiones automaticas.
- Restriccion a perfiles ficticios.
- Separacion del modelo predictivo historico.
- Reconocimiento de las limitaciones.

La cobertura documental no se utiliza
como una puntuacion de idoneidad.

Los resultados de Gemini pueden contener
errores, omisiones o interpretaciones
incorrectas.

La confirmacion de uso ficticio no equivale
a un mecanismo automatico de anonimización.

No se afirma que el sistema este libre
de sesgos ni que cumpla por si solo
todos los requisitos regulatorios.

## 24. Matriz de riesgos

| Riesgo | Medida aplicada | Limitacion residual |
|---|---|---|
| Alucinaciones de IA | Respuestas estructuradas y referencias | Posibles errores semanticos |
| Coincidencias incorrectas | Fragmentos y paginas | Requiere revision humana |
| Falsos negativos | Umbral configurable | Variaciones terminologicas |
| Exposicion de credenciales | Variables de entorno y gitignore | Auditoria no exhaustiva |
| Datos personales | Uso restringido a perfiles ficticios | No existe anonimización automatica |
| Duplicados | SHA-256 | No detecta todas las versiones |
| Documentos invalidos | Validaciones de entrada | No sustituye analisis de malware |
| Sesgos | Ausencia de decisiones automaticas | Posibles sesgos documentales y generativos |
| Dependencia externa | Validacion de respuestas | Disponibilidad de Gemini |
| Instrucciones maliciosas | Separacion de instrucciones y documentos | Sin auditoria adversarial independiente |

## 25. Instalacion y ejecucion

Desde la raiz del repositorio:

    python -m venv .venv

Activar el entorno en Windows PowerShell:

    .\.venv\Scripts\Activate.ps1

Instalar dependencias:

    python -m pip install -r requirements-lock.txt

Crear la configuracion local:

    Copy-Item .env.example .env

Configurar una clave propia de Gemini
en el archivo .env.

La clave no debe publicarse en GitHub.

Ejecutar la aplicacion:

    python -m streamlit run app/dashboard.py

Abrir:

    http://localhost:8501

Si el puerto esta ocupado puede utilizarse
otro puerto disponible.

Las funcionalidades generativas requieren
conexion a Internet y una configuracion
valida del proveedor.

## 26. Reproduccion de pruebas

Ejecutar la suite del asistente:

    python -m pytest tests/test_recruitment.py -v

Ejecutar la suite completa:

    python -m pytest -q

Comprobar dependencias:

    python -m pip check

Comprobar compilacion:

    python -m compileall -q app src tests

La suite completa puede requerir los
datos y modelos locales de las fases
anteriores del proyecto.

## 27. Demostracion academica

El repositorio incorpora documentos
de demostracion ficticios.

| Perfil | Especializacion |
|---|---|
| Perfil A | Data Engineer |
| Perfil B | Data Analyst |
| Perfil C | Cloud and DevOps Engineer |

Los ejemplos permiten demostrar diferencias
en las referencias documentales disponibles.

La carpeta docs/demo contiene ejemplos
de analisis de ofertas, consultas de talento,
entrevistas e informes PDF.

Los ejemplos representan artefactos de
demostracion y no evaluaciones de personas reales.

## 28. Criterios de aceptacion

| Criterio | Estado |
|---|---|
| Analisis estructurado de ofertas | Implementado |
| Persistencia de documentos | Implementada |
| Deteccion de duplicados | Validada |
| Busqueda de evidencias | Implementada |
| Cobertura configurable | Validada |
| Comparativa documental | Implementada |
| Resumen ejecutivo | Implementado |
| Entrevista personalizada | Implementada |
| Exportacion PDF | Validada |
| Gestion de vacantes | Implementada |
| Pruebas automatizadas | 124 superadas |
| Revision inicial de credenciales | Completada |
| Validacion externa independiente | Pendiente |
| Auditoria formal de seguridad | Pendiente |
| Auditoria formal de equidad | Pendiente |
| Aprobacion para contratacion real | No aprobado |

## 29. Limitaciones

- Dependencia de la disponibilidad de Gemini.
- Posibles errores en respuestas generativas.
- Ausencia de OCR.
- Busqueda basada en referencias textuales.
- Posibles coincidencias ambiguas.
- Ausencia de evaluacion externa independiente.
- Ausencia de auditoria formal de equidad.
- Ausencia de auditoria integral de seguridad.
- Ausencia de estudios externos de usabilidad.
- Persistencia orientada a demostracion local.
- Restriccion a perfiles ficticios.

El asistente no acredita competencias
ni determina la idoneidad profesional.

## 30. Evaluacion de preparacion

| Ambito | Decision |
|---|---|
| Investigacion academica | GO |
| Demostracion con perfiles ficticios | GO |
| Asistencia documental experimental | GO |
| Contratacion real | NO-GO |
| Decisiones automatizadas | NO-GO |
| Despliegue en produccion | NO-GO |

Las conclusiones del modelo predictivo
original permanecen vigentes.

La ampliacion funcional no demuestra
una mejora de su capacidad predictiva.

## 31. Trabajo futuro

Las posibles lineas de investigacion incluyen:

1. Evaluacion sistematica de respuestas generativas.
2. Medicion de precision y exhaustividad documental.
3. Evaluacion de resistencia a prompt injection.
4. Incorporacion de OCR.
5. Mejora de la busqueda semantica.
6. Evaluacion formal de equidad.
7. Controles de acceso y retencion de datos.
8. Estudios externos de usabilidad.
9. Evaluacion independiente de seguridad.
10. Analisis regulatorio antes de cualquier uso real.

Estas actuaciones no se presentan como
funcionalidades actualmente validadas.

## 32. Conclusion

SmartRecruit AI V2 amplía el proyecto original
mediante un asistente documental basado en
inteligencia artificial generativa.

El producto integra:

- Ingenieria de datos.
- Machine Learning.
- Interpretabilidad.
- Inteligencia artificial generativa.
- Procesamiento documental.
- Persistencia SQLite.
- Desarrollo de interfaces.
- Generacion de informes.
- Pruebas automatizadas.
- Gobernanza de IA.

La ampliacion demuestra como una investigacion
con capacidad predictiva limitada puede
complementarse mediante herramientas
de asistencia documental.

El valor del proyecto reside en la
integracion tecnologica, la reproducibilidad,
la trazabilidad y la comunicacion de limites.

La decision final es favorable para
demostracion academica con perfiles ficticios,
pero no para contratacion real o produccion.

---

## 33. Evidencias visuales y validacion tecnica

Las siguientes evidencias corresponden a una demostracion
academica del asistente con perfiles ficticios y una oferta
simulada de Data Engineer.

Las coincidencias documentales no constituyen una evaluacion
de idoneidad profesional ni acreditan competencias.

### Validacion tecnica

| Comprobacion | Resultado |
|---|---|
| Version de Python | 3.12.10 |
| Dependencias | Sin conflictos |
| Compilacion | Correcta |
| Pruebas especificas del asistente | 51/51 |
| Pruebas automatizadas totales | 124/124 |
| Pruebas fallidas | 0 |
| Capturas de demostracion | 12 |

[Consultar evidencia de validacion tecnica](../evidencias/asistente_v2/validacion_tecnica.txt)

### Galeria de evidencias funcionales

#### 33.1. Pantalla principal de Recruitment Copilot

Interfaz general y navegacion del asistente.

![Pantalla principal de Recruitment Copilot](../evidencias/asistente_v2/capturas/01_asistente_general.png)

#### 33.2. Analisis inteligente de la oferta

Extraccion de responsabilidades y requisitos profesionales mediante Gemini.

![Analisis inteligente de la oferta](../evidencias/asistente_v2/capturas/02_analisis_oferta.png)

#### 33.3. Diccionario tecnico

Definiciones, ejemplos y utilidad de las tecnologias.

![Diccionario tecnico](../evidencias/asistente_v2/capturas/03_requisitos_tecnicos.png)

#### 33.4. Talent Discovery

Consulta documental de 36 perfiles de demostracion.

![Talent Discovery](../evidencias/asistente_v2/capturas/04_busqueda_talento.png)

#### 33.5. Cobertura documental configurable

Filtro del 70% sobre los requisitos seleccionados.

![Cobertura documental configurable](../evidencias/asistente_v2/capturas/05_cobertura_documental.png)

#### 33.6. Evidencias documentales

Referencias textuales con identificacion de pagina y termino.

![Evidencias documentales](../evidencias/asistente_v2/capturas/06_evidencias_documentales.png)

#### 33.7. Resumen ejecutivo avanzado

Contenido generado por Gemini sujeto a revision humana.

![Resumen ejecutivo avanzado](../evidencias/asistente_v2/capturas/07_resumen_ejecutivo.png)

#### 33.8. Comparativa documental

Visualizacion de referencias localizadas y requisitos pendientes.

![Comparativa documental](../evidencias/asistente_v2/capturas/08_comparativa_perfiles.png)

#### 33.9. Interview Copilot

Generacion de ocho preguntas contextualizadas para un perfil ficticio.

![Interview Copilot](../evidencias/asistente_v2/capturas/09_entrevista_personalizada.png)

#### 33.10. Informe profesional PDF

Exportacion individual con resumen documental basico y cobertura.

![Informe profesional PDF](../evidencias/asistente_v2/capturas/10_informe_pdf.png)

#### 33.11. Gestion de vacantes

Interfaz de almacenamiento y recuperacion de vacantes y observaciones.

![Gestion de vacantes](../evidencias/asistente_v2/capturas/11_gestion_vacantes.png)

#### 33.12. Talent Pool

Base SQLite con 36 perfiles, 36 documentos y 12 areas profesionales.

![Talent Pool](../evidencias/asistente_v2/capturas/12_talent_pool.png)

### Consideraciones sobre las evidencias

Las capturas ilustran el funcionamiento del prototipo
en un escenario de demostracion concreto.

Las respuestas generativas pueden contener afirmaciones
excesivamente concluyentes y requieren revision humana.
La presencia de referencias en un CV no acredita experiencia.

Las pruebas automatizadas no sustituyen una auditoria
independiente de seguridad, equidad o calidad generativa.

---

## Documentacion relacionada

- [Entrega 01 - Ideas de producto](01_ideas_producto.md)
- [Entrega 02 - Datos y preparacion](02_datos_y_preparacion.md)
- [Entrega 03 - Machine Learning](03_machine_learning.md)
- [Entrega 04 - Frontal y UX](04_diseno_frontal_ux.md)
- [Documentos de demostracion](../demo/)
- [Repositorio principal](../../README.md)

---

SmartRecruit AI V2 | Trabajo Final de Master | 2026

Uso exclusivo de investigacion y demostracion academica.
