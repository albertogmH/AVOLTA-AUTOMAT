# 4. Mapas de referencia

Salvo que se indique, los IDs son de **stage** (Club Avolta), leídos el 16/12/2026. **[U]** En PROD los IDs numéricos son otros; los **UDI/GUID son iguales**. **[T]**

## Entornos

| Entorno | Backoffice | Rango de IDs |
|---|---|---|
| Club Avolta stage / UAT | `https://stage-club-avolta.euwest01.umbraco.io/umbraco` | 5xxxx (y menores) **[T]** |
| Club Avolta PROD | `https://club-avolta.euwest01.umbraco.io/umbraco` | 2xxxx **[T]** |
| Avolta GO stage | `https://stage-avolta-go.euwest01.umbraco.io/umbraco` | — |
| Avolta GO PROD | `https://avolta-go.euwest01.umbraco.io/umbraco` | — |
| Lectura de datos | `cms.clubavolta.com` (PROD), `cms-uat.clubavolta.com` (stage) | **[M]** |

La app (también la beta) lee **PROD**. **[T]**

## Nodos clave (Club Avolta)

| Nodo | Stage | PROD |
|---|---|---|
| Raíz `Dufry` | 4527 **[U]** | **[NV]** |
| `Countries` | 4543 **[U]** | **[NV]** |
| Benefits globales: `Dufry / Benefits / Benefits` | 9114 / **9115** **[U]** | **[NV]** |
| `World Wide Benefits` | 38080 **[U]** | **[NV]** |
| `Tier Benefits` | 56892 **[U]** | **[NV]** |
| **Home Screen global** (todos los países salvo Okinawa) | **6583** **[U][T]** | **5677** **[T]** |
| Home de Okinawa, Ryukyo Island (`…/OKINAWA/Airports/55710/`) | 57326 **[U]** | **[NV]** |
| Home de Galleria Okinawa (`…/OKINAWA/Airports/55711/`) | 57526 **[U]** | 26498 **[T]** |
| `Shop page content` | 6557 **[U]** | **[NV]** |
| Shopping Banner (R&C Enabled) | 6566 **[U]** | **[NV]** |
| Shop R&C Disabled | 6559 **[U]** | **5634** **[M]** |
| `Managed_Content` (carpeta) | 6494 **[U]** | **[NV]** |
| `Category Pills` | 6537 **[U]** | **[NV]** |
| Tiers (carpeta) | 4529 **[U]** | **[NV]** |
| Categories (carpeta) | 4546 **[U]** | **[NV]** |
| Loyalty Labels (carpeta) | 45066 **[U]** | **[NV]** |

Otros hijos de `Dufry` en stage: Administration (4528), Cities (4532), DragonPass Info (6584), Documents (6530), Educational Contents (55763), Features Flag (6539), Personal Shopper (6542), Services (6573), Socials (6552), Entertainment Home (6561), Global TAC (6577), Boutique_Global (17921), Announcements (45286), Rewards Screen (49330), My Club (54967), PWA Features (58163). **[U]**

## Estructura de un país **[U]**

`Countries / {PAÍS}` (tipo `templateCountry`) tiene estos hijos (ejemplo UNITED KINGDOM 4568):

| Hijo | Tipo | Stage (UK) |
|---|---|---|
| Airports | `airports` | 4569 |
| Country Content | `countryContent` | 5374 |
| Contacts | `contacts` | 5334 |
| **Benefits / Benefits** | `benefits` / `benefits` | **8599 / 8600** |
| Emporium | `emporium` | 5443 |
| TAC | `tac` | 5405 |
| Socials | `socials` | 5446 |

Lista completa de países y aeropuertos con ID: `04b-aeropuertos-stage.md`.

## Tiers **[U]**

| ID stage | Nombre | UDI (igual en PROD) |
|---|---|---|
| 4651 | Silver | `umb://document/b33c537d79964c8685a97c74795fca68` |
| 4595 | Gold | `umb://document/6512e17cbbfa48a4bd2c423e2f76ec1e` |
| 4663 | Platinum | `umb://document/cd30513f507b40d7aa21f10c74d0013b` |
| 4665 | VIP | `umb://document/d1e8c8608ef645ff83ccdbf4f55a5e95` |
| 4650 | Employee | `umb://document/b1cbf0ac792845f9a3f9d2d27c186ee1` |
| 4614 | Partner | `umb://document/7ceca7f114274a03b72c6418df6e69dc` |
| 4592 | Diamond | `umb://document/611d12a0ff394a1e819da3b2841e9dc7` |
| 4685 / 4531 / 4583 / 4530 | MC Club / MCC1 / MCC2 / MCC3 | — |
| 55719 / 55720 / 55767 / 55766 / 55765 | Silver / Gold / Platinum / Diamond / Ambassador **Okinawa** | — |

Reglas **[M][R]**:

- "All Tiers" = Silver, Gold, Platinum, VIP, Employee, Partner.
- Diamond no se usa, salvo en Okinawa (Diamond y Ambassador). Okinawa tiene **sus propios nodos de tier**. **[U]**
- Uso de MC Club / MCC1–3: **[NV]**.

## Categorías de benefit (`lbCategoryBenefit`) **[U]**

Shopping (4649), New (4689), Food & Drink (4634), Beauty (4647), Fashion (4547), Travel (4694), Lifestyle (4609), Good Causes (11989).

## Loyalty Labels (`labelID`) **[U]**

PRIZE_DRAW (45068), COMING_SOON (45067).

## Idiomas y culturas por tipo de contenido

### Idiomas definidos en Umbraco Club Avolta **[U]**

en-US (por defecto), ar, zh, zh-HK, zh-CN, da, nl, fi-FI, fr, de, el, id, it-IT, ja-JP, ko, ms, no, pt-BR, ru, es, sv-SE, th-TH, tr-TR, vi.

Idioma de respaldo (fallback) configurado: lo tienen ar, zh, da, nl, fi-FI, fr, el, id, it-IT, ko, ms, ru, sv-SE, th-TH, tr-TR y vi. **No** lo tienen zh-HK, zh-CN, de, ja-JP, no, pt-BR y es. **[U]**

### Qué idiomas se trabajan

| Contenido | Idiomas | Fuente |
|---|---|---|
| Benefit local y global | en-US, ar, zh-CN, zh-HK, ja-JP, ko, de, fr, it-IT, es, pt-BR, ru, sv-SE, fi-FI, el, th-TH | **[R][U]** |
| Banners Home / Shop | Los mismos **sin ja-JP**; nuevo banner completo en inglés, en el resto solo título y subtítulo | **[M][U]** |
| Nunca | es-AR, vi, nl | **[M][R]** |
| Avolta GO | Ver `02-procesos/10-avolta-go.md` (códigos distintos) | **[U]** |

## Document types principales **[U]**

| Nombre | Alias | Uso |
|---|---|---|
| Benefit | `benefitt` | Benefit local |
| Benefit_Global | `benefit_Global` | Benefit global |
| Benefit_Global (copy) | `benefit_Global1` | **[NV]** (copia, no usar) |
| Tier Benefit | `tier_benefit` | Tier Benefits (mismos campos que el global + `icon`) |
| Benefits | `benefits` | Carpeta de benefits |
| Home Screen | `homeScreen` | Home |
| Shop page content | `shoppagecontent` | Carpeta de la Shop |
| Shop R&C Enabled | `shoppingBanners` | Shop con R&C |
| Shop R&C Disabled | `shopRCDisabled` | Shop sin R&C |
| Managed Content | `managedContent` | Páginas de contenido sueltas |
| Managed_Content | `managed_Content` | Carpeta de Managed Content |
| Country | `templateCountry` | País |
| Airports | `airports` | Carpeta de aeropuertos de un país |
| Airport | `airport` | Aeropuerto / ubicación |
| Tier | `gettiers` | Tier |
| Category Pills | `category_Pills` / `categoryPills` | Category Pills (fuera del trabajo habitual) |

## Bloques (element types) principales **[U]**

| Nombre | Alias | Clave | Dónde se usa |
|---|---|---|---|
| Call To Action Banner V2 | `callToActionBannerV2` | `b411a585-e067-4fd0-a91a-6fd35b34fcab` | Home (`callToActionBannerV2`) |
| Call To Action Banner | `callToActionBanner` | `66467b0a-45a6-48bd-9d87-4961d5e9071b` | Shop (`shoppingBanner`), Home |
| CAROUSEL V2 | `cAROUSELV2` | `981cabe1-35c0-41dc-86c9-ae5caf586a31` | Home y Shop (`carouselV2`) |
| CAROUSEL CARD | `cAROUSELCARD` | `5f718375-0207-48ce-9fcc-5873b49c5fe5` | Tarjetas del carouselV2 |
| Smart Grid | `smartGrid` | `31dbbdcd-a1da-473c-af41-2af0c7818644` | Home y Shop |

Campos de cada bloque: `02-procesos/07-banners-home.md` y `08-banners-shop.md`.

## Managed Content (`managedContent`) **[U]**

| Alias | Tipo | Varía |
|---|---|---|
| `identifier` | TextBox | No (se usa en el deeplink) |
| `title` | TextBox | Sí |
| `image` | **TextBox (URL)** | Sí |
| `video` | TextBox | Sí |
| `content` | RTE | Sí |
| `ctaButton` | Bool | No |
| `ctaTitle` | TextBox | Sí |
| `ctaActionType` | Dropdown: `DEEPLINK` / `EXTERNAL_URL` / `IFRAME` | No |
| `ctaActionTarget` | TextBox | Sí |

## Deeplinks

| Destino | Formato | Fuente |
|---|---|---|
| Benefit | `rewards/{id}` | **[M]** |
| Sección de la app | su nombre: `home`, `shop`… | **[M][U]** |
| Esquema completo visto en un benefit | `clubavolta://partners` | **[U]** |
| Managed Content | `content-pages/<identifier>` (documentado) o `managed_content/<identifier>/` (el que funciona en la Home global) | **[T]**, sin confirmar |

## Fechas

| Campo | Zona |
|---|---|
| Scheduled Publishing (`releaseDate`, `expireDate`) | **UTC** **[T]** |
| `startDate`, `expiry_date` | **Hora de Madrid** **[T]** |

Diferencia de 1 h en invierno y 2 h en verano. **[T]** Ejemplo verificado: `expiry_date` 2027-01-15 23:30 ↔ Unpublish 2027-01-15 22:30 UTC. **[U]**
