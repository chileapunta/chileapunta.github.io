# chileapunta.github.io
Archivo nacional de autoridades apuntando cosas. Todos los gobiernos, todas las regiones, todos los planos.

## Flujo editorial (ChileApunta 2.1)

- `apuntadas.json` es la única base de registros. La portada y cada ficha son HTML estático, por lo que cargan sin JavaScript.
- Al agregar/editar registros, actualizar el JSON, ejecutar `python3 generar.py` (requiere Python, Pillow y fuentes DejaVu Sans) y guardar los HTML y PNG generados junto con el JSON. No modificar manualmente el contenido generado.
- Las fotografías nuevas requieren licencia o permiso corroborado. Guardar en `derechos` el estado, licencia, referencia de condiciones y fecha de revisión; registrar el crédito. El generador no muestra copias restringidas. Las cuatro fotografías preexistentes permanecen en revisión; las fichas CL-0005, CL-0006, CL-0007, CL-0008 y CL-0009 incluyen excepciones editoriales expresas, marcadas como copias en revisión y sin permiso acreditado. No convertir esta excepción en criterio general.
- Las fichas se generan en `fichas/` con una URL por ID. Las tarjetas sociales se generan en `social/` y son originales de texto: no reproducen fotos pendientes.
- En caso de retirar un registro, eliminar de la nueva versión sus ficheros de ficha y tarjeta social obsoletos, y retirar la imagen cuando corresponda. Los antecedentes y la autoría deben verificarse antes de contarlos como identificados.
- No se registran estados de avance de obras ni se presentan los conteos como una muestra representativa.
