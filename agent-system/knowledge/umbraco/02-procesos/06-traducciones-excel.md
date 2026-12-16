# Proceso: aplicar traducciones desde Excel

## Entrada esperada

- Un **Excel** con el mismo formato siempre, una columna por idioma y el **inglés como base**. **[M]**
- Nombre exacto de las columnas y de las culturas en el Excel: **[NV]**. Sí consta que incluye una columna es-AR marcada "WEB ONLY", que se ignora. **[M]**
- Las traducciones del equipo de content suelen llegar **con errores y sin revisar**. **[M]**

## Pasos

1. Leer el Excel y revisar cada idioma contra el inglés.
2. Avisar **en el chat** de: erratas, marcas mal escritas, incoherencias con el inglés u otros idiomas (cifras, fechas, nombres, tiers), textos sin traducir o en otro idioma, caracteres raros (espacios de ancho cero), ambigüedades. Si está limpio, decirlo en una línea. **[M][R]**
3. Esperar decisión del usuario sobre lo señalado. **[M]**
4. Aplicar en Umbraco según el tipo de contenido (abajo).
5. Guardar y publicar **solo las culturas tocadas**.

## Cómo se aplica según el contenido

| Contenido | Dónde van los idiomas | Campos que se traducen |
|---|---|---|
| Benefit local (`benefitt`) | Variantes de idioma del nodo **[U]** | `lbTitleBenefit`, `lbSubtitleBenefit`, `lbTitleBenifitContent`, `lbBodyBenefitContent`, `lbCtaText` (y `lbBodyBenefitAdditionalContent`, `cTATCActionText`, `tCText` si se usan) **[U]** |
| Benefit global (`benefit_Global`) | Variantes de idioma **[U]** | `title`, `subTitle`, `lbTitleBenifitContent`, `lbBodyBenefitContent`, `lbCtaText`, y `expiry_date` **[U]** |
| Banners de la Home (`callToActionBannerV2`) | Lista de bloques **distinta por idioma** **[U]** | `title` y `description` (título y subtítulo) **[M][U]** |
| carouselV2 y sus tarjetas | **No** son variantes: campos con sufijo dentro del bloque **[T][U]** | `heading_*`, `cTATitle_*`, `cTAActionText_*`; en tarjetas `title_*`, `description_*`, `ctaTitle_*`, `ctaActionText_*`, `image_*` **[U]** |
| Managed Content (`managedContent`) | Variantes de idioma **[U]** | `title`, `image`, `video`, `content`, `ctaTitle`, `ctaActionTarget` **[U]** |

## Correspondencia de culturas

| Idioma | Cultura en variantes (app) | Sufijo en carouselV2 |
|---|---|---|
| Inglés | `en-US` | `_en_us`, salvo `cTAActionText_en_US` del bloque carouselV2 |
| Árabe | `ar` | `_ar` |
| Chino simplificado | `zh-CN` | `_zh_CN` |
| Chino tradicional | `zh-HK` | `_zh_HK` |
| Japonés | `ja-JP` | `_ja_jp` |
| Coreano | `ko` | `_ko` |
| Alemán | `de` | `_de` |
| Francés | `fr` | `_fr` |
| Italiano | `it-IT` | `_it_IT` |
| Español | `es` | **`_es_ES`** |
| Portugués (Brasil) | `pt-BR` | `_pt_BR` |
| Ruso | `ru` | `_ru` |
| Sueco | `sv-SE` | `_sv_SE` |
| Finés | `fi-FI` | **`_fi_Fi`** |
| Griego | `el` | `_el` |
| Tailandés | `th-TH` | **`_th_th`** |

Todo **[U]**. Otras irregularidades del bloque carouselV2:

- El bloque **no tiene** `cTATitle` en finés (no existe `cTATitle_fi_Fi`). **[U]**
- El turco del encabezado tiene alias `heading_trTR` (sin guion bajo), aunque el turco no se usa. **[U]**

## Reglas

- **es-AR** se omite siempre. **vi** y **nl** no se usan. **[M][R]**
- "members" en español = **miembros**, nunca "socios". **[M]**
- Traducciones que llegan tarde: las escribe el agente y se publican directamente, sin revisión. **[M][R]**
- Si el usuario pide una traducción, entregar solo el texto traducido, sin justificación ni glosario. **[M]**
- No señalar límites de caracteres. **[M][R]**

## Cómo se verifica

- Cada cultura tocada aparece como **Published**. **[U]**
- Ningún campo traducido se queda con el texto en inglés sin querer.

## Errores y trampas

| Trampa | Solución |
|---|---|
| Sufijos irregulares en carouselV2 (`_es_ES`, `_fi_Fi`, `_th_th`) **[U]** | Usar la tabla de arriba, no construir el alias a mano. |
| Las listas de banners de la Home tienen distinto número de bloques por idioma **[U]** | No aplicar cambios "por posición"; localizar el bloque por título y descripción en cada idioma (el `udi` no coincide entre idiomas). |
| Fallback de idiomas: en Umbraco, zh-HK, zh-CN, de, ja-JP, pt-BR y es **no** tienen idioma de respaldo configurado **[U]** | Ver `07-lo-que-no-se.md`. |
