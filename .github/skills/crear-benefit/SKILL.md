---
name: crear-benefit
description: Crear, modificar o transferir a PROD un benefit (local o global) de la app Club Avolta en Umbraco a partir de un ticket de JIRA con su Excel. Úsala para cualquier tarea de benefits.
---

# Crear y gestionar benefits

## Entrada

Ticket de JIRA con:
- Un Excel con todos los campos a rellenar en Umbraco.
- La imagen del benefit y su logo (adjuntas al ticket). Intenta descargarlas de JIRA y subirlas a stage tú mismo (ver "Subir imágenes" en `umbraco-tecnico`); si no puedes, las sube el usuario.

Antes de crear nada, revisa el Excel y avisa en el chat de erratas, marcas mal escritas, fechas o tiers que no cuadran y ambigüedades. Las decisiones son del usuario.

## Dónde se crea

| Tipo | Ruta en el árbol | Document type |
|---|---|---|
| Global | `Benefits / Benefits` | `Benefit_Global` (alias `benefit_Global`) |
| Local | `Countries / {país} / Benefits / Benefits` | `Benefit` (alias `benefitt`) |

## Idiomas

- **Benefit local**: siempre los 16 idiomas: en-US, ar, zh-CN, zh-HK, ja-JP, ko, de, fr, it-IT, es, pt-BR, ru, sv-SE, fi-FI, el, th-TH.
- **Benefit global**: los mismos 16 idiomas.
- es-AR, vi y nl no se usan.
- **Imágenes**: solo hacen falta en la variante en inglés. Un campo de imagen **vacío** en otro idioma usa la de en-US (regla del usuario). No señales que falten en otros idiomas.
  - Si **todos** los demás idiomas tienen imagen propia (p. ej. un benefit clonado de otra marca), o se pone la nueva en todos o se **borra en todos menos en en-US** (lo habitual: borrar). Comprueba siempre `lbImagesBenefit` de cada variante publicada.

## Feedback de imagen

Si la marca pide cambiar la imagen de un benefit ya creado: en **stage**, en la variante en-US, quita la imagen actual (*Remove*), sube la nueva en el mismo selector (como arrastrándola), *Save and publish* solo en-US y revisa/vacía el resto de idiomas. Relee las 16 variantes después. Luego, si el benefit ya estaba en PROD, **Transfer now**.

## Campos

- **Is Exclusive To Tier**: siempre activo (`isExclusiveToTier = 1`).
- **Available for all airports**: el switch no funciona. Desactívalo y selecciona los aeropuertos a mano. Referencia de "todos" por país: UK = 37, España = 21 (sin las 4 ubicaciones de test, que son un error del nodo 54965).
- **Tiers**: "All Tiers" = Silver, Gold, Platinum, VIP, Employee y Partner. Diamond no se usa, salvo en Okinawa (Diamond y Ambassador). Si el Excel y el nombre no coinciden, manda el Excel.
- **Publish date**: cuándo aparece el benefit en la app con la etiqueta "Coming Soon".
- **Start date**: cuándo se vuelve activo y se puede usar.
- **Enlace de T&C**: va dentro de `lbBodyBenefitContent`, como `<a href="..." data-anchor="#/...">Terms and conditions apply</a>`. Nunca en `tCText` ni en `cTATCActionText`. Nunca un enlace de JIRA: si el brief trae un link de JIRA como T&C, significa que las T&C hay que crearlas a mano en Magento, y eso es una tarea aparte.
- **Deeplink** de un benefit: `rewards/{id}`.
- **Campos que no se usan**: weight, parameters, channelDisabled, highlightedBenefit, highlightReward_SortOrder, showByType, isDragonPass, promocode.
- **Horas de programación**: siempre en punto y media (:30, p. ej. 00:30), porque la caché se limpia a las 12:00 en punto. La fecha la da la marca o el último comentario de Ariana; si difiere del ticket, avisa y manda el comentario.
- Al ampliar la vigencia a otro mes, **no se renombra** el sufijo del nombre.

## Flujo

1. **Stage**: crear el benefit y publicarlo en stage.
   - En stage **nunca** se rellena la fecha de Publish de Scheduled Publishing.
   - La fecha de **Unpublish** sí se rellena.
   - Al terminar de crearlo, **actualiza la descripción del ticket sin preguntar** (orden del usuario, 17-12-26): columna STAGE de la tabla, fila 1 = ID y fila 2 = enlace de edición (`PUT /rest/api/3/issue/{KEY}` con el ADF completo, solo esas dos celdas; relee después).
   - Y **pasa por el chat un resumen mínimo, solo estos campos**: LINK (enlace de edición de stage), TIERS, LOCATIONS y CATEGORY (p. ej. Food & Drink). Nada más.
   - **Lo mismo (orden del usuario, 18-12-26) al transferir a PROD o publicar/programar un benefit**: al terminar y verificar, da en el chat el mismo resumen mínimo (LINK de PROD, TIERS, LOCATIONS, CATEGORY), leído del nodo de PROD con los GUID resueltos a nombres. No esperes a que te lo pidan.
   - En stage el benefit queda siempre publicado aunque empiece en el futuro; la start date está en el propio benefit y el Publish programado solo se pone en PROD.
2. **JIRA**: redactar el comentario (inglés, una línea, p. ej. "Hello {Ariana}, Benefit published under UAT ID: {id}") y mostrárselo al usuario, que lo publica; añadir el ID de stage a la tabla `STAGE | PROD` de la descripción (formato en `05-jira.md`) y adjuntar un pantallazo de la app beta (acceso que da IT) para que la marca lo apruebe.
3. **Aprobación de la marca**. Si hay cambios, se hacen en stage.
4. **Transferir a PROD**: desde el propio benefit, en el desplegable del botón *Save and publish* → **Transfer now**. Arrastra las dependencias creadas en stage.
5. **En PROD**:
   - Despublicar a mano lo transferido para que no se vea antes de tiempo.
   - Anotar el ID de PROD en la tabla del ticket.
   - Cuando esté listo, marcar **Schedule Publish** con la publish date (aparecerá con "Coming Soon" si la start date aún no ha llegado) y la fecha de Unpublish.

## Cambios en un benefit que ya existe (feedback, publicaciones)

1. Abre el ticket de JIRA y lee el **ID de stage de la tabla de la descripción** (columna STAGE) y el de PROD si lo hay; comprueba en Umbraco que el nodo es el esperado (nombre, GUID).
2. Lee los comentarios para ver qué se pide (normalmente el último de Ariana Valecillos Estévez).
3. Aplica el cambio en stage, relee y, al terminar, **redacta el comentario** de respuesta (inglés, una línea, ver [05-jira.md](../../../agent-system/knowledge/umbraco/05-jira.md)) y enséñaselo al usuario: **lo publica el usuario**, no tú.
4. Si el benefit ya tiene ID de PROD y el cambio es de contenido, Transfer now tras aprobar.

## Cambios en un benefit que ya está en PROD

Se corrige en stage y se vuelve a lanzar **Transfer now**. Solo se edita a mano en los dos entornos si Umbraco falla.

## Benefits caducados

Se despublican y se quedan en Umbraco.

## Detalle

Pasos, campos con alias y tipo, y ejemplos reales: [crear benefit local](../../../agent-system/knowledge/umbraco/02-procesos/01-crear-benefit-local.md), [global](../../../agent-system/knowledge/umbraco/02-procesos/02-crear-benefit-global.md), [modificar](../../../agent-system/knowledge/umbraco/02-procesos/03-modificar-benefit.md), [transferir a PROD](../../../agent-system/knowledge/umbraco/02-procesos/04-transferir-a-prod.md), [caducados](../../../agent-system/knowledge/umbraco/02-procesos/05-benefits-caducados.md), [JIRA](../../../agent-system/knowledge/umbraco/05-jira.md) y [aeropuertos](../../../agent-system/knowledge/umbraco/04b-aeropuertos-stage.md). Lo marcado **[NV]** no está verificado: pregunta al usuario.
