# Proceso: banners de la Home

## Entrada esperada

Petición por JIRA o por mensaje, normalmente de María Bayón (Home) o Laura Ortega (Home, España), con copy, imagen, destino, ubicaciones, tiers y fechas. **[M]** Formato exacto del brief: **[NV]**.

## Dónde

- Los banners de la Home se crean y modifican **siempre en LIVE (PROD)**, no en stage. **[M][R]**
- Home global: nodo **5677 en PROD** y **6583 en stage**. **[T][U]**
  - Ruta en stage: `Dufry (4527) / Home Screen (6583)`, document type `homeScreen`. **[U]**
- **Todos los países usan la Home global.** La única excepción es **Okinawa**, cuyas ubicaciones tienen Home propia: `Dufry / Countries / OKINAWA / Airports / {ubicación} / Home screen`. **[R]**
  - En stage hay dos: `Okinawa, Ryukyo Island - Naha JP (55710) / Home screen (57326)` y `Galleria Okinawa JP (55711) / Home screen (57526)`. **[U]**
  - En PROD, la Home de Galleria es el nodo **26498**. **[T]** La de Ryukyo en PROD: **[NV]**.

## Estructura del nodo Home Screen **[U]**

Una sola pestaña, **General Configuration**, con listas de bloques (Block List):

| Etiqueta UI | Alias | ¿Varía por idioma? | Bloque |
|---|---|---|---|
| Logo Banner | `logoBanner` | No | `logoBanner` |
| Rewards Carousel v2 | `rewardsCarouselV2` | No | `rewardsCarouselV2` |
| Banner Grid | `bannerGrid` | No | `bannerGrid` |
| Carousel / Carousel New | `carousel` / `carouselNew` | No | `cAROUSEL` |
| Product Categories Carousel | `productCategoriesCarousel` | No | `pRODUCT_CATEGORIES_CAROUSEL` |
| **carouselV2** | `carouselV2` | No (idiomas por sufijo) | `cAROUSELV2` |
| Rewards Carousel | `rewardsCarousel` | No | `rEWARDS_CAROUSEL` |
| Call To Action Banner | `callToActionBanner` | No | `callToActionBanner` |
| **Call To Action Banner V2** | `callToActionBannerV2` | **Sí: una lista por idioma** | `callToActionBannerV2` |
| Banner Leaf | `bannerLeaf` | Sí | `bannerLeaf` |
| Banner Video | `bannerVideo` | Sí | `bannerVideo` |
| Reward Categories Carouse | `rewardCategoriesCarouse` | Sí | `rEWARD_CATEGORIES_CAROUSEL` |
| Story Stream | `storyStream` | No | `sTORY_STREAM` |
| Smart Grid | `smartGrid` | Sí | `smartGrid` |
| Collection With CTA | `collectionWithCTA` | Sí | `collectionwithCTA` |
| Top Sort Banner | `topSortBanner` | No | `tOPSORT` |
| Complete Profile Grid | `completeProfileGrid` | Sí | `completeProfileGrid` |

Culturas creadas en la Home global de stage: en-US, ar, zh, zh-HK, zh-CN, da, fi-FI, fr, de, el, id, it-IT, ko, ms, no, pt-BR, ru, es, sv-SE, th-TH, tr-TR, vi. **No tiene ja-JP.** **[U]**

**Los "banners de la Home" son los bloques de Call To Action Banner V2** (`callToActionBannerV2`): una lista por idioma, con decenas de bloques. **[R][U]**

## Bloque Call To Action Banner V2 (`callToActionBannerV2`) **[U]**

| Etiqueta UI | Alias | Tipo | Valores / notas |
|---|---|---|---|
| Sort Order | `callsortOrder` | Dropdown | 1–20 |
| Image | `image` | Media | Imagen del banner (la sube el usuario) **[M]** |
| ctaAction Type | `ctaActionType` | Dropdown | `DEEPLINK` / `EXTERNAL_URL` |
| ctaAction Text | `ctaActionText` | TextBox | Destino: nombre de sección (`shop`, `home`…), `rewards/{id}` o URL **[M][U]** |
| CtaTitle | `ctaTitle` | TextBox | Texto del botón |
| Title | `title` | TextBox | Título (se traduce) **[M]** |
| Description | `description` | TextBox | Subtítulo (se traduce) **[M]** |
| Content Position | `contentPosition` | Dropdown | `center` / `left` |
| Section Title | `sectionTitle` | TextBox | **[NV]** |
| sectionTitleCtaType | `sectionTitleCtaType` | Dropdown | `DEEPLINK` / `EXTERNAL_URL` |
| sectionTitleCtaText | `sectionTitleCtaText` | TextBox | **[NV]** |
| Clickable | `clickable` | Bool | |
| ShowInLocations | `showInLocations` | MNTP | Aeropuertos donde se ve |
| HideInLocations | `hideInLocations` | MNTP | Aeropuertos donde no se ve |
| ShowinCountries | `showInCountries` | MNTP | Países |
| Hide in Countries | `hideInCountries` | MNTP | Países |
| Hidden | `hidden` | Bool | **Así se programa y se oculta** (ver `09-programar-ocultar-banners.md`) **[M]** |
| Tiers | `tiers` | MNTP | |
| Valid From / Valid To | `validFrom` / `validTo` | DateTime | **No funcionan** **[M]** |

### Ejemplo real (stage, en-US) **[U]**

```
callsortOrder: 5 · clickable: 1 · hidden: 0
ctaActionType: DEEPLINK · ctaActionText: shop · ctaTitle: Reserve Now
title: Exclusive Savings · description: Save 10% when you Reserve & Collect
image: 1 media · showInLocations: lista de aeropuertos
```

## Bloque carouselV2 (`cAROUSELV2`) **[U]**

Configuración del bloque:

| Alias | Tipo | Valores / notas |
|---|---|---|
| `v2sortOrder` | Dropdown | 1–13 y 15–20 (**no existe el 14**) |
| `variant` | Dropdown | `square` / `portrait` / `landscape` |
| `textOnImage` | Bool | |
| `cTAActionType` | Dropdown | `DEEPLINK` / `EXTERNAL_URL`. **Si la sección no lleva a ningún sitio, dejarlo vacío**: un DEEPLINK sin destino rompe el carrusel en la app. **[T]** |
| `clickable` | Bool | |
| `showInLocations`, `hideInLocations`, `disableInLocations` | MNTP | |
| `showInCountries`, `hideInCountries`, `disableInCountries` | MNTP | |
| `tiers` | MNTP | |
| `validFrom`, `validTo` | DateTime | No funcionan **[M]** |
| `carouselCard` | Block List | Tarjetas (`cAROUSELCARD`) |
| `heading_*`, `cTATitle_*`, `cTAActionText_*` | TextBox | Textos por idioma (sufijos en `06-traducciones-excel.md`) |

Tarjeta (`cAROUSELCARD`):

| Alias | Tipo | Notas |
|---|---|---|
| `csortOrder` | Dropdown | 0–20 |
| `ctaActionType` | Dropdown | `DEEPLINK` / `EXTERNAL_URL` |
| `show`, `hide`, `disable`, `tiers` | MNTP | |
| `showInCountries`, `hideInCountries`, `disableInCountries` | MNTP | |
| `validFrom`, `validTo` | DateTime | No funcionan **[M]** |
| `image_*` | **TextBox** | **URL** de la imagen por idioma. Siempre `https://cms.clubavolta.com/media/...`, nunca stage ni `cms-uat`. **[T][U]** |
| `title_*`, `description_*`, `ctaTitle_*`, `ctaActionText_*` | TextBox | Por idioma |

El carouselV2 **no tiene campo de logo**. **[M]**

## Pasos para crear un banner nuevo

1. Entrar en **PROD**. **[M]**
2. Abrir la Home global (5677 en PROD) o, si es Okinawa, la Home de su ubicación. **[T][R]**
3. En la variante **en-US**, añadir un bloque a la lista con **todos los campos** rellenos. **[M]**
4. En el resto de idiomas: añadir el bloque y traducir **solo título y subtítulo** (`title`, `description`). **[M]** Cada idioma tiene sus propios bloques: el `udi` de un bloque no se repite en otros idiomas (entre en-US y es solo coincide 1 de 66). **[U]** Por eso el bloque se añade en cada lista de idioma por separado. El procedimiento exacto en la interfaz (copiar desde inglés o crear a mano): **[NV]**.
5. **Japonés fuera**: la Home no tiene ja-JP. **[M][U]**
6. Guardar y publicar las culturas tocadas.

## Cómo se verifica

- En la app (beta o normal), que lee PROD. **[T]**
- Que el bloque existe en todas las culturas tocadas y con `hidden` como toca.

## Errores y trampas

| Trampa | Solución |
|---|---|
| Las listas por idioma tienen distinto número de bloques (en stage: en-US 72, ar 67, fr 67, pt-BR 65, el resto 66) **[U]** | No editar "por posición". Localizar el bloque por título y descripción en cada idioma; el `udi` no coincide entre idiomas **[U]**. |
| DEEPLINK con destino vacío rompe el carrusel **[T]** | Dejar `cTAActionType` vacío. |
| Imágenes de tarjetas apuntando a stage **[T]** | Usar siempre `cms.clubavolta.com/media`. |
| `v2sortOrder` no tiene el 14 **[U]** | Elegir otro valor. |
