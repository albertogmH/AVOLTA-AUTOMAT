# 1. Inventario

## Lo que el asistente anterior tenía

| Tipo | ¿Existía? | Detalle |
|---|---|---|
| `CLAUDE.md` | No | No había fichero de instrucciones propio. |
| Skills propias | No | Solo skills genéricas de Anthropic (docx, xlsx, pdf…), sin nada de Avolta. No se exportan. |
| Subagentes | No | — |
| Comandos | No | — |
| Scripts guardados | No | El JS se escribía en cada sesión y no se guardó. |
| Memoria persistente | Sí | Dos ficheros: app Club Avolta (`avolta-rewards-localization`) y web Avolta GO (`avolta-go-landing-pages`), más preferencias del usuario. **[M]** |
| Notas / knowledge del proyecto | Sí | Un documento: `traspaso-sesion-2026-12-09.md`. **[T]** |
| Historial de conversaciones | No accesible | No tengo acceso al texto de sesiones anteriores, solo a lo que quedó en memoria y en el doc. |
| Snippets | Parcial | Solo quedó documentado el patrón de publicar con `v.save = true`. El resto de snippets de `03-snippets-js.md` se han escrito y probado en lectura el 16/12. **[U]** |

## Cómo se ha construido este export

1. Volcado de la memoria persistente y del doc del 9/12.
2. Revisión regla a regla con el usuario el 16/12/2026. **[R]**
3. Lectura en solo lectura del Umbraco **stage** de Club Avolta y de Avolta GO el 16/12/2026, para sacar document types, alias, tipos de campo, nodos, tiers, idiomas, aeropuertos y estructura de bloques. **[U]**
   - No se ha leído PROD. Los IDs numéricos de PROD son distintos (ver `04-mapas-referencia.md`).
   - No se ha modificado nada.

## Ficheros del paquete Copilot

| Ruta | Para qué sirve |
|---|---|
| `.github/copilot-instructions.md` | Reglas generales y contexto. Copilot lo carga siempre. |
| `.github/skills/crear-benefit/SKILL.md` | Resumen del proceso de benefits. |
| `.github/skills/traducciones/SKILL.md` | Resumen del proceso de traducciones. |
| `.github/skills/banners-home-shop/SKILL.md` | Resumen de banners Home y Shop. |
| `.github/skills/avolta-go/SKILL.md` | Resumen de Avolta GO. |
| `.github/skills/umbraco-tecnico/SKILL.md` | Convenciones técnicas. |
| `.vscode/mcp.json` | Navegador Playwright (MCP). |
| `conocimiento/` | Este export detallado. |
