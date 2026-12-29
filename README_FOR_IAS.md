# Retomar el artículo en otra PC

Guía para asistentes de IA y colaboradores. Actualizada el 28 de diciembre de 2026. Hablar con Gabriel en español.

## Punto de partida

1. Clona el repositorio completo con Git en una ruta corta. Los archivos de continuidad se omiten de los archivos descargables que genera Git.
2. Lee [AGENTS.md](AGENTS.md) y los tres documentos de continuidad completos. Empieza por [Nueva PC](contexto/NUEVA_PC.md), [Iniciar conversación](contexto/INICIAR_CONVERSACION.md) y [Memoria compartida](contexto/MEMORIA_COMPARTIDA.md). Las entradas más recientes de cada sección indican qué sigue vigente.
3. Ejecuta `git status -sb` y `git log -1 --oneline`. Confirma que estás en el proyecto de sismos. Si hay trabajo de otra persona, consérvalo.
4. Antes de cada commit, amend, push, despliegue, depósito, correo o envío, pide la autorización específica de Gabriel. Una autorización anterior no se hereda. Esto se aplica también a Fable y a Opus. Comprueba los enlaces del artículo y del artefacto antes de cada push. Cualquier excepción requiere autorización expresa para ese push.

## Revisión de Opus 5.6 · 28 de diciembre de 2026

**Estado actual: ocho puntos atendidos y versión `ronda_8` lista para los autores. No enviar aún.** Se hicieron las 200 simulaciones nuevas, se regeneraron el artículo y los cinco suplementos (139 páginas) y se corrigió lo que señalaron ocho rondas de revisión. En la última, tres agentes de Claude Opus 5.6 dieron APPROVE a los mismos doce archivos. La ronda 8 fue una confirmación de los revisores de la ronda 7, porque entre ambas solo cambia una palabra. **No son revisiones de GPT-6.3 Astra**, que no estaba disponible, ni dictámenes de la revista.

- **Versión exacta.** `manuscript.pdf` empieza por `c2a27883c6a5` y `manuscript.docx` por `237aa3a95964` en SHA-256. Los doce archivos y su manifiesto están en `outputs/exact_parent_search/envio/opus_revision_2026-12-28/ronda_8/` de la copia privada.
- **En la misma carpeta.** `INFORME_CAMBIOS.md` resume los cambios por punto y por ronda. `revisiones/` guarda los dictámenes literales y el encargo neutral que se puede dar a otros revisores. `zenodo_v2/` es una propuesta local, sin publicar.
- **Simulaciones.** Plan, sello, programas y resultados en [calibration](research/triggering_limits/calibration/README.md). Los trabajos posteriores a los protocolos están fechados en [LATER_WORK.md](research/triggering_limits/LATER_WORK.md). En ese escenario, el límite de 300 días quedó bajo la banda en las 200, fuera verdadero o falso. La banda no permite decidir si la actividad termina a los 300 días.
- **Git.** La base publicada es `062607a50343dea2a909063c2f179e900f59a529`. Todo lo del 28 de diciembre es local hasta que Gabriel autorice un commit y un push. Las cinco bajas antiguas en `paper/manuscript/out/` son ajenas. No incluirlas.

**Falta antes del envío.** Cada acción necesita la autorización específica de Gabriel.

1. Publicar en GitHub los archivos nuevos, porque el artículo dice que están allí.
2. Aprobación de la versión exacta, con su título nuevo, por los tres autores. La del 27 de diciembre corresponde a una versión anterior.
3. Decidir si se piden las tres revisiones de Astra, si se publica Zenodo v2 y si se repite iThenticate.
4. Revalidar normas y tarifas de la revista.
5. Cotejar con la información complementaria de Asayesh et al. (2023) la frase sobre la ligera mejora del ajuste.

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

- Consultar las normas y tarifas vigentes de *Earth Science Informatics*. El 27 de diciembre las páginas devolvieron HTTP 503. Verificar de nuevo al preparar el envío. Comprobar los permisos de terceros y los requisitos de declaración de IA. Conservar la vía de suscripción sin APC, color impreso de pago ni extras con cargo.
- En la copia privada de `outputs/exact_parent_search/envio/preparacion_springer_2026-12-27/`, poner la fecha efectiva en la carta. Cotejar los datos con el portal, seleccionar los formatos solicitados y revisar el PDF de envío y los enlaces de la figura 3. Si cambia el contenido aprobado, volver a consultarlo con los autores.
- Solicitar a Gabriel autorización específica para el envío editorial. La autorización para actualizar GitHub no incluye enviar el manuscrito, modificar el depósito o desplegar el sitio. El ejemplo «Padres y familias» se puede verificar localmente con las 17 pruebas anteriores.
