# Retomar el artículo en otra PC

Guía para asistentes de IA y colaboradores. Actualizada el 26 de diciembre de 2026. Hablar con Gabriel en español.

## Punto de partida

1. Clona el repositorio completo con Git en una ruta corta. Los archivos de continuidad se omiten de los archivos descargables que genera Git.
2. Lee [AGENTS.md](AGENTS.md) y los tres documentos de continuidad completos. Empieza por [Nueva PC](contexto/NUEVA_PC.md), [Iniciar conversación](contexto/INICIAR_CONVERSACION.md) y [Memoria compartida](contexto/MEMORIA_COMPARTIDA.md). Las entradas más recientes de cada sección indican qué sigue vigente.
3. Ejecuta `git status -sb` y `git log -1 --oneline`. Confirma que estás en el proyecto de sismos. Si hay trabajo de otra persona, consérvalo.
4. Antes de cada commit, amend, push, despliegue, depósito, correo o envío, pide la autorización específica de Gabriel. Una autorización anterior no se hereda. Esto se aplica también a Fable. Comprueba los enlaces del artículo y del artefacto antes de cada push. Cualquier excepción requiere autorización expresa para ese push.

## Trabajo vigente

**Earth Science Informatics**, tipo **Methodology**, vía de suscripción con costo total cero como condición de los autores. El título, las afiliaciones y el orden de autores están en [metadata.json](paper/esi/metadata.json). La versión en revisión está en [paper/esi](paper/esi/README.md). El estudio anterior de observatorio, su sitio y su archivo histórico se conservan por separado. No asignar al artículo nuevo el DOI del anterior.

| Para consultar | Abrir |
|---|---|
| Texto principal | [manuscript.md](paper/esi/manuscript.md) |
| Demostración actual | [Suplemento 1](paper/esi/online_resource_1.md) |
| Búsqueda exacta y observaciones posteriores al sello | [Reproducción](research/exact_parent_search/REPEAT.md) y [análisis adicionales](research/exact_parent_search/added/README.md) |
| Límites del modelo de réplicas | [Estudio de límites](research/triggering_limits/README.md) |
| Ejemplo de padres y familias | [Generador](tests/expected_parents.py) y [17 casos de referencia](tests/expected_parents.json) |
| Declaración de IA | Implementation, Author contributions y AI use declaration del artículo, y Use of language models en el [Suplemento 4](paper/esi/online_resource_4_text.md) |

Eric Abraham Hurtado-Aviles y Gabriel Hurtado Avilés usaron ChatGPT con GPT-6.3 Astra en revisiones distintas. La primera trató la demostración y la segunda incluyó el observatorio. El índice se compara con el cálculo exhaustivo bajo hipótesis explícitas. El lema del filtro del procesador no se extiende a la tarjeta gráfica. GeoNet se analiza desde los valores originales. El redondeo del sitio puede cambiar lo que se selecciona cerca de un umbral.

## Comprobar una copia limpia

Los comandos se ejecutan desde la raíz en PowerShell. Usar Python 3.10 de 64 bits en un entorno virtual, las [versiones registradas](research/requirements-article.txt) y Node.js. La repetición de los ajustes y de las pruebas de GPU necesita una tarjeta NVIDIA compatible y la compilación de PyTorch para CUDA indicada en el archivo. Las tablas y los documentos se generan con los resultados guardados.

```powershell
python -I -B -X utf8 research/exact_parent_search/data/package_catalogs.py restore
python -I -B -X utf8 research/exact_parent_search/data/prepare_catalogs.py --summary outputs/exact_parent_search/CATALOGS.json
python -B -X utf8 research/exact_parent_search/experiments/freeze.py --check
python -B -X utf8 research/triggering_limits/experiments/freeze.py --check
python -B -X utf8 tests/expected_parents.py --check
```

Los dos sellos deben indicar `unchanged`. Mantener siempre `--summary` en la preparación para que el resumen local vaya a `outputs/`. Si un sello difiere, revisar la copia, las versiones instaladas y los finales de línea antes de continuar. Conservar los sellos y los originales. Usar directorios separados bajo `outputs/` para los cálculos nuevos.

## Reconstruir el artículo

```powershell
python -B -X utf8 paper/esi/build/build_all.py --only values tables word
```

En Windows con Microsoft Word instalado, ejecutar después `python -B -X utf8 paper/esi/build/build_all.py --only pdf` una sola vez y revisar cada página. El destino local es `paper/esi/out/`. El generador ya encuentra las cifras de la demostración en el clon. Conservar como fuentes los Markdown y los scripts. Los archivos `values.json`, `online_resource_4.md` y `online_resource_5.md` se generan.

## Antes del envío

- Resolver los cuatro recordatorios del artículo sobre aprobación y contribuciones, DOI del nuevo archivo, acceso a código y resultados, y responsabilidad humana. Los tres autores deben revisar la versión que se enviará. Eric debe revisar especialmente la demostración y las ecuaciones 1 a 6.
- Completar la búsqueda institucional en Scopus o Web of Science y actualizar los preprints. Verificar las instrucciones vigentes de la revista, su declaración de IA, los derechos de terceros y las tarifas. La consulta directa del 26 de diciembre devolvió HTTP 503. Se trabajó con la guía guardada del 21 de diciembre. No aceptar APC, color impreso de pago ni extras con cargo.
- El sitio se despliega por separado. La versión de la herramienta «Padres y familias» que aparece en el suplemento está en el respaldo privado, pendiente de decisión. Publicar un commit no despliega el sitio.
- Para recuperar cartas, formularios, documentos de lectura, capturas de trabajo y revisiones privadas se necesita la copia de traslado de Gabriel. Extraerla en una carpeta separada y consultar allí `outputs/exact_parent_search/envio/revision_2026-12-26/REVISION_Y_ENVIO.md`. No versionar el respaldo ni insertar conversaciones privadas en el repositorio.
