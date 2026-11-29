# Reporte de revisión de coherencia — Informe de Patty Salvador

7 de noviembre de 2026 · Eduardo Marin

## Datos de la revisión

| Campo | Detalle |
| --- | --- |
| Documento | SALVADOR_PATTY_INFORME_rev (versión convertida a Markdown) |
| Título del proyecto | Aplicación móvil con integración de un LLM para la gestión de órdenes de trabajo en el Departamento de Mantenimiento. Caso de estudio: ESPODI |
| Estudiante | Salvador Patty Camacho |
| Revisor | Mgr. Eduardo Enrique Marin Garcia, Profesor Guía |
| Alcance de la revisión | Coherencia del documento: hilo problema → objetivos → desarrollo → evaluación → conclusiones, y consistencia interna entre capítulos, tablas y anexos |
| Fuera de alcance | Contenido de las figuras e imágenes (no legibles en la versión Markdown), estilo de redacción general y formato de página |

Cada observación se clasifica en una de siete categorías y en una de tres severidades:

| Severidad | Criterio |
| --- | --- |
| Alta | Rompe el hilo lógico del trabajo o contradice una afirmación central; un tribunal lo detectaría y cuestionaría. Corrección obligatoria antes de la defensa. |
| Media | Inconsistencia entre secciones, tablas o anexos que debilita la argumentación sin invalidarla. Corrección recomendada. |
| Baja | Errata, término inconsistente o detalle de forma. Corrección en la revisión final. |

| Código | Categoría |
| --- | --- |
| A | Hilo problema – objetivos – resultados – conclusiones |
| B | Alcance y límites frente al desarrollo |
| C | Coherencia metodológica (planificación frente a ejecución y pruebas) |
| D | Consistencia interna de datos y especificaciones |
| E | Marco teórico y referencias |
| F | Terminología |
| G | Forma, referencias cruzadas y erratas |

## Resumen ejecutivo

El informe es sólido en lo técnico y bien documentado, pero tiene 39 observaciones de coherencia: 6 de severidad alta, 17 media y 16 baja. El capítulo 4 y los anexos están bien trazados entre sí, y los datos numéricos verificados (SUS, tasas de éxito, totales de pruebas y casos de aceptación) cuadran.

Las observaciones altas se concentran en tres puntos:

- **El problema no se cierra.** La formulación presenta efectos (errores en el cierre, poca confiabilidad, tiempo de revisión del supervisor) que ni la evaluación ni las conclusiones retoman, y una de las causas declaradas (verificar si el técnico tomó conocimiento de sus OTs) no tiene respuesta en la solución.
- **La narrativa no coincide con la cronología.** La operación sin conexión se presenta como requisito desde el Sprint 0 (incluso justifica la elección de MVVM), pero se implementó después de la prueba de usabilidad.
- **El alcance no está delimitado de forma única.** Se dice que la implementación se limita a Suministros, pero la carga inicial cubre toda la planta, y la exportación "compatible con SAP" omite el número de OT y otros campos obligatorios del cierre en SAP.

| Categoría | Alta | Media | Baja | Total |
| --- | --- | --- | --- | --- |
| A. Hilo problema – objetivos – resultados – conclusiones | 3 | 2 | 0 | 5 |
| B. Alcance y límites frente al desarrollo | 1 | 2 | 1 | 4 |
| C. Coherencia metodológica | 1 | 5 | 0 | 6 |
| D. Consistencia interna de datos y especificaciones | 1 | 3 | 4 | 8 |
| E. Marco teórico y referencias | 0 | 3 | 2 | 5 |
| F. Terminología | 0 | 1 | 4 | 5 |
| G. Forma, referencias cruzadas y erratas | 0 | 1 | 5 | 6 |
| **Total** | **6** | **17** | **16** | **39** |

## Observaciones detalladas

Las observaciones se ordenan por categoría y, dentro de cada una, por severidad. La columna Ubicación usa la numeración del informe.

### A. Hilo problema – objetivos – resultados – conclusiones

| ID | Ubicación | Observación | Recomendación | Severidad |
| --- | --- | --- | --- | --- |
| A1 | 1.2.2 Formulación | Los "elevados precios de licenciamiento" se presentan como causa de los errores en el cierre y de la poca confiabilidad de la información. El costo de las licencias no provoca errores: es una restricción que justifica una solución a medida. Lo mismo ocurre con la viñeta 7 de 1.2.1. | Reformular el problema solo con las causas operativas (equipos insuficientes, pantalla SAP compleja, texto libre). Llevar el costo de licencias a antecedentes tecnológicos y justificación. | Alta |
| A2 | 1.2 → 4.6 → Conclusiones | Los efectos del problema (errores en el cierre, poca confiabilidad, 45 min de revisión del supervisor, variabilidad de las descripciones) no se miden en la evaluación ni se retoman en las conclusiones. Estas recorren los objetivos específicos, pero no dicen si el problema se resolvió. Las propias recomendaciones admiten que falta medirlo. | Añadir una conclusión general que vuelva a la formulación del problema, apoyada en la evidencia disponible (P2, P3, tasas de éxito). Declarar de forma explícita lo que no se midió como limitación del estudio. | Alta |
| A3 | 1.2.1 viñeta 2; 1.6 párr. 2; 4.5 | La situación problemática dice que el supervisor no puede verificar si el personal tomó conocimiento de sus OTs. La solución no responde a esto: no hay notificación al asignar una OT ni acuse de lectura de los comunicados. Las notificaciones push se envían solo por comunicado personal y en el aviso de fin de turno. | Implementar una notificación al asignar una OT o un acuse de lectura. Si no se implementa, ajustar la viñeta y la justificación para que no prometan lo que el sistema no hace. | Alta |
| A4 | 4.6.3, Tabla 27; Conclusiones párr. 3 | La conclusión sobre la estandarización destaca el 100 % de respuestas que respetan la plantilla. Omite que solo el 73 % fue aceptado por el sistema en la versión 3, y que los técnicos calificaron la fidelidad del texto con 2,5 sobre 5 (P1). Después de corregir las unidades no se volvió a evaluar el conjunto de 15 descripciones: solo se verificó un caso (AC-16). | Repetir la evaluación con la versión corregida y reportar la nueva tasa de aceptación. Presentar en la conclusión los tres indicadores (plantilla, aceptación y fidelidad percibida). | Media |
| A5 | Conclusiones párr. 2 y 4 | Las conclusiones afirman cosas que el cuerpo no desarrolla. La "política de contraseñas seguras" solo aparece en el caso AC-02 del Anexo 11. La compatibilidad del Excel exportado con las macros de carga a SAP no se verificó (P4 = 4/5, sin caso de prueba). | Describir la política de contraseñas en 4.2. Matizar la compatibilidad con SAP o documentar una prueba con el Excel de macros real. | Media |

### B. Alcance y límites frente al desarrollo

| ID | Ubicación | Observación | Recomendación | Severidad |
| --- | --- | --- | --- | --- |
| B1 | 1.1.1; 1.5; 4.4.1; AC-25; Recomendaciones | No hay una unidad de análisis única. Los límites dicen que la implementación se limita al área de Suministros. Pero en 1.1.1 "Suministros" es a la vez un área servida y uno de los tres sectores (Taller, Suministros, Infraestructura). La importación hace la "carga inicial de toda la planta", AC-25 crea los 5 supervisores del departamento, y el resumen y el problema hablan de 60 técnicos. | Definir con precisión la población usuaria (área o sector, número de supervisores y de técnicos) y usarla de forma consistente en el resumen, el problema, los límites, las pruebas y las recomendaciones. | Alta |
| B2 | 1.1.1; 2.1.3; Tabla 1 | El caso de estudio es ESPODI, pero menos de la mitad de los técnicos pertenece a ESPODI y el SAP es "propiedad del cliente" (1.1.1). En cambio, 2.1.3 habla del "sistema SAP de ESPODI". La Tabla 1 estima costos "para ESPODI" sin indicar para cuántos usuarios. | Aclarar quiénes son los usuarios del sistema (personal de ESPODI o todo el departamento). Corregir 2.1.3 y declarar el número de usuarios usado en la Tabla 1. | Media |
| B3 | 1.4; 1.5; Tabla 8; HU-17; 4.6.4 | La importación de OTs aparece en el alcance, pero no en el Sprint 4. Según 4.6.4 se incorporó después de la prueba de usabilidad "para cargar el historial", y los límites hablan de "OTs históricas". Sin embargo, HU-17 crea OTs con las mismas reglas que la aplicación: quedan nuevas, asignadas y sin cierres. | Precisar si se importan OTs planificadas o un historial. Reflejar la funcionalidad en la planificación como requisito agregado durante el proyecto. | Media |
| B4 | 1.4; HU-19, HU-20 | El alcance de comunicados incluye la categoría (seguridad, mantenimiento, producción, general), pero ninguna historia de usuario ni caso de aceptación la contempla. | Incluir la categoría en un criterio de aceptación de HU-19. | Baja |

### C. Coherencia metodológica (planificación frente a ejecución y pruebas)

| ID | Ubicación | Observación | Recomendación | Severidad |
| --- | --- | --- | --- | --- |
| C1 | 2.2.2.1; Tabla 11; 4.6.4 | La operación sin conexión se presenta como requisito desde el inicio. En 2.2.2.1 se dice que MVVM se eligió por el escenario de cierre sin conexión, y la Tabla 11 (definida en el Sprint 0) lista la tolerancia a la pérdida de señal. Pero 4.6.4 indica que el registro sin conexión se implementó el 23 y 24 de octubre, a pedido de los técnicos, después de la prueba de usabilidad. No figura en ningún sprint. | Contar la cronología real: requisito surgido en la validación con usuarios, que la arquitectura permitió absorber (4.1.3 ya lo sugiere). Ajustar la justificación de MVVM y la Tabla 11, o registrar la funcionalidad en el backlog y en un sprint. | Alta |
| C2 | Tablas 4 a 10 | La planificación no refleja lo construido. El Sprint 1 no incluye cuentas de supervisor ni de administrador, ni grupos (HU-02 a HU-05). El Sprint 4 no incluye la importación de OTs ni la hoja Resumen. El Sprint 5 no menciona el resumen al supervisor. El restablecimiento de contraseña se agregó después. La Tabla 10 no tiene fechas, y aunque se declaran sprints de 1 a 3 semanas, ninguno dura 3. | Agregar una tabla "planificado frente a ejecutado" con fechas reales, historias por sprint y desvíos. | Media |
| C3 | 2.7.2; 3 introducción; 3.1.3 | El capítulo 3 afirma que Kanban limita el trabajo en curso, hace explícitas las políticas y mide el flujo. Sin embargo, 3.1.3 no define límites WIP ni políticas de paso entre columnas, y no se reporta ninguna métrica (tiempo de ciclo, rendimiento). | Declarar los límites WIP y las políticas usadas en Trello y reportar al menos una métrica de flujo. Si no se aplicaron, retirar esa afirmación. | Media |
| C4 | 1.3.2; Tabla 10; 4.1.2; 4.4.1; 4.5.1 | Los objetivos, los sprints y los módulos no están alineados. El objetivo 3 agrupa OTs y LLM en un solo módulo. La Tabla 10 los separa ("módulo de gestión de OTs" y "módulo de estandarización") y el capítulo 4 los vuelve a unir. El backend tiene "siete módulos" que nunca se enumeran, la importación es "un módulo propio" y en 4.5.1 aparece un "módulo de notificaciones" dentro de un "mecanismo". | Incluir una matriz de trazabilidad: objetivo → sprint → historias de usuario → módulo del backend → pruebas. Enumerar los siete módulos y usar la misma denominación en todo el documento. | Media |
| C5 | 1.1.1; cap. 3 introducción; Anexo 1 | Las fuentes del relevamiento no coinciden. En 1.1.1 son "entrevistas a supervisores y técnicos" y la revisión del flujo en SAP. En el capítulo 3, "entrevistas con un supervisor". El Anexo 1 contiene una sola entrevista a un supervisor (20/02/2026) y no se cita en el cuerpo. | Unificar la descripción del relevamiento, citar el Anexo 1 en 1.1.1 e incluir las otras entrevistas, si las hubo. | Media |
| C6 | 2.8.3; Tabla 25; 4.6.5; Tabla 32; Anexo 11 | Según el marco teórico, las pruebas de aceptación se hacen desde la perspectiva del usuario final, pero los casos los ejecutó el desarrollador y el supervisor los validó. Además, todos los casos de importación y exportación, de administración y de comunicados son Should, y el criterio de aceptación exige solo los Must. Por eso los objetivos específicos 4 y 5 quedan fuera del criterio de aceptación. | Explicar la forma en que el supervisor participó en la validación. Asignar prioridad Must al menos a un caso central de cada objetivo específico, o justificar por qué no. | Media |

### D. Consistencia interna de datos y especificaciones

| ID | Ubicación | Observación | Recomendación | Severidad |
| --- | --- | --- | --- | --- |
| D1 | 1.1.1; 4.1.6; HU-12; 4.4.4; Tabla 22 | La exportación se presenta como compatible con el Excel de macros de carga a SAP, y 4.1.6 dice que el cierre guarda "los mismos campos de cierre de SAP". Pero 1.1.1 indica que el cierre en SAP exige el número de orden, el código de registro y el puesto de trabajo. Ninguno de esos campos está en HU-12 ni en las 18 columnas exportadas. El número de OT llega en la plantilla de importación (columna "OT"), pero el modelo de datos no lo guarda. | Incluir una tabla de correspondencia entre los campos de SAP y los del sistema. Guardar y exportar el número de OT de SAP, o explicar cómo resuelve la macro esa correspondencia. | Alta |
| D2 | Tablas 16 y 18; HU-04, HU-09, HU-14, HU-15; AC-05 | Las historias de usuario y los endpoints no coinciden. HU-15 permite borrar ubicaciones, pero no hay endpoint DELETE. GET /ubicaciones-tecnicas está restringido al administrador, aunque el supervisor necesita listarlas para crear una OT (HU-09, HU-14). HU-04 y AC-05 permiten restablecer la contraseña de técnicos y supervisores, pero solo existe /supervisores/{id}/restablecer-password. | Completar o corregir las tablas de endpoints para que cada criterio de aceptación tenga su ruta y su rol. | Media |
| D3 | 1.1.2, Tabla 1 | Los costos anuales no explican su cálculo. Por ejemplo, IBM cuesta USD 40 000 para 25 usuarios y la tabla pone ≈ USD 120 000, y SSAM cuesta ≈ USD 1 700 por usuario y la tabla pone ≈ USD 111 000, sin indicar número de usuarios ni supuestos. La fila "Infraestructura adicional" vale "Parcial" para todos y no distingue entre opciones. Las fuentes de precios ("fuentes de mercado") no se citan. | Agregar una nota con la fórmula y los supuestos (usuarios, soporte del 22 %). Citar las fuentes de precios. Agregar una columna con la solución propuesta y los criterios que la diferencian (LLM, operación sin conexión). | Media |
| D4 | 4.2.4; 4.3; 1.1.1 | El token JWT dura 4 horas, pero el turno dura 8. No se explica qué pasa con los cierres en cola sin conexión si el token vence antes de recuperar la señal. | Explicar cómo se comporta la cola cuando el token vence (renovación, nuevo inicio de sesión, conservación de la cola). | Media |
| D5 | 4.1.2; 1.4; Tabla 13 | Se dice que la aplicación móvil no tiene reglas de negocio, pero la aplicación valida los campos obligatorios (alcance) y su arquitectura tiene una capa de dominio (Tabla 13). | Precisar que la autoridad de las reglas es el backend y que la aplicación solo hace validaciones de interfaz. | Baja |
| D6 | 1.5; 4.1.6; 4.5.3 | Las imágenes se guardan en PostgreSQL, pero de las diez tablas descritas solo comunicados las menciona, y solo guarda "el nombre de la imagen". No se dice dónde está el contenido binario. | Indicar la columna o la tabla que guarda la imagen y corregir el número de tablas si corresponde. | Baja |
| D7 | 1.1.1; 4.1.6; 4.4.3 | La profesión se clasifica de forma distinta en cada lugar: personal "mecánico y eléctrico", grupo planificador "mecánico, eléctrico o electrónico" y sistema "eléctrico, mecánico o electromecánico". El paso de electrónico a electromecánico no se justifica. | Justificar la correspondencia o adoptar la clasificación de SAP. | Baja |
| D8 | Tabla 31; Anexo 10; Tabla 29 | En la Tabla 31, P5 corresponde al supervisor y en el Anexo 10 al administrador. P6 es para "Todos" (tres participantes), pero tiene una sola respuesta. En la Tabla 29, T3 falló con facilidad 6 y A3 necesitó ayuda con facilidad 7, y ninguno de los dos casos se comenta. | Corregir los roles y registrar las tres respuestas de P6. Comentar los dos casos de la Tabla 29. | Baja |

### E. Marco teórico y referencias

| ID | Ubicación | Observación | Recomendación | Severidad |
| --- | --- | --- | --- | --- |
| E1 | 2.2.2.1; 2.3.1; 2.3.3; 2.3.5; 2.6.1; 2.6.2 | El marco teórico mezcla teoría con decisiones del proyecto: la selección de MVVM, de Python y de FCM, el uso síncrono de SQLAlchemy, el rechazo de Structured Outputs y la elección de GPT-4o-mini. El caso de MVVM es el más marcado: la justificación del proyecto va antes de la definición del patrón. | Dejar en el capítulo 2 solo los conceptos. Llevar las justificaciones de selección a 4.1 (por ejemplo, a una tabla de decisiones tecnológicas). | Media |
| E2 | Cap. 2 en relación con los caps. 3 y 4 | Se usan conceptos centrales que el marco teórico no desarrolla: Scrumban (la metodología declarada en el resumen y en la Figura 2), las características y estilos de arquitectura de Richards y Ford (base de 4.1), vertical slicing, historias de usuario con INVEST y MoSCoW (solo mencionados), el formato Dado / Cuando / Entonces y la evaluación de la salida de un LLM. | Añadir subsecciones breves, al menos sobre Scrumban, características de arquitectura y evaluación de LLM. | Media |
| E3 | 2.1.2; 2.4.2; 2.4.5; 2.6; 2.6.1; 1.1.2 | Varias citas no respaldan lo que se afirma. Flutter (2026b), "Testing Flutter apps", se usa para definir Flutter. Flutter (2026c), "Store key-value data", sostiene el concepto offline-first. OpenAI (2026b), sobre salidas estructuradas, sostiene lo de temperatura baja. SAP (2026) es la página de EAM, pero se usa para precios de SSAM. Vaswani (2017) se usa para definir un LLM y aparece sin "et al.". Tavares (2006) se usa para afirmar que el departamento adopta su escala de prioridad, sin mostrar la correspondencia con las prioridades 1 a 4 de SAP. | Revisar cada cita y reemplazarla por la fuente adecuada. Completar la autoría de Vaswani et al. Mostrar la correspondencia entre la escala de Tavares y la de SAP. | Media |
| E4 | 2.3.4; 2.3.5; 2.2.2.1 | Hay contenidos fuera de lugar: bcrypt está dentro de JWT, las notificaciones push dentro de "Tecnologías de backend" y MVVM dentro de Clean Architecture. | Crear una subsección de seguridad (JWT y bcrypt) y otra de servicios externos, o renombrar las secciones. | Baja |
| E5 | Bibliografía | La bibliografía es sobre todo documentación web de productos. Hay poca literatura académica sobre el núcleo del aporte: uso de LLM para normalizar texto técnico o registros de mantenimiento. | Incorporar dos o tres artículos arbitrados sobre LLM aplicados a registros de mantenimiento o normalización de texto. | Baja |

### F. Terminología

| ID | Ubicación | Observación | Recomendación | Severidad |
| --- | --- | --- | --- | --- |
| F1 | 4.1.6; 4.3; Anexo 11 (AC-18, AC-20) | Los estados de la OT cambian de nombre: en el cuerpo son "asignada, en\_progreso, cerrada" y en el Anexo 11 aparecen "En proceso" y "Finalizada". | Usar los mismos nombres de estado en el texto, las tablas, la interfaz y los anexos, o explicar la correspondencia. | Media |
| F2 | Título del Anexo 12; 4.6.5; Conclusiones | El anexo se titula "Carta de aceptación" y el texto la llama "carta de satisfacción". | Unificar la denominación según lo que dice la carta. | Baja |
| F3 | Resumen; 4.6.4; Conclusiones | Los participantes de la prueba de usabilidad se describen como "personal de ESPODI", "del Departamento de Mantenimiento" y "de ESPODI". | Usar una sola descripción de los participantes. | Baja |
| F4 | HU-02; HU-03; 4.1.6; 4.4.3 | "Turno" y "horario" se usan indistintamente para supervisores y grupos. | Definir ambos términos (turno 1, 2 o 3 frente a hora de entrada y salida) y usarlos de forma consistente. | Baja |
| F5 | 4.6.4; Conclusiones párr. 6 | Se habla de "siete correcciones", pero dos de ellas son funcionalidades nuevas: el registro sin conexión y la importación de OTs. | Distinguir entre correcciones y nuevos requisitos surgidos en la validación (relacionado con C1 y B3). | Baja |

### G. Forma, referencias cruzadas y erratas

| ID | Ubicación | Observación | Recomendación | Severidad |
| --- | --- | --- | --- | --- |
| G1 | 4.3.3 | El texto remite a la "Tabla 15" (historias de usuarios) para el comportamiento cuando se rechaza la estandarización. Debería remitir a la Tabla 19, o a HU-13 en la Tabla 17. | Corregir la referencia y revisar todas las referencias cruzadas del documento. | Media |
| G2 | Tabla 17, HU-14 | El criterio 1 de HU-14 repite el enunciado de la historia. Además, HU-14 duplica el criterio 1 de HU-09. | Redactar un criterio verificable, o fusionar HU-14 con HU-09. | Baja |
| G3 | Tabla 6 | La celda de tareas del Sprint 2 repite el párrafo introductorio. | Eliminar el texto repetido. | Baja |
| G4 | Varias | Erratas: "/tecnicos/{id}/estad" (Tabla 16), "enpoints" (4.2.2), "HTTPS.." (4.1.5), "sincronizando,sincronizado" (2.2.2.1), "Sin ttbjo. real" (1.1.1), "después al envío" (HU-19), "Dialogo" (Anexo 7), "ordenes" y "Ordenes" sin tilde (3.2.3, Figura 15), "gestiona" en minúscula al inicio de oración (Oracle, 1.1.2), oración incompleta en la pregunta 8 del Anexo 1, y "me dedico este trabajo a mí mismo" (Dedicatoria). | Corregir las erratas y hacer una lectura ortográfica completa. | Baja |
| G5 | Índices; Introducción | Los índices de tablas y de figuras no tienen números de página, y la paginación de los anexos vuelve a empezar en 1. La introducción describe los cuatro capítulos, pero no menciona conclusiones, recomendaciones ni anexos. El Anexo 1 no se cita en el cuerpo. | Regenerar los índices, completar la descripción de la estructura y citar todos los anexos. | Baja |
| G6 | 1.1.2; Tabla 1 | El formato numérico se mezcla: "USD 40,000" junto a "USD 1.700" y "≈ 120.000". | Adoptar un único separador de miles según la norma de la carrera. | Baja |

## Recomendaciones priorizadas y dictamen

Dictamen: el informe requiere correcciones antes de pasar al tribunal. Las seis observaciones altas son obligatorias; se resuelven sobre todo reescribiendo y reorganizando lo que ya existe, con poco desarrollo adicional.

Orden de trabajo sugerido para el estudiante:

1. **Cerrar el hilo del problema (A1, A2, A3).** Reformular 1.2.2 sin el costo de licencias como causa. Decidir si se implementa la notificación de OT asignada o se ajusta la viñeta 2. Añadir una conclusión general que vuelva al problema y declare lo que no se midió.
2. **Contar la cronología real (C1, C2, B3, F5).** Agregar la tabla "planificado frente a ejecutado" e identificar como requisitos emergentes de la validación el registro sin conexión, la importación de OTs y el restablecimiento de contraseña. Ajustar 2.2.2.1 y la Tabla 11 en consecuencia.
3. **Delimitar el alcance (B1, B2, D1).** Fijar una población usuaria única y documentar la correspondencia de campos entre la aplicación y SAP, incluido el número de OT.
4. **Trazabilidad (C4, D2).** Incluir la matriz objetivo → sprint → historias de usuario → módulo → pruebas, enumerar los siete módulos y alinear los endpoints con las historias de usuario.
5. **Evidencia de la evaluación (A4, A5, C6).** Repetir la evaluación del prompt con la versión corregida, reportar los tres indicadores en la conclusión y revisar las prioridades Must de los casos de aceptación.
6. **Marco teórico (E1, E2, E3).** Separar teoría de decisiones, agregar Scrumban, características de arquitectura y evaluación de LLM, y corregir las citas.
7. **Revisión final de forma (D5–D8, E4, E5, F1–F4, G1–G6).** Unificar la terminología, corregir las referencias cruzadas y las erratas, y regenerar los índices.

Después de la siguiente entrega se verificará cada observación por su ID. Se pide al estudiante que adjunte una tabla de respuesta que indique, para cada ID, la sección modificada.
