# Proceso: crear un benefit local

Benefit que solo aplica a un país. Document type **Benefit**, alias `benefitt`. **[U]**

## Entrada esperada

- Ticket de JIRA con un **Excel** con todos los campos a rellenar, la **imagen** del benefit y su **logo**. **[M]**
- Estructura de columnas del Excel: **[NV]**. No la tengo documentada.
- Imágenes y logos (adjuntos del ticket): el agente intenta subirlos a stage por el selector del benefit (ver `umbraco-tecnico`); si no puede, los sube el usuario. **[R 17-12-26]**

## Antes de empezar

Revisar el Excel y avisar **en el chat** (nunca en JIRA) de erratas, marcas mal escritas, fechas o tiers que no cuadran y ambigüedades. Las decisiones son del usuario. **[M][R]**

## Dónde se crea

`Dufry / Countries / {PAÍS} / Benefits / Benefits` **[U]**

Ejemplo verificado (stage): `Dufry (4527) / Countries (4543) / UNITED KINGDOM (4568) / Benefits (8599) / Benefits (8600)`. **[U]**

## Pasos en el backoffice

1. Entrar en el backoffice de **stage**: `https://stage-club-avolta.euwest01.umbraco.io/umbraco`. **[T]**
2. Ir a `Content` y abrir el árbol hasta `Countries / {PAÍS} / Benefits / Benefits`. **[U]**
3. Crear un nodo hijo de tipo **Benefit**. Los clics exactos (menú "…" o clic derecho → Create → Benefit) son los estándar de Umbraco 13. **[NV]**
4. Rellenar la variante **en-US** (idioma por defecto). Pestañas: **General Configuration** y **Content**. **[U]**
5. Rellenar el resto de idiomas (ver "Reglas por idioma").
6. Rellenar la fecha de **Unpublish** en Scheduled Publishing. **No** rellenar la de Publish en stage. **[M][R]**
7. **Save and publish** en stage. **[M]**
8. Seguir con el flujo de JIRA (`05-jira.md`) y, cuando la marca apruebe, `04-transferir-a-prod.md`.

## Campos

Tipo: TextBox = texto, RTE = TinyMCE (texto enriquecido), MNTP = MultiNodeTreePicker (selector de nodos), Media = MediaPicker3, Bool = TrueFalse (switch). "Varía" = tiene valor distinto por idioma.

### Pestaña General Configuration **[U]**

| Etiqueta UI | Alias | Tipo | Varía | Cómo se rellena |
|---|---|---|---|---|
| Benefit Name | `benefitName` | TextBox | No | Nombre interno. Formato visto: `{Marca} {Descripción} {País} - All Tiers \| {AAAA-MM}`. **[U]** Al ampliar la vigencia a otro mes no se cambia el sufijo. **[M]** |
| Type | `lbTypeBenefit` | RadioButtonList | No | Opciones: `Airport` / `DownTown`. **[U]** Criterio de elección: **[NV]** (en los ejemplos vistos, `Airport`). |
| Category | `lbCategoryBenefit` | ContentPicker | No | Uno de: Shopping, New, Food & Drink, Beauty, Fashion, Travel, Lifestyle, Good Causes. **[U]** |
| Type Tags | `typeTags` | MNTP | No | **[NV]** |
| Mechanic Tags | `mechanicTags` | MNTP | No | **[NV]** |
| Context Tags | `contextTags` | MNTP | No | **[NV]** |
| Tier | `lbTierBenefit` | MNTP | No | En el ejemplo verificado está **vacío**; se usa `tiers`. **[U]** |
| Tiers | `tiers` | MNTP | No | Tiers del benefit. "All Tiers" = Silver, Gold, Platinum, VIP, Employee, Partner. Diamond no se usa (salvo Okinawa). Si el Excel y el nombre no coinciden, manda el Excel. **[M][R][U]** |
| Is Exclusive To Tier? | `isExclusiveToTier` | Bool | No | **Siempre activo** (`1`). **[M][R]** |
| Title | `lbTitleBenefit` | TextBox | Sí | Título de la tarjeta. |
| SubTitle | `lbSubtitleBenefit` | TextBox | Sí | Subtítulo de la tarjeta. |
| Logo Image | `logoImage` | Media | Sí | Logo. Regla: solo en inglés. **[R]** |
| Image Default | `lbImagesBenefit` | Media | Sí | Imagen. Regla: solo en inglés. **[R]** |
| Airports | `airports` | MNTP | No | Aeropuertos **seleccionados a mano**. **[M]** |
| Additional Airports | `additionalAirports` | MNTP | No | **[NV]** |
| Available for all airports | `availableForAllAirports` | Bool | No | **No funciona**: dejarlo desactivado (`0`). **[M]** |
| Excluded Airports | `excludedAirports` | MNTP | No | **[NV]** |
| Parameters | `parameters` | TextBox | No | No se usa. **[M]** |
| Weight | `weight` | Integer | No | No se usa. **[M]** |
| Benefit banner | `benefitBanner` | Media | No | **[NV]** |
| IsDragonPass | `isDragonPass` | Bool | No | No se usa (`0`). **[M]** |
| expiry_date | `expiry_date` | DateTime | No | Fecha de fin en **hora de Madrid**. **[T][U]** |
| Channel Disabled | `channelDisabled` | MNTP | No | No se usa. **[M]** |
| Highlighted Benefit | `highlightedBenefit` | Bool | No | No se usa (`0`). **[M]** |
| HighlightReward_SortOrder | `highlightReward_SortOrder` | Propio | No | No se usa. **[M]** |
| Start Date | `startDate` | DateTime | No | Cuándo se vuelve activo. **Hora de Madrid**. **[M][T]** |
| Promocode | `promocode` | TextBox | No | No se usa. **[M]** |
| Label ID | `labelID` | MNTP | No | Opciones: `PRIZE_DRAW`, `COMING_SOON`. **[U]** En el ejemplo de sorteo se usa `PRIZE_DRAW`. Regla general: **[NV]** |
| Trigger progressive profile completion | `triggerProgressiveProfileCompletion` | Bool | No | **[NV]** (en los ejemplos, `0`). |

### Pestaña Content **[U]**

| Etiqueta UI | Alias | Tipo | Varía | Cómo se rellena |
|---|---|---|---|---|
| Title | `lbTitleBenifitContent` | TextBox | Sí | Título del detalle (con la errata "Benifit" en el alias). En los ejemplos coincide con `lbTitleBenefit`. **[U]** |
| Body | `lbBodyBenefitContent` | RTE | Sí | Cuerpo. **El enlace de T&C va aquí**, como último párrafo. **[T]** |
| Additional Body | `lbBodyBenefitAdditionalContent` | RTE | Sí | **[NV]** |
| Url | `lbUrlBenefitContent` | TextBox | No | Destino del CTA: URL externa o deeplink (visto `clubavolta://partners`). **[U]** |
| CTA Text | `lbCtaText` | TextBox | Sí | Texto del botón. **[U]** |
| Parameters | `parametersContent` | TextBox | No | **[NV]** |
| CTA TC Action Text | `cTATCActionText` | TextBox | Sí | **Vacío**. **[T]** |
| T & C Text | `tCText` | RTE | Sí | **Vacío**. **[T]** |

### Enlace de T&C dentro de Body **[T][U]**

```html
<p><a href="https://experiences.clubavolta.com/#/<id>" data-anchor="#/<id>">Terms and conditions apply</a></p>
```

- Nunca un enlace de JIRA. Si el brief trae un link de JIRA como T&C, las T&C hay que crearlas a mano en Magento: es una tarea aparte. **[R]**

## Reglas por idioma

- 16 idiomas, siempre: en-US, ar, zh-CN, zh-HK, ja-JP, ko, de, fr, it-IT, es, pt-BR, ru, sv-SE, fi-FI, el, th-TH. **[R]** Verificado en el ejemplo: esos 16 publicados y el resto (`zh`, `da`, `nl`, `id`, `ms`, `no`, `tr-TR`, `vi`) sin crear. **[U]**
- es-AR no existe en este CMS. vi y nl no se usan. **[M][U]**
- En inglés se rellena todo. En el resto: Title, SubTitle, Title (Content), Body, CTA Text. **[U]** (deducido de los campos que varían).
- Imágenes: solo en la variante en inglés. **[R]** En la práctica, el ejemplo verificado tiene imagen y logo también en `es`. **[U]** Ver `07-lo-que-no-se.md`.
- "members" en español = **miembros**. **[M]**

## Cómo se verifica

- La variante en cada idioma aparece como **Published** en stage. **[U]** (con el snippet "Estado de variantes" de `03-snippets-js.md`).
- Pantallazo en la **app beta** para JIRA. La app lee **PROD**, no stage. **[T]** Cómo ve la beta un benefit que solo está en stage: **[NV]**.

## Errores y trampas

| Trampa | Causa | Solución |
|---|---|---|
| El switch "Available for all airports" no filtra | Funciona mal **[M]** | Desactivarlo y elegir aeropuertos a mano en `airports`. |
| Aeropuertos de test en España | 4 ubicaciones de test bajo SPAIN (17863–17866) **[U][T]** | No seleccionarlas. "Todos" en España = 21. |
| Desfase de una hora en fechas | Campos de contenido en hora de Madrid y Scheduled Publishing en UTC **[T][U]** | Ver `04-mapas-referencia.md`, "Fechas". |
| Espacios de ancho cero en textos pegados | Vienen del brief **[T]** | Limpiarlos antes de guardar. |
| Errata en el alias `lbTitleBenifitContent` | Así está definido **[U]** | Usar el alias tal cual. |

## Ejemplo real anonimizado (stage, benefit local UK) **[U]**

| Campo | Valor |
|---|---|
| benefitName | `<Marca> Giveaway UK - All Tiers \| 2026-12` |
| lbTypeBenefit | `Airport` |
| lbCategoryBenefit | `Food & Drink` (ID de categoría resuelto en stage) |
| tiers | Silver, Gold, Platinum, VIP, Employee, Partner |
| lbTierBenefit | vacío |
| isExclusiveToTier | `1` |
| availableForAllAirports | `0` |
| airports | lista de aeropuertos UK elegidos a mano |
| labelID | `PRIZE_DRAW` |
| startDate | `2026-12-04 00:30:00` |
| expiry_date | `2027-01-15 23:30:00` (hora de Madrid) |
| Unpublish (Scheduled) | `2027-01-15 22:30:00` (UTC) |
| lbTitleBenefit / lbTitleBenifitContent | `Win a VIP West End Experience` |
| lbSubtitleBenefit | `With <Marca>` |
| lbCtaText | `Enter now` |
| lbUrlBenefitContent | `https://experiences.clubavolta.com/#/<id>?odicci_email%20address={{email}}` |
| lbBodyBenefitContent | Párrafos del copy + `<p><a href="…" data-anchor="#/<id>">Terms and conditions apply</a></p>` |
| Variante `es` | Título "Gana una experiencia VIP en el West End", CTA "Participa ahora", enlace "Se aplican términos y condiciones" |
