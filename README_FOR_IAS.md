# Retomar el artículo en otra PC

Guía para asistentes de IA y colaboradores. Actualizada el 31 de diciembre de 2026. Hablar con Gabriel en español.

## Punto de partida

1. Clona el repositorio completo con Git en una ruta corta. Los archivos de continuidad se omiten de los archivos descargables que genera Git.
2. Lee [AGENTS.md](AGENTS.md) y los tres documentos de continuidad completos. Empieza por [Nueva PC](contexto/NUEVA_PC.md), [Iniciar conversación](contexto/INICIAR_CONVERSACION.md) y [Memoria compartida](contexto/MEMORIA_COMPARTIDA.md). Las entradas más recientes de cada sección indican qué sigue vigente.
3. Ejecuta `git status -sb` y `git log -1 --oneline`. Confirma que estás en el proyecto de sismos. Si hay trabajo de otra persona, consérvalo.
4. Antes de cada commit, amend, push, despliegue, depósito, correo o envío, pide la autorización específica de Gabriel. Una autorización anterior no se hereda. Esto se aplica también a Fable y a Opus. Comprueba los enlaces del artículo y del artefacto antes de cada push. Cualquier excepción requiere autorización expresa para ese push.

## Estado de la ronda 16b · 31 de diciembre de 2026

**31 dic 2026 · Ronda 16b.** El segundo arbitraje interno, realizado con Gemini Neon, cerró con tres votos favorables sobre los mismos doce documentos y el mismo paquete de reproducción que examinó Astra. No exigió correcciones ni nuevos experimentos. La entrega sigue en `outputs/exact_parent_search/envio/revision_16_2026-12-30/ronda_16b/`. El manuscrito continúa sin enviar. La aprobación de los autores del 27 de diciembre se refiere a otra versión.

**31 dic 2026 · Antes del envío.** Cotejar las instrucciones vigentes de Earth Science Informatics y la vía de suscripción sin cargos. Obtener la ratificación de los tres autores para la entrega exacta y su declaración de IA. Resolver la carta y decidir si se repite iThenticate. La publicación de otra versión de Zenodo, el despliegue del observatorio, el envío y cada nueva operación de commit o push requieren permisos específicos.

Para identificar la entrega, comprueba el SHA-256 de `SHA256SUMS.txt` (`913406242c64119455e7ac63a34ce6ffdd304dd6977a6b3fef8e1fd69a978a98`) y de `ESM_6.zip` (`f2433a3aafb16ac49a10c5879f14f2ff1f183e2720d06e36f572521f0a3d774f`). El ZIP usa `209f63b` como base para las dependencias externas. El repositorio incluye ahora las fuentes y resultados de las revisiones posteriores.

Las copias de pruebas y los directorios de revisiones anteriores se archivan en privado, fuera de Git. Para recuperar una carpeta trasladada, consulta el inventario y el registro de traslado de su respaldo, comprueba las huellas y restaura solo los archivos necesarios en una ubicación vacía. No sobrescribas la entrega actual con una capa antigua. La copia de migración, el archivo privado y los documentos de envío deben viajar aparte del clon público.

## Antecedente local · 30 de diciembre de 2026

**30 dic 2026 · Cierre local de la ronda 16b.** La entrega actual está en `outputs/exact_parent_search/envio/revision_16_2026-12-30/ronda_16b/`. Tres revisores GPT-6.3 Astra Ultra por separado emitieron APPROVE tras revisar las mismas doce piezas y ESM_6.zip. Es evaluación interna. Se mantuvo la tilde en Hurtado Avilés para Eric y Gabriel. La figura 3 sigue enlazada en la página 16. La versión web local abre en inglés con aspecto claro y azul. La versión pública no se desplegó. No se modificó el estado de GitHub ni de Zenodo.

**30 dic 2026 · Cierre local de la ronda 16b.** Si Gabriel lo solicita, usar fuera del repositorio los tres encargos de Fable 5.2 en `outputs/exact_parent_search/envio/fable_5_2_ronda_16b/`, sin trasladar votos. Pedir la ratificación de los tres autores para estos archivos y la declaración de IA. Revisar `outputs/exact_parent_search/envio/revision_16_2026-12-30/editorial_ronda_16b/CONTROL_EDITORIAL.md`. El portal devuelve el título de las instrucciones sin cuerpo. Se verificaron revisión simple anónima y suscripción sin APC. Obtener autorizaciones específicas antes de iThenticate, commit, push, despliegue, nueva publicación o envío. Volver a cotejar los enlaces antes de cualquier push.

**30 dic 2026 · Cierre local de la ronda 16b.** Se incorporó la revisión de Eric, con 32 anotaciones y el dictamen en Word. El artículo pasó de 43 a 40 páginas. La tabla 5 mide la masa de probabilidad excluida antes del reajuste y la tabla 6 separa ajuste, dominio e historia de evaluación. La tabla 7 distingue clasificación y separación de las puntuaciones. Dos votos favorables y una revisión menor en la 16 motivaron precisar las capacidades de hoja y los pares de límites comparados en QTM. Se comprobaron las 145 páginas, las 244 citas, los tres enlaces ORCID y la réplica limpia con 23 órdenes. No se repitieron los ajustes de GPU ni los tiempos. Las lecturas de continuidad expusieron antecedentes, sin compartir votos entre revisores. No hay envío editorial.

Para cambiar de PC, aplicar la capa privada `Revision_Astra_ronda_16b_local_209f63b.zip` después de `Revision_Astra_ronda_15c_local_209f63b.zip`. Consultar `outputs/exact_parent_search/envio/revision_16_2026-12-30/INFORME_RONDA_16.md` y `outputs/exact_parent_search/envio/revision_16_2026-12-30/CONTROL_DE_VERSIONES_16.json`. No incluir informes, biblioteca personal, aprobaciones ni borradores editoriales en Git. Conservar la revisión 15c como antecedente.

## Ronda 15c local · antecedente del 30 de diciembre de 2026

**30 dic 2026 · Cierre local de la ronda 15c.** La entrega vigente está en `outputs/exact_parent_search/envio/revision_15_2026-12-30/ronda_15c/`. Tres revisores independientes GPT-6.3 Astra Ultra dieron APPROVE a la misma versión tras las lecturas 15, 15b y 15c. Es una revisión interna. El manifiesto SHA-256 de los doce Word y PDF es `7f24075ac08e9499a2b883fe65fb36d606f36700d82a71a64e03253d123211c2` y el de ESM_6.zip es `c56cc8fa622cfa46f40303b3df665786ff38739ce9a3b4be9e48b3c101a88d78`. Leer en privado `outputs/exact_parent_search/envio/revision_15_2026-12-30/INFORME_RONDA_15.md`. GitHub y HEAD siguen en `209f63b` como base. Las modificaciones siguen locales.

**30 dic 2026 · Cierre local de la ronda 15c.** Pedir la ratificación de la 15c a José Manuel, Eric y Gabriel, incluida la verificación humana del uso de IA. Ver `outputs/exact_parent_search/envio/revision_15_2026-12-30/editorial_ronda_15c/USO_IA_PARA_AUTORES.txt`. La frase de aprobación definitiva se retiró hasta que conste esa ratificación. Comprobar con los autores la situación del trabajo anterior. Revalidar portal, normas de la revista, tarifas de suscripción, campos de IA y admisión de ESM_6.zip. El informe de iThenticate es anterior. Conservar las cinco bajas antiguas fuera del trabajo. Se necesita autorización expresa e individual para cada carga, commit, push, publicación o envío.

**30 dic 2026 · Cierre local de la ronda 15c.** Se corrigieron la fecha de la versión de Kasahara, el diagnóstico por evento de HS2011, la atribución de la ganancia de información a Rhoades et al. (2011) y el entorno de ejecución. Se aclararon los empates, los 7300 días, la regla de viaje y la frontera de 20 km en S12. Los cinco pasajes de IA pasaron de 203 a 164 palabras. Se comprobaron 147 páginas, 245 citas y la reproducción en limpio con las 21 órdenes, cuatro controles y seis Word. Las 57.793 cifras previas conservan su valor. La biblioteca privada sigue con 90 PDF. El nuevo trabajo de Rhoades está enlazado y falta su PDF local. Sin commit, push, cargas ni solicitudes editoriales.

Para cambiar de PC, restaurar la copia privada anterior y aplicar `Revision_Astra_ronda_15c_local_209f63b.zip` después de `Dictamenes_y_consulta_IA_14c_PRIVADO.zip`. Mantener los dictámenes, las pruebas privadas, la correspondencia y los PDF personales fuera de Git. Una copia de GitHub por sí sola omite estos cambios locales.

## Ronda 14c local · antecedente del 30 de diciembre de 2026

**30 dic 2026 · Dictamen de Fable y consulta de IA de la 14c.** Fable 5.2 emitió tres MINOR REVISION sobre las huellas de la 14c. Las cuatro correcciones obligatorias no afectan a la declaración de IA. C sugirió, como opción, una remisión desde la página 38 a Implementation y al recurso 4. No se ha incorporado.

**30 dic 2026 · Dictamen de Fable y consulta de IA de la 14c.** El borrador privado para consultar los cinco pasajes con los coautores está en `editorial_ronda_14c/USO_IA_14c_PARA_ERIC_Y_JOSE_MANUEL.txt`. Esta consulta no sustituye la ratificación final. Si Gabriel encarga corregir la revisión, comprobar fecha del commit de Kasahara, sensibilidad de HS2011, atribución a Rhoades et al. y entorno de ejecución antes de regenerar y revalidar la edición.

**30 dic 2026 · Ronda 14c.** Edición de revisión en `outputs/exact_parent_search/envio/revision_14_2026-12-30/ronda_14c/`, con el manuscrito, cinco suplementos documentales y la réplica. Manifiesto `28052aa2d1dc2f7a4632be6ae4251e00b889399ec297a1df61282d6ab099f2fb` y ESM_6.zip `d2a6caab696dd68d4bf964558d415373f3598b11de046a9e5bb6025a4d480abb`. La 14b compartida permanece intacta. Solo cambian las declaraciones sobre IA de las páginas 13, 16, 28 y 38 y de la página 8 del recurso 4. La aprobación comunicada corresponde a la 14b. La frase se conserva como propuesta hasta ratificar la nueva redacción.

**30 dic 2026 · Ronda 14c.** Ver `outputs/exact_parent_search/envio/revision_14_2026-12-30/editorial_ronda_14c/CONTROL_EDICION.md`. La página de la revista sigue sin instrucciones visibles. Revalidar las normas, el formulario y la vía de suscripción sin cargos antes del envío. Cualquier nueva carga, commit, push, publicación o envío requiere autorización específica.

**30 dic 2026 · Ronda 14c.** Se actualizaron la fuente del artículo y las del recurso 4, su Word y PDF y el archivo de réplica. Pasaron el cotejo de texto y enlaces de las 244 citas. Se revisó la maquetación. Las 96 referencias formales y los cinco preprints se cotejaron con el índice local. El respaldo privado reúne 85 publicaciones y cinco preprints. GitHub, en `209f63b`, conserva 13 PDF. Ninguna carga, publicación, commit ni push.

Para migrar en privado, después de `Aprobacion_14b_autores_209f63b.zip` aplicar `Revision_14c_local_209f63b.zip` y conservar `Biblioteca_completa_14c_PRIVADA_90_PDF.zip` para la biblioteca personal. Los PDF privados se excluyen de Git y del paquete de revisión.

## Ronda 14b con aprobación de autoría · antecedente del 30 de diciembre de 2026

**30 dic 2026 · 14b con aprobación de autoría.** Gabriel comunicó la aprobación de Eric y José Manuel y pidió incorporar la aprobación completa como autor de correspondencia. Se tomó su instrucción como conformidad con las dos frases previstas en la ficha. Edición vigente en `outputs/exact_parent_search/envio/revision_14_2026-12-30/ronda_14b_autores/`. El manifiesto es `c906c4a0fa5fb1f3bb00fa2463d90ba67def2695c4b4fb4ae9bf1add2a926986` y ESM_6.zip es `eb6126b8f00c302770c82f3fb854d8558d2742805d7c640a3eee012d73d3a46f`. Las entradas anteriores sobre la ratificación pendiente y el encargo anterior se conservan como antecedentes.

**30 dic 2026 · 14b con aprobación de autoría.** Usar exclusivamente `outputs/exact_parent_search/envio/fable_5_2_ronda_14b_autores/PROMPT_FABLE_5_2_RONDA_14b_AUTORES.md` para el nuevo arbitraje de Fable 5.2. La carta y ficha locales están en `editorial_ronda_14b_autores/` junto a la carpeta de la entrega. Revalidar las condiciones, los formatos admitidos, las políticas de IA y la vía de suscripción sin cargos al volver Springer. Los informes de iThenticate anteriores son de otras versiones. No realizar cargas, envío, publicación, commit ni push sin autorización expresa para cada acción.

**30 dic 2026 · 14b con aprobación de autoría.** El único cambio del artículo son las dos frases de la página 38. Se comprobaron los doce documentos, el texto y la maquetación, la navegación bibliográfica y el archivo de réplica. En el ZIP solo cambiaron la fuente del manuscrito y su manifiesto. La base 14b se conservó. Para traslado aplicar `Aprobacion_14b_autores_209f63b.zip` tras `Encargo_Fable_14b_209f63b.zip`. Sin commit, push ni envío.

## Ronda 14b anterior a la declaración · antecedente del 30 de diciembre de 2026

**30 dic 2026 · Encargo de Fable 5.2 para la ronda 14b.** Se prepararon el prompt del coordinador y tres encargos individuales independientes. El arbitraje de Fable sigue pendiente. Gabriel indica que Springer sigue fuera de línea. Se mantiene provisional la guía local del 21 de diciembre.

**30 dic 2026 · Encargo de Fable 5.2 para la ronda 14b.** En una sesión nueva de Fable 5.2 usar `outputs/exact_parent_search/envio/fable_5_2_ronda_14b/PROMPT_FABLE_5_2_RONDA_14b.md`. Entregar a cada árbitro solo su instrucción y una carpeta privada propia. Esperar los tres dictámenes sobre las mismas huellas antes de contrastarlos. Revalidar la guía y el formulario al restablecerse Springer.

Para migrar, aplicar `Encargo_Fable_14b_209f63b.zip` tras `Revision_Astra_ronda_14b_local_209f63b.zip`.

**30 dic 2026 · ronda 14b.** Los tres subagentes GPT-6.3 Astra con esfuerzo Ultra emitieron APPROVE sobre las mismas huellas tras dos pasadas. No quedan correcciones científicas obligatorias en estos dictámenes. Activos en `outputs/exact_parent_search/envio/revision_14_2026-12-30/ronda_14b/`, 147 páginas en seis documentos en Word y PDF más el archivo de réplica `ESM_6.zip`. SHA-256 del manifiesto de 12 documentos `cf5955e28e5ed66f547f7e9dc0f8ff3cf798862ecfaca0061f0740397c828b8c` y del sexto suplemento `c0ca17ba17b4f852846c09e32dbcd28e283b359029779af5b9bc2ea40c6ee1c6`. El informe y los dictámenes se conservan en privado. Base de Git `209f63b`. No hay aprobación de los autores sobre esta edición ni envío.

**30 dic 2026 · ronda 14b.** Fable dio tres revisiones menores a 13b. Se retiró la inferencia sobre una sola secuencia. Con HS2011 sin regionales ni 30 km de Hector Mine, G queda dentro con bloques de recuentos parecidos y debajo con bloques de igual duración. Sin el sur de 32.6° N además, los tres quedan debajo incluso con recuentos parecidos. Se añadieron las listas de los cinco mayores de cada muestra, las exclusiones y la verificación de tasas. En las 60 mediciones adicionales con 12 hilos fueron más rápidas las franjas mejoradas si w = 0 y el árbol si w = 1. Los tres revisores de Astra de la ronda 14 pidieron especificar la zona de GC2025, el desempate temporal por clave y la diferencia entre pérdida integrada y reasignación en la ecuación 5. Se corrigieron en la 14b. Se probó ESM_6 en copia de 209f63b. Las normas de Springer seguían incompletas, ver `REVISION_SPRINGER_ronda_14b.md`. Respaldo privado `Revision_Astra_ronda_14b_local_209f63b.zip` tras `Encargo_Fable_13b_209f63b.zip`. Se conservaron las bajas antiguas. Sin commit, push ni publicación.

**30 dic 2026 · ronda 14b.** Usar la entrega `Entrega_completa_ESI_ronda_14b.zip` y los borradores `editorial_ronda_14b/` dentro de `outputs/exact_parent_search/envio/revision_14_2026-12-30/`. Verificar con Earth Science Informatics que admite el sexto suplemento en ZIP, el formato y límite de tamaño, las condiciones de IA y la vía de suscripción sin cargos. Solicitar la ratificación de los tres autores sobre las mismas huellas antes de declarar aprobación. La aprobación del 27 de diciembre y el control anterior de iThenticate corresponden a otra edición. Pedir autorización específica antes de cualquier carga, actualización de Zenodo, commit, push o envío.

Leer `outputs/exact_parent_search/envio/revision_14_2026-12-30/INFORME_RONDA_14.md`. La entrega de revisión incluye Word, PDF, manifiesto y archivo de réplica. Nunca subir el respaldo privado ni la biblioteca bibliográfica. Preservar las huellas de cada revisión.

## Ronda 13b anterior · 30 de diciembre de 2026

La revisión de Fable terminó con tres votos MINOR REVISION. Las instrucciones de traslado y conclusiones de esa edición son históricas.

**30 dic 2026 · ronda 13b.** Los tres revisores independientes GPT-6.3 Astra con esfuerzo Ultra emitieron APPROVE en la segunda pasada sobre las mismas huellas, sin correcciones científicas obligatorias. Activos en `outputs/exact_parent_search/envio/revision_13_2026-12-30/ronda_13b/`, 146 páginas en seis documentos en Word y PDF más el archivo de réplica `ESM_6.zip`. SHA-256 del manifiesto de 12 documentos `f5081496552ed74a727f431669be6a44886a949656e605a06bf280f94949b3f1` y del sexto suplemento `e67ec4a013f5393821bec3a00be91e3cde7fa4f38c8294bc3c74a0091403cbb4`. El informe y los dictámenes se conservan en privado. Base de Git `209f63b`. No hay aprobación de los autores sobre esta edición ni envío.

- **30 dic 2026 · ronda 13b.** Se atendió la revisión de Fable de 12c. Se hicieron 237 ajustes para las comparaciones geográficas y se comprobaron 114 puntuaciones. Sin regionales ni un disco de 30 km de Hector Mine, G, S y F de HS2011 quedan dentro de la banda. GeoNet explicita 2012, el contraste de los recuentos por periodo y el carácter asignado de parte de las profundidades. Las Tablas S77–S79 están en el quinto suplemento. El sexto conserva programas y resultados hasta el día 30 y usa 186 entradas de una revisión fija. Se comprobó la regeneración en copia separada. Respaldo privado `Revision_Astra_ronda_13_local_209f63b.zip` después de `Encargo_Fable_12c_209f63b.zip`. No se tocó el material del 27, el depósito público ni las cinco bajas antiguas.
- **30 dic 2026 · ronda 13b.** Usar la entrega `Entrega_completa_ESI_ronda_13b.zip` y los borradores `editorial_ronda_13b/` dentro de `outputs/exact_parent_search/envio/revision_13_2026-12-30/`. Verificar con Earth Science Informatics que admite el sexto suplemento en ZIP, el formato y límite de tamaño, las condiciones de IA y la vía de suscripción sin cargos. Solicitar la ratificación de los tres autores sobre las mismas huellas antes de declarar aprobación. La aprobación del 27 de diciembre y el control anterior de iThenticate corresponden a otra edición. Pedir autorización específica antes de cualquier carga, actualización de Zenodo, commit, push o envío.
- Para el traslado, conservar la copia privada completa y verificar sus sumas. Los binarios de revisión, los dictámenes y la biblioteca no viajan en un clon de Git. No usar `paper/esi/out/` para la entrega actual. Al recompilar, elegir otra salida con `--out`.
- Consultar [las fuentes y el flujo de comprobación](paper/esi/README.md) y [el registro de análisis añadidos](research/triggering_limits/LATER_WORK.md). El material del 28 al 30 de diciembre no forma parte de Zenodo v1. No atribuir a GitHub archivos locales ni inventar un DOI para la versión 2.

## Ronda 12c · antecedente del 29 de diciembre de 2026

**29 dic 2026 · ronda 12c local.** Fue la edición examinada por Fable antes de la ronda 13. Los tres revisores de GPT-6.3 Astra, con esfuerzo ultra, emitieron APPROVE en la tercera pasada sobre los mismos doce archivos, sin correcciones obligatorias. El arbitraje es interno. Falta la confirmación de los tres autores sobre esta entrega exacta. Se mantienen las aprobaciones de la edición del 27 solo como antecedentes.

- Edición de trabajo en `outputs/exact_parent_search/envio/revision_12_2026-12-29/ronda_12c/`. Seis documentos, 142 páginas, en Word y PDF. SHA-256 de las doce huellas `9e5804e90b457e65b9c28c95df0127e95ef41426fc39481893a7e4014c200751`. Informe privado `INFORME_RONDA_12.md` en la carpeta superior.
- La declaración de disponibilidad identifica el material del 27 en Zenodo v1 y el del 28 en GitHub `209f63b`. El archivo `ronda_12c_material/ESI_reproduction.zip` añade los programas y resultados posteriores a esa base y las fuentes de las tablas. Acompaña a la edición en `Entrega_completa_ESI_ronda_12c.zip`. Este material sigue local.
- Para migrar, aplicar la capa privada `Revision_Astra_ronda_12_local_209f63b.zip` después de `Arbitraje_Fable_11b_209f63b.zip`. La carpeta `paper/esi/out` mantiene archivos del 27 de diciembre. Usar la ruta de la ronda 12c y una salida nueva al compilar.

- **Documentación.** [Cómo reconstruir el artículo](paper/esi/README.md), [restaurar catálogos](research/exact_parent_search/REPEAT.md), [repetir los ajustes](research/triggering_limits/README.md) y [cambios posteriores al protocolo](research/triggering_limits/LATER_WORK.md).
- **29 dic 2026 · Revisión 12c.** Primera pasada, 1 APPROVE y 2 MINOR REVISION. En 12b hubo 2 APPROVE y 1 MINOR REVISION por una indicación de hardware en la guía. En 12c se corrigió esa guía y se precisó el cociente de dispersión de ComCat en el suplemento 5. El análisis de sensibilidad de GeoNet reprodujo el caso principal y añadió dos selecciones. Los 54 ajustes convergieron. El cambio a 300 días fue +22.1 %, +20.3 % y +24.8 %, con iguales posiciones de G, S y F. Se revisaron las 142 páginas, las 243 citas enlazadas y los tres sellos. Se reconstruyeron las seis fuentes Word y los catálogos desde la base Git y el ZIP. El candidato de Zenodo está en `zenodo_v2_actual/`. HEAD sigue en `209f63b`, sin publicación ni envío.
- **ronda 12c.** Usar los borradores privados de carta, ficha y confirmación en `editorial_ronda_12c/` dentro de `outputs/exact_parent_search/envio/revision_12_2026-12-29/`. Resolver el acceso definitivo a `ESI_reproduction.zip`, revalidar normas y cargos de Springer y obtener la aprobación individual de esta versión. La página de la guía seguía sin contenido. Ningún informe previo de iThenticate sirve como resultado del nuevo Word. Cada carga, publicación, commit, amend, push, contacto o envío necesita permiso individual. No subir la biblioteca, los informes, los documentos privados ni incluir las cinco bajas antiguas.

## Ronda 11b · antecedente del 29 de diciembre de 2026

**Registro histórico.** Tres revisores internos de GPT-6.3 Astra con esfuerzo ultra dieron APPROVE a los mismos doce documentos de 11b, sin correcciones obligatorias. En la primera pasada de la ronda 11 hubo un APPROVE y dos MINOR REVISION. Los tres volvieron a evaluar por separado la versión corregida.

- **Copia privada.** La carpeta `outputs/exact_parent_search/envio/revision_astra_2026-12-29/` contiene `INFORME_RONDA_11.md`, `ronda_11b/`, `Articulo_y_cinco_suplementos_ESI_ronda_11b.zip`, las fuentes y los informes. Manifiesto SHA-256 `42f3364e3a3d7a3f0f6d628fd3a05889110e7b33fd190b23d4ae1a671f2a33d0`. El artículo tiene 40 páginas y los suplementos suman 100.
- **Cambios.** Se atendieron los siete puntos de la ronda 10. Se usó un solo cruce a M ≥ 2.5 en ambos catálogos (84/95/1 %). En 11b se precisaron la cota de D, la referencia de S23 y las diferencias entre los experimentos de simulación del protocolo y S39. Los ajustes de ETAS se conservaron. Pasaron 134 pruebas, 17 casos, los tres sellos y 241 citas.
- **Migración.** Aplicar `Revision_Astra_ronda_11_local_209f63b.zip` tras `Arbitraje_Astra_ronda_10_local_209f63b.zip`, siguiendo `outputs/traslado_privado_2026-12-26/LEEME_TRASLADO.md`. Verificar con `python -B -X utf8 outputs/exact_parent_search/envio/revision_astra_2026-12-29/verificar_entrega.py ronda_11b`. Las copias privadas y los informes quedan fuera de Git.
- **Siguiente paso.** Aprobación de 11b por los tres autores, actualizar la documentación de envío, verificar las condiciones de Springer y resolver iThenticate. Quedan pendientes la sincronización pública de las fuentes y de S73 y la decisión sobre Zenodo v2. Comprobar los enlaces antes de cada push. No existe permiso para commit, push, publicación, subida a iThenticate, correo ni envío editorial.

## Ronda 10 local · antecedente del 29 de diciembre de 2026

**Estado previo.** La ronda 10 incorporó los cuatro cambios pedidos por Claude a la ronda 9. El 29 de diciembre tres revisores independientes de GPT-6.3 Astra con esfuerzo ultra dieron **MINOR REVISION** a la ronda 10. Ningún APPROVE en esta versión. Se identificaron siete correcciones menores. El arbitraje dejó intactos los doce documentos. En la copia privada, consulta `outputs/exact_parent_search/envio/arbitraje_astra_ronda_10_2026-12-29/DICTAMEN_RONDA_10.md` y `CONTROLES.md`.

- **Edición.** `outputs/exact_parent_search/envio/opus_revision_2026-12-29/` (privada) contiene `ronda_10/`, `INFORME_RONDA_10.md`, `ENCARGO_REVISION_RONDA_10.md`, las fuentes y la propuesta `zenodo_v2/`. SHA-256 abreviados: manifiesto `7033a4201378`, PDF `0fa21b23979f`, Word `f284131b5c77`. Son 140 páginas.
- **Análisis nuevo.** `research/triggering_limits/added/regional_events.py` y `results/added/regional_events.json`, sin seguimiento en Git. HS2011 incluye un 11.7 % de sismos regionales; sin ellos, los efectos de 100 km y 300 días casi no cambian y F a 1000 días pasa a estar dentro de la banda.
- **Pendientes de revisión.** Unificar el umbral de magnitud al cruzar HS2011 y GC2025 (84/95/1 %), aclarar el filtro de 6 km/s, acotar el tamaño de los catálogos, precisar S52, S60, S68 y el alcance de la anchura de 1934 km en el suplemento 5. Los dictámenes no exigen rehacer la campaña GPU.
- **Siguiente paso.** Si Gabriel encarga las correcciones, regenerar los seis pares, comprobarlos y abrir una revisión independiente de esa nueva versión. Faltan la aprobación de los tres autores, actualizar la carta y el formulario y comprobar iThenticate, normas y tarifas. Springer devolvió HTTP 503. El programa y los resultados de los regionales siguen locales. No hay permiso vigente para commit, push, depósito, correo ni envío.
- **Migración privada.** Aplicar `Arbitraje_Astra_ronda_10_local_209f63b.zip` después de `Revision_Opus_5_6_ronda_10_local_209f63b.zip` siguiendo `outputs/traslado_privado_2026-12-26/LEEME_TRASLADO.md`. Los dictámenes y las comprobaciones se conservan fuera de Git.

## Ronda 9 local · antecedente del 28 de diciembre de 2026

**Estado actual.** Los nueve puntos de la ronda 8 se corrigieron en las fuentes. La primera revisión posterior obtuvo tres APPROVE internos, uno por especialidad, en sesiones independientes configuradas con GPT-6.3 Astra y esfuerzo Ultra. Los tres verificaron el mismo manifiesto de doce archivos. Esta edición está pendiente de la aprobación humana de los tres autores y de envío a la revista.

- **Edición de lectura.** La carpeta privada `outputs/exact_parent_search/envio/revision_astra_2026-12-28/` contiene `ronda_9/`, los dictámenes originales, `INFORME_RONDA_9.md` y `Articulo_y_cinco_suplementos_ESI_ronda_9.zip`. Huellas SHA-256 abreviadas del ZIP `645e757b0df7`, del manifiesto `7526da7e515e`, del Word `9d2f95ba6fa8` y del PDF `9e8a98d53daa`. Las versiones de otras carpetas, incluido `paper/esi/out/`, pueden ser anteriores.
- **Comprobaciones.** Los tres sellos se mantienen y las 240 citas pasan el verificador. La generación en una copia separada reprodujo los valores, las tablas y las 121 partes internas de los documentos Word. Se reconstruyeron las 200 muestras con las semillas archivadas y se comprobaron las integrales de las intensidades. No se repitieron todos los ajustes en GPU ni los tiempos.
- **Cambios locales.** La base pública sigue siendo `209f63b`. La guía de calibración distingue entre consultar los resultados distribuidos y generar réplicas nuevas. Se añadió `research/triggering_limits/calibration/check_repeat.py`, todavía sin seguimiento. Los archivos previos, los sellos y los resultados experimentales se conservan. Para cambiar de equipo hace falta la capa privada `Revision_Astra_ronda_9_local_209f63b.zip` además de las anteriores. No publicar dictámenes, biblioteca, archivos de lectura ni material de traslado.
- **Siguiente paso.** Recabar la aprobación y responsabilidad de los tres autores sobre la ronda 9. La declaración de aprobación definitiva de la edición anterior se retiró del texto visible. Se mantienen contribuciones y uso de IA. Los informes antiguos de iThenticate pertenecen a otra versión. Antes del envío, revisar con Gabriel la sincronización de las fuentes, las operaciones editoriales y las condiciones de Springer. Ningún permiso anterior autoriza un nuevo commit, push, depósito, correo o envío.

## Ronda 8 de Astra · antecedente del 28 de diciembre de 2026

**Antecedente.** Tres revisores internos independientes, configurados con GPT-6.3 Astra y esfuerzo Ultra, verificaron los doce archivos de la ronda 8. Los tres dictámenes son REVISE. Las aprobaciones anteriores de Opus quedan como antecedente. No circular la ronda 8 como definitiva ni pedir su aprobación a los autores.

El informe privado `outputs/exact_parent_search/envio/arbitraje_astra_ronda_8_2026-12-28/DICTAMEN_RONDA_8.md` enlaza los tres dictámenes originales y los controles reproducibles. La copia de traslado incluye la capa `Arbitraje_Astra_ronda_8_209f63b.zip` posterior a `Autores_ronda_8_209f63b.zip`. Mantener en privado los dictámenes y la biblioteca.

**Puntos de la ronda 8 resueltos en la 9.** La siguiente lista conserva el alcance del dictamen de partida.

- Demostración y algoritmos. Definir el umbral entre medias de componentes, separar el 61,65 % con reajuste del 7,72 % con umbral fijo para la convención de 0,1 m en QTM y precisar el denominador de eventos agrupados del criterio del 1 %.
- Estadística y ETAS. Distinguir intensidad acumulada y pronóstico inicial del total. Acotar el resultado de 100 km al suavizado elegido, separar las dos fases de ComCat, precisar la interpretación de la separación de 0,5 y la condición de estacionariedad.
- Geociencias y reproducción. Corregir la descripción de los ocho contribuyentes de QTM en S50, S51 y la p. 44 del suplemento 5. Separar en la guía de calibración la lectura de resultados archivados y la repetición en una carpeta de trabajo.

No se hallaron contraejemplos al teorema bajo sus supuestos. Coincidieron las huellas de las 200 muestras sintéticas reconstruidas y las del índice sobre los cinco catálogos. No se repitieron los ajustes completos en GPU ni los tiempos. Conservar el manifiesto actual y los protocolos sellados. La edición corregida requerirá sus propios archivos, comprobaciones, revisiones y aprobación de los tres autores. No hay autorización vigente para commit, push, publicaciones ni envíos.

## Revisión de Opus 5.6 · antecedente del 28 de diciembre de 2026

**Al cierre de Opus se habían atendido los ocho puntos de Fable en la ronda 8.** Se hicieron las 200 simulaciones nuevas, se regeneraron el artículo y los cinco suplementos (139 páginas) y se corrigió lo que señalaron ocho rondas de revisión. En la última, tres agentes de Claude Opus 5.6 dieron APPROVE a los mismos doce archivos. La ronda 8 fue una confirmación de los revisores de la ronda 7, porque entre ambas solo cambia una palabra. **No son revisiones de GPT-6.3 Astra**, que no estaba disponible, ni dictámenes de la revista.

- **Versión exacta.** `manuscript.pdf` empieza por `c2a27883c6a5` y `manuscript.docx` por `237aa3a95964` en SHA-256. Los doce archivos y su manifiesto están en `outputs/exact_parent_search/envio/opus_revision_2026-12-28/ronda_8/` de la copia privada.
- **En la misma carpeta.** `INFORME_CAMBIOS.md` resume los cambios por punto y por ronda. `revisiones/` guarda los dictámenes literales y el encargo neutral que se puede dar a otros revisores. `zenodo_v2/` es una propuesta local, sin publicar.
- **Simulaciones.** Plan, sello, programas y resultados en [calibration](research/triggering_limits/calibration/README.md). Los trabajos posteriores a los protocolos están fechados en [LATER_WORK.md](research/triggering_limits/LATER_WORK.md). En ese escenario, el límite de 300 días quedó bajo la banda en las 200, fuera verdadero o falso. La banda no permite decidir si la actividad termina a los 300 días.
- **Git.** La revisión está en `main` desde el commit `209f63b1176f563dcc98bfe2fb58b455f503ce81`, con commit y push autorizados por separado. Esas autorizaciones ya se usaron y no se heredan. Las cinco bajas antiguas en `paper/manuscript/out/` son ajenas. No incluirlas.

**Falta antes del envío.** Cada acción necesita la autorización específica de Gabriel.

1. Hecho el 28 de diciembre: los archivos nuevos que cita el artículo están en GitHub.
2. Aprobación de la versión exacta, con su título nuevo, por los tres autores. La del 27 de diciembre corresponde a una versión anterior.
3. Revisiones de Astra realizadas. Tras las correcciones, decidir si se actualiza y publica Zenodo v2 y si se repite iThenticate.
4. Revalidar normas y tarifas de la revista.
5. Comprobado el 28 de diciembre. La frase sobre Asayesh et al. (2023) está respaldada por el [artículo original](https://doi.org/10.1029/2023JB026377), pp. 4 y 7, sección 3.4. No se cotejaron por separado los valores de la tabla S3.

El borrador privado `MENSAJE_AUTORES_RONDA_8.txt` se encuentra junto al ZIP de Opus `Articulo_y_suplementos_ESI_ronda_8.zip` (SHA-256 `200232ebd48d…`). No se ha enviado. Conservarlo como antecedente. Identificar y aprobar la edición nueva tras resolver los dictámenes de Astra.

## Encargo original de Fable · resuelto, se conserva como referencia

### Ocho puntos señalados

1. **Alcance del procedimiento.** El resumen ya habla de puntuaciones. Métodos y Conclusiones aún usan *reject/prefer*. Con un límite verdadero de 300 días, G cruzó la banda inferior en 21/100 simulaciones de ComCat y en 14/15 con fuentes estrechas variables en el tiempo, frente a 6/15 con fuentes estrechas constantes (suplemento 5, S42 y S44). Distinguir capacidad predictiva, cambio respecto al ajuste completo y sesgo frente a la verdad conocida. Sin calibración independiente, presentar un diagnóstico descriptivo en título, texto, figuras, tablas, suplementos y salida de la herramienta. Preservar y explicar las etiquetas históricas. Los recuentos 82, 68 y 59 de ComCat prueban otros límites con datos generados a 300 días.
2. **Recuento fuera de muestra.** La referencia predice entre 20 y 38 % de exceso de eventos en los cuatro catálogos regionales. Mostrar el coste absoluto de cada modelo y su diferencia. Mantener G como contraste previsto de tasas ajustadas y F en paralelo como diagnóstico retrospectivo que usa el total observado. S y F suman lo mismo con distinta dispersión. Ver `research/triggering_limits/results/added/score_sensitivity/blocks.csv`.
3. **Dependencia y multiplicidad.** Recalcular G, S y F con 20, 10 y 5 bloques contiguos y documentar autocorrelación. Al reagrupar por cuartetos manteniendo dos dispersiones, en 300 días G y F cruzan la banda en cinco catálogos y S en tres. Comprobar cualquier umbral alternativo por separado. Las 116 comparaciones exploratorias no tienen control conjunto de error. El 84 % de coincidencias se refiere al catálogo HS2011 completo sobre el umbral, no a dos periodos idénticos de evaluación.
4. **Sensibilidad.** El aumento relativo de la fracción de fondo es 8.2–31.1 % con la selección principal, 8.2–60.9 % al variar los ocho suavizados y 2.8–60.9 % en 69 configuraciones más amplias. Precisar en el resumen y discutir la selección inestable. Comprobar los denominadores en S2, S21, S23 y S26.
5. **Demostración.** Justo tras la Proposición aclarar que la precisión relativa de 2⁻⁴⁴ de arcoseno y potencia es una hipótesis. Las mediciones de las bibliotecas probadas no la garantizan en todas las plataformas. Contrastar tiempos enteros, empates y dominio de `r_min` con ambas implementaciones. Aclarar la apertura de la raíz y el factor espacial `T[0]` en una hoja. Mantener separadas las garantías del procesador y de la GPU.
6. **Cronología.** Distinguir sellos locales y fechas públicas. Los artefactos conservados de desarrollo no prueban por sí solos cuándo ocurrió el primer ensayo. Documentar `score_sensitivity.py`, las pruebas posteriores y el nuevo estudio en notas fechadas externas a los protocolos congelados. No inventar prerregistro ni modificar el historial.
7. **Reproducción.** Zenodo v1 ya contiene instrucciones y 138 entradas en `EXTERNAL_INPUTS.sha256`, con dependencias fijadas a `26a04f0`. Explicar qué requiere GitHub, incluidos catálogos y generación editorial. Probar una restauración separada. Las nuevas simulaciones quedan fuera del depósito v1. No atribuirlas a ese DOI ni republicar datos de terceros. Preparar localmente lo necesario para una actualización posterior si procede.
8. **Coherencia.** Explicitar que 627–1071 corresponde a los 14 casos que cruzan la banda y 80–1071 a los 15. El intervalo 1.2–3.8 % usa la serie inicial y 0.8–3.8 % incluye ajustes de `added/chance.json`. Verificar con los datos y `paper/esi/build/model_values.py`. Distinguir dispersión de error frente a valores conocidos. Repasar magnitudes y GeoNet sin redondear, orden de llamadas a suplementos, atribuciones, pies, IA y referencias del dictamen. No confundir aspectos ya comprobados por Fable con errores. El cambio de descripción remota requiere permiso independiente.

### Experimento propuesto y condiciones de cierre (texto anterior a las corridas)

El diseño siguiente es una propuesta previa a las corridas. Opus debe verificar su viabilidad y documentar cualquier ajuste. Antes de generar datos, fijar hipótesis, semillas nuevas, celdas, exclusiones, tratamiento de fallos, criterio de comparación y precisión deseada. Separar calibración y evaluación si se decide ajustar umbrales.

- Punto de partida de 200 simulaciones nuevas, cinco catálogos por dos leyes generadoras (fin a 300 días o sin corte) por 20 réplicas, con fuentes estrechas y variables en el tiempo. Comparar con los controles estacionarios archivados, sin contarlos como corridas nuevas. Veinte réplicas por celda son un piloto. Informar incertidumbre Monte Carlo y ampliar si las inferencias lo requieren. Si el alcance no permite validar una prueba formal, limitar el alcance de las conclusiones.
- Revisar `research/triggering_limits/added/` y en particular `control.py`, `control_more.py`, `control_local.py`, `control_patches.py`, `other_models.py`, `judge_limit.py` y `score_sensitivity.py`. El generador estrecho anterior presupone el fin a 300 días. Implementar correctamente la ley sin corte y validar sus parámetros e integrales. Repetir selección de fondo y ajustes en cada réplica, conservar padres verdaderos y resultados por bloque, fallos y procedencia. Medir frecuencia de falsas alarmas y detección por escenario, sin generalizarla a una tasa universal. Hacer corridas reanudables. CUDA estaba disponible en esta PC con 8 GB y PyTorch 2.0.1+cu118. Comprobar de nuevo el entorno y las matrices de trabajo.
- Recalcular todos los valores nuevos, ejecutar ambos sellos y las pruebas científicas, regenerar también el arte afectado y comprobar cada página y enlace según las secciones siguientes. Documentar cambios y asistencia de IA reales. Las aprobaciones de autores e iThenticate previos se mantienen vinculados a sus propias versiones.
- Revisar cada candidato con tres subagentes independientes GPT-6.3 Astra, esfuerzo Ultra, si están disponibles. Uno para demostración y algoritmos, otro para estadística y ETAS y otro para geociencias, bibliografía y reproducción. Usar el mismo manifiesto SHA-256 de doce archivos. Pedir dictámenes sin orientar al resultado. Resolver hallazgos y repetir sobre la nueva versión hasta tres APPROVE auténticos o declarar el bloqueo. Si faltan esos modelos, informar y preparar el paquete para ellos, sin atribuirles revisiones ajenas.
- Sin commit, amend, push, publicación de Zenodo, cambio en GitHub, despliegue, correo, nueva carga a iThenticate ni envío editorial. Pedir a Gabriel permiso previo específico para cada acción. Conservar en privado la biblioteca, evidencias y borradores. Tras cambios científicos, volver a consultar a los tres autores antes del envío.

## Versión anterior y controles de autoría

**Corte del 27 de diciembre de 2026.** Los tres autores aprobaron el artículo y los cinco suplementos, confirmaron las contribuciones y asumieron la responsabilidad científica. Los dos ajustes acordados de la página 30 ya están aplicados. Se revisaron los dos informes de iThenticate del Word definitivo sin identificar correcciones necesarias. El envío a *Earth Science Informatics* sigue pendiente. El tipo previsto es **Methodology** por suscripción con costo total cero.

- [Fuentes del artículo y de los cinco suplementos](paper/esi/README.md). El título, la autoría y las afiliaciones están en [metadata.json](paper/esi/metadata.json).
- [Zenodo v1 · 10.5281/zenodo.25699670](https://doi.org/10.5281/zenodo.25699670) contiene los protocolos, programas, pruebas y resultados del estudio actual. La [guía](https://zenodo.org/records/25699670/files/00_Archive_guide.pdf?download=1) explica cómo usar el ZIP. El DOI identifica esos materiales. El [archivo del observatorio](https://doi.org/10.5281/zenodo.24361244) corresponde al estudio anterior.
- El ZIP de lectura aprobado tiene el prefijo SHA-256 `eecf46ecbe43`, el Word `5d2ab38c2334` y el PDF `f2f0746a207d`. Los archivos exactos y el control editorial se recuperan del respaldo privado. La copia pública permite reconstruirlos desde las fuentes.

| Para consultar | Abrir |
|---|---|
| Texto principal | [manuscript.md](paper/esi/manuscript.md) |
| Demostración actual | [Suplemento 1](paper/esi/online_resource_1.md) |
| Búsqueda exacta y observaciones posteriores al sello | [Reproducción](research/exact_parent_search/REPEAT.md) y [análisis adicionales](research/exact_parent_search/added/README.md) |
| Límites del modelo de réplicas | [Estudio de límites](research/triggering_limits/README.md) |
| Ejemplo de padres y familias | [Generador](tests/expected_parents.py) y [17 casos de referencia](tests/expected_parents.json) |
| Declaración de IA | Implementation y AI use declaration del artículo, notas posteriores al cierre en los suplementos 2 y 3 y Use of language models en el [suplemento 4](paper/esi/online_resource_4_text.md) |

Gabriel Hurtado Avilés escribió el borrador original del manuscrito antes de facilitarlo a Claude. La declaración de la p. 30 reconoce la ayuda para revisar y corregir el artículo. La p. 13 recoge el uso científico y las pp. 11 y 23 identifican la ayuda con el código de las figuras 2 y 8. Los autores prepararon la bibliografía inicial y después Claude y Gemini sugirieron añadir o retirar referencias, según la p. 8 del suplemento 4. Eric Abraham Hurtado Avilés y Gabriel Hurtado Avilés usaron ChatGPT con GPT-6.3 Astra en revisiones distintas. La primera trató la demostración y la segunda incluyó el observatorio. El índice se compara con el cálculo exhaustivo bajo hipótesis explícitas. El lema del filtro del procesador no se extiende a la tarjeta gráfica. GeoNet se analiza desde los valores originales. El redondeo del sitio puede cambiar lo que se selecciona cerca de un umbral.

## Citas enlazadas

La nueva copia de lectura conserva las 130 páginas y el texto de la versión aprobada. Contiene 241 enlaces de las citas a 129 entradas bibliográficas en los seis documentos y siete identificadores enlazados directamente a arXiv. En Word se sigue una cita con Ctrl+clic según la configuración. En PDF basta un clic. La entrada bibliográfica abre el DOI o la página pública del recurso. La colección privada de artículos debe permanecer fuera de Git.

El ZIP con enlaces tiene el prefijo SHA-256 `dc9a8f559c38` y su Word `826d7351ee1f`. Están en `outputs/exact_parent_search/envio/citas_946cc16/` del respaldo privado. El informe de iThenticate corresponde al Word aprobado `5d2ab38c2334`. Mantener las dos versiones separadas hasta decidir con Gabriel cuál se va a enviar. Las fuentes actuales generan la copia con enlaces. El commit `946cc16` conserva el generador anterior.

Para comprobar los seis archivos después de generarlos, ejecutar `python -B -X utf8 paper/esi/build/check_citation_links.py` desde la raíz. Si aún no se hizo la exportación a PDF, añadir `--word-only`.

## Comprobar una copia limpia

Los comandos se ejecutan desde la raíz en PowerShell. Usar Python 3.10 de 64 bits en un entorno virtual, las [versiones registradas](research/requirements-article.txt) y Node.js. La repetición de los ajustes y de las pruebas de GPU necesita una tarjeta NVIDIA compatible y la compilación de PyTorch para CUDA indicada en el archivo. Las tablas y los documentos se generan con los resultados guardados.

```powershell
python -I -B -X utf8 research/exact_parent_search/data/package_catalogs.py restore
python -I -B -X utf8 research/exact_parent_search/data/prepare_catalogs.py --summary outputs/exact_parent_search/CATALOGS.json
python -B -X utf8 research/exact_parent_search/experiments/freeze.py --check
python -B -X utf8 research/triggering_limits/experiments/freeze.py --check
python -B -X utf8 research/triggering_limits/calibration/seal.py --check
python -B -X utf8 tests/expected_parents.py --check
```

Los tres sellos deben indicar `unchanged`. Mantener siempre `--summary` en la preparación para que el resumen local vaya a `outputs/`. Si un sello difiere, revisar la copia, las versiones instaladas y los finales de línea antes de continuar. Conservar los sellos y los originales. Usar directorios separados bajo `outputs/` para los cálculos nuevos.

Para consultar los tiempos guardados y regenerar los documentos basta con los resultados que ya están en el repositorio. Para tomar tiempos nuevos, sigue las instrucciones de cada experimento en una copia de trabajo independiente. Usa destinos vacíos para las corridas nuevas y conserva juntos los resultados y las referencias de cada plan. Algunos ejecutores reutilizan celdas terminadas y podrían mezclar mediciones. La búsqueda exhaustiva de `research/exact_parent_search/experiments/card.py` carga las DLL de Windows `nvrtc64_*.dll` y `nvcuda.dll` y requiere una GPU NVIDIA compatible. La tabla de tiempos no se recalcula al exportar el Word.

## Comprobaciones añadidas tras el protocolo

La comparación original de log-verosimilitudes de los sucesos posteriores es G. Al igualar los recuentos totales, el diagnóstico por suceso S y el contraste con la integral por bloque F tienen la misma suma y pueden tener distinta dispersión. Las tablas S67 y S68 del suplemento 5 documentan la sensibilidad en las series observadas. Los controles antiguos conservan información parcial. La herramienta actual guarda las dos integrales por bloque y las tres puntuaciones.

```powershell
python -B -X utf8 research/triggering_limits/added/count_geometry.py --check
python -B -X utf8 research/triggering_limits/added/test_score_sensitivity.py
python -B -X utf8 research/triggering_limits/added/test_judge_limit.py
python -B -X utf8 research/triggering_limits/added/score_sensitivity.py
```

Compara los cuatro archivos de `outputs/triggering_limits/added/score_sensitivity/` con los de `research/triggering_limits/results/added/score_sensitivity/`. El [ejemplo de los seis pasos](research/triggering_limits/README.md#reproduce-the-six-step-example) necesita GPU y una réplica por ley. Sirve para verificar el programa. Para estimar frecuencias se requieren simulaciones repetidas.

## Reconstruir el artículo

```powershell
python -B -X utf8 paper/esi/build/build_all.py --only values tables word
```

En Windows con Microsoft Word instalado, ejecutar después `python -B -X utf8 paper/esi/build/build_all.py --only pdf` una sola vez y revisar cada página. El destino local es `paper/esi/out/`. El generador ya encuentra las cifras de la demostración en el clon. Conservar como fuentes los Markdown y los scripts. Los archivos `values.json`, `online_resource_4.md` y `online_resource_5.md` se generan.

## Recuperar la versión aprobada en otra PC

1. Conserva el clon de GitHub y extrae el respaldo privado en una carpeta distinta. Sigue el orden de `outputs/traslado_privado_2026-12-26/LEEME_TRASLADO.md` y comprueba `SHA256SUMS.txt`. Las capas antiguas pueden contener versiones previas de los README.
2. Consulta `outputs/exact_parent_search/envio/aprobacion_2026-12-27/CONTROL.md`. El paquete `Articulo_y_suplementos_ESI_aprobados.zip` contiene los doce documentos de lectura. Compara las huellas antes de reutilizarlos. La versión aprobada conserva los tres ORCID, las dos vistas interactivas de la figura 3 y los vínculos del suplemento 4.
3. Mantén privados los informes, las confirmaciones de autoría, los borradores de la carta y del formulario y la bibliografía con restricciones. No sustituyas el paquete aprobado por una nueva exportación ni repitas la carga en iThenticate sin indicación expresa.

## Antes del envío, después de la revisión científica

- Consultar las normas y tarifas vigentes de *Earth Science Informatics*. En la consulta del 30 de diciembre la página específica no mostró las instrucciones completas. Verificar de nuevo al preparar el envío. Comprobar los permisos de terceros y los requisitos de declaración de IA. Conservar la vía de suscripción sin APC, color impreso de pago ni extras con cargo.
- Usar los borradores privados de `outputs/exact_parent_search/envio/revision_13_2026-12-30/editorial_ronda_13b/`. Poner la fecha efectiva en la carta al hacer el envío y confirmar la aprobación de los tres autores antes de declararla. Cotejar los datos con el portal, seleccionar los formatos solicitados y revisar el PDF de envío y los enlaces de la figura 3. Si cambia el contenido aprobado, volver a consultarlo con los autores.
- Solicitar a Gabriel autorización específica para el envío editorial. La autorización para actualizar GitHub no incluye enviar el manuscrito, modificar el depósito o desplegar el sitio. El ejemplo «Padres y familias» se puede verificar localmente con las 17 pruebas anteriores.
