---
name: avolta-go
description: Cambios de contenido en la web Avolta GO (website de Avolta en Umbraco, también llamada "landing pages"). Úsala cuando la tarea sea de la web y no de la app Club Avolta.
---

# Avolta GO (website)

- Es el Umbraco de la web de Avolta. Misma plataforma que el CMS de la app, pero **contenido separado**: no mezcles nodos ni IDs entre los dos.
- Stage: `https://stage-avolta-go.euwest01.umbraco.io/umbraco`
- PROD: `https://avolta-go.euwest01.umbraco.io/umbraco`
- Cultura por defecto: **en-GB**.
- **es-AR** se omite también aquí.

## Flujo

Igual que en la app: se crea y publica en stage, se valida y se pasa a PROD con **Transfer now**.

## Bloques de contenido

- Los bloques de una página tienen un ajuste **Hide** (`"1"` oculto, `"0"` visible) por cultura. Para mostrar u ocultar un bloque de campaña, se cambia Hide en cada cultura afectada y se publica esa cultura.

## Detalle

Culturas de la web, árbol y estructura de una Flex Page: [Avolta GO](../../../agent-system/knowledge/umbraco/02-procesos/10-avolta-go.md). Lo marcado **[NV]** no está verificado.
