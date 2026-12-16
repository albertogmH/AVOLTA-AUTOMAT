# Proceso: banners de la Shop Page

## Contexto

- La Shop Page funciona de forma muy parecida a la Home y en ella **solo se trabajan los banners**. **[M][R]**
- Según la memoria, los banners de la Shop "aún no se habían trabajado" como proceso habitual. **[M]**

## Dónde **[U]**

`Dufry / Shop page content (6557, stage)` tiene dos nodos hijos:

| Nodo stage | Nombre | Document type | Para qué |
|---|---|---|---|
| 6566 | Shopping Banner | `shoppingBanners` ("Shop R&C Enabled") | Shop con Reserve & Collect activo |
| 6559 | Shop R&C Disabled | `shopRCDisabled` | Shop en aeropuertos sin Reserve & Collect |

En PROD, "Shop R&C Disabled" es el nodo **5634**. **[M]** ID de PROD de "Shopping Banner": **[NV]**.

## Estructura de los dos nodos **[U]**

| Etiqueta UI | Alias | ¿Varía por idioma? | Bloque |
|---|---|---|---|
| **Shopping Banner** | `shoppingBanner` | Sí | `callToActionBanner` |
| Smart Grid | `smartGrid` | Sí | `smartGrid` |
| Online Shopping Grid | `onlineShoppingGrid` | Sí | `smartGrid` |
| Brand Boutique Grid | `brandBoutiqueGrid` | Sí | `smartGrid` |
| Product Categories Carousel | `productCategoriesCarousel` | Sí | `rEWARD_CATEGORIES_CAROUSEL` |
| Carousel v2 | `carouselV2` | No | `cAROUSELV2` |
| Top Sort Banner | `topSortBanner` | No | `tOPSORT` |
| TopSort Brand Carousel | `topSortBrandCarousel` | Sí | `topSortBrandCarousel` |

## Bloque Call To Action Banner (`callToActionBanner`) **[U]**

| Etiqueta UI | Alias | Tipo | Valores |
|---|---|---|---|
| Sort Order | `sortOrder1` | Dropdown | 1–20 |
| Image | `image` | Media | |
| ctaAction Type | `ctaActionType` | Dropdown | `DEEPLINK` / `EXTERNAL_URL` |
| ctaAction Text | `ctaActionText` | TextBox | destino |
| Clickable | `clickable` | Bool | |
| Title | `title` | TextBox | se traduce |
| Description | `description` | TextBox | se traduce |
| CtaTitle | `ctaTitle` | TextBox | |
| Content Position | `contentPosition` | Dropdown | `center` / `left` |
| Show In Locations / Hide In Locations | `showInLocations` / `hideInLocations` | MNTP | aeropuertos y tiers |
| Show in Countries / Hide in Countries | `showInCountries` / `hideInCountries` | MNTP | países |
| Hidden | `hidden` | Bool | para ocultar y programar |
| Tiers | `tiers` | MNTP | |
| Valid From / Valid To | `validFrom` / `validTo` | DateTime | no funcionan **[M]** |

### Ejemplo real (stage, en-US) **[U]**

```
sortOrder1: 1 · clickable: 0 · hidden: 0 · contentPosition: left
ctaActionType: DEEPLINK · ctaActionText: shop
title: MEMBERS EXCLUSIVE · description: Save up to 10% when you buy online or in store
showInLocations: lista de aeropuertos
```

## Pasos

Mismos criterios que la Home (`07-banners-home.md`):

1. Entorno: **siempre en LIVE (PROD)**, igual que la Home. **[R]**
2. Bloque nuevo en en-US con todos los campos; en el resto de idiomas solo título y subtítulo. **[M]**
3. Guardar y publicar las culturas tocadas.

## Errores y trampas

- Un mismo aeropuerto puede aparecer en el nodo R&C Enabled o en el Disabled; si se oculta un aeropuerto en un bloque genérico (por ejemplo con "Hide In Locations"), se puede quedar sin banner al caducar otro. **[M]**
