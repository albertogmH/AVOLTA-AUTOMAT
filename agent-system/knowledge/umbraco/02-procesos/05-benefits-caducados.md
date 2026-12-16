# Proceso: benefits caducados

## Regla

- Los benefits caducados **se despublican y se quedan en Umbraco**. No se borran. **[M][R]**
- La fecha de Unpublish de Scheduled Publishing los despublica solos en su fecha. **[M]**

## Pasos si hay que despublicar a mano

1. Abrir el benefit en el entorno correspondiente.
2. Despublicar todas sus culturas. Botón exacto: **[NV]** (en Umbraco 13 suele estar en el desplegable del botón de publicar).
3. No mover ni borrar el nodo.

## Cómo se verifica

Estado **Unpublished** en todas las variantes (snippet "Estado de variantes" en `03-snippets-js.md`).

## Errores y trampas

- Banners con `validTo` vencido siguen visibles, porque `validFrom`/`validTo` no funcionan en los bloques. Hay que ocultarlos con `hidden`. **[M]** Ver `09-programar-ocultar-banners.md`.
