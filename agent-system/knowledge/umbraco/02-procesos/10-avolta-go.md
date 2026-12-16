# Proceso: cambios en Avolta GO (web)

## Contexto

- Avolta GO es el Umbraco de la **web** de Avolta (también llamado "landing pages"). Misma plataforma que el CMS de la app, pero **contenido separado**. **[M]**
- Stage: `https://stage-avolta-go.euwest01.umbraco.io/umbraco` · PROD: `https://avolta-go.euwest01.umbraco.io/umbraco`. **[M]**

## Idiomas (culturas) **[U]**

`en-GB` (por defecto), `ar`, `zh-Hans`, `zh-Hant`, `en-US`, `fi`, `fr`, `de`, `el-GR`, `it`, `ja`, `ko`, `pt`, `pt-BR`, `ru`, `es`, `es-AR`, `sv`, `th-TH`.

- **Los códigos son distintos a los de la app** (por ejemplo `zh-Hans` en vez de `zh-CN`, `ja` en vez de `ja-JP`, `it` en vez de `it-IT`). **[U]**
- **es-AR existe aquí, pero se omite siempre.** **[R]**

## Árbol (stage) **[U]**

- `Site Root (1317)` → `Home (1336)` y páginas: About Club Avolta, Our Partners, Contact & FAQ, Privacy Policy, Terms of Use, Terms & Conditions y muchas páginas de **T&C de partners y campañas** (Finnair Plus, British Airways Club, Iberia Club, Aeroplan, KrisFlyer, Vueling Club…).
- `Global Settings (1331)`.
- Las páginas de T&C son del tipo **Flex Page** (`flexPage`).

## Estructura de una Flex Page **[U]**

| Pestaña | Etiqueta | Alias | Tipo | Varía |
|---|---|---|---|---|
| Content | Content Blocks | `contentBlocks` | Block List | Sí |
| Meta Settings | Meta Title / metaDescription | `metaTitle` / `metaDescription` | TextBox / TextArea | Sí |
| Open Graph Settings | Open Graph Title / Image | `openGraphTitle` / `openGraphImage` | TextBox / Media | Sí / No |
| Banner | Banner | `banner` | Block List | Sí |
| Robots Settings | Robots Meta | `robotsMeta` | SD.Robots | Sí |
| Breadcrumbs | Hide Breadcrumb | `hideBreadcrumb` | Bool | No |
| Page Settings | Hide from site / URL Alias / Navigation Title | `umbracoNaviHide` / `umbracoUrlAlias` / `navigationTitle` | Bool / TextBox | Sí |
| Head Content | Raw Head Content | `rawHeadContent` | TextArea | Sí |

Bloques disponibles en `contentBlocks`: Form Block, Mixed Content, Points Slider, Two Column Block, Steps Block, Full Width Image, Accordions, Tiers Block, Text Block, Partner Tiles, Full Width CTA, Code Embed. **[U]**

Cada bloque lleva **settings** del tipo **_Block Settings** (`blockSettings`) con:

| Alias | Tipo | Uso |
|---|---|---|
| `marginSize` | DataList | Margen (visto `Medium`) |
| `hide` | Bool | **`"1"` oculto, `"0"` visible**, por cultura **[M][U]** |

## Pasos

1. Crear o cambiar en **stage** y publicar. **[M]**
2. Validar.
3. Pasar a PROD con **Transfer now**. **[M]**
4. Para mostrar u ocultar un bloque de campaña: cambiar `hide` en los settings de ese bloque, en cada cultura afectada, y publicar esas culturas. **[M]**

## Cómo se verifica

En la web pública. URL pública de cada entorno: **[NV]**.

## Errores y trampas

| Trampa | Solución |
|---|---|
| Mezclar códigos de idioma de la app con los de la web **[U]** | Usar la lista de arriba. |
| Las fechas del texto legal y las del ticket pueden no coincidir **[M]** | Avisar al usuario y que decida cuál manda. |
