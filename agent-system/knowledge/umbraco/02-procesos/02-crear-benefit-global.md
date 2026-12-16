# Proceso: crear un benefit global

Benefit que aplica a varios países o a ubicaciones concretas de distintos países. Document type **Benefit_Global**, alias `benefit_Global`. **[U]**

## Entrada esperada

Igual que el benefit local: ticket de JIRA con Excel, imagen y logo. **[M]** Columnas del Excel: **[NV]**.

## Dónde se crea

`Dufry / Benefits / Benefits` → en stage: `Dufry (4527) / Benefits (9114) / Benefits (9115)`. **[U]**

Hermanos de esa carpeta (no son benefits globales normales): `World Wide Benefits (38080)` y `Tier Benefits (56892)`. **[U]**

## Pasos en el backoffice

1. Backoffice de **stage**. **[T]**
2. `Content / Dufry / Benefits / Benefits`. **[U]**
3. Crear un nodo hijo de tipo **Benefit_Global** (clics estándar de Umbraco 13). **[NV]**
4. Rellenar en-US, luego el resto de idiomas.
5. Unpublish en Scheduled Publishing; nunca Publish en stage. **[M]**
6. **Save and publish** en stage.
7. JIRA (`05-jira.md`) y, tras la aprobación, `04-transferir-a-prod.md`.

## Diferencias con el benefit local **[U]**

Los campos son casi iguales que en `01-crear-benefit-local.md`, con estos cambios:

| Local (`benefitt`) | Global (`benefit_Global`) | Nota |
|---|---|---|
| `lbTitleBenefit` | `title` | Título de la tarjeta, varía por idioma |
| `lbSubtitleBenefit` | `subTitle` | Subtítulo, varía por idioma |
| `lbImagesBenefit` | `imageDefault` | Imagen, varía por idioma |
| `lbTierBenefit` | `tier` | En los ejemplos se usa `tiers`, no `tier` |
| `airports` / `additionalAirports` / `excludedAirports` / `availableForAllAirports` | **No existen** | Se usan los campos de visibilidad de abajo |
| `expiry_date` no varía | `expiry_date` **varía por idioma** | Rellenarlo en cada variante **[T][U]** |

### Campos de visibilidad (solo en global) **[U]**

| Etiqueta UI | Alias | Tipo | Filtra a |
|---|---|---|---|
| Show In Locations | `show` | MNTP | aeropuertos (`airport`) y tiers |
| Hide In Locations | `hide` | MNTP | — **[NV]** |
| Disable In Locations | `disable` | MNTP | — **[NV]** |
| Show in Countries | `showInCountries` | MNTP | países (`templateCountry`) |
| Hide in Countries | `hideInCountries` | MNTP | — **[NV]** |
| Disable in Countries | `disableInCountries` | MNTP | — **[NV]** |
| ShowByType | `showByType` | MNTP | tipos de ubicación. **No se usa.** **[M]** |
| HideByType | `hideByType` | MNTP | **[NV]** |
| DisableByType | `disableByType` | MNTP | **[NV]** |

En los dos ejemplos revisados, los aeropuertos se eligen en **Show In Locations** (`show`). **[U]** Cuándo usar `showInCountries` en vez de `show`: **[NV]**.

## Reglas por idioma

- Los mismos 16 idiomas que el local, sin excepciones. **[R]** Verificado en un global de stage con los 16 publicados. **[U]**
- Hay globales publicados **solo en en-US** (ejemplo: campaña de partner de aerolínea). **[U]** Cuándo se hace así: **[NV]**.
- Imágenes: solo en inglés. **[R]**

## Cómo se verifica

Igual que el local (estado Published por variante y pantallazo en la beta).

## Errores y trampas

| Trampa | Solución |
|---|---|
| Alias distintos a los del local (`title` y no `lbTitleBenefit`) **[U]** | Leer el alias del document type antes de escribir por JS. |
| `expiry_date` varía por idioma **[T][U]** | Ponerlo en todas las variantes publicadas. |

## Ejemplo real anonimizado (stage, global en 16 idiomas) **[U]**

| Campo | Valor |
|---|---|
| benefitName | `<Marca> Discount Global - All Tiers \| 2026-12` |
| lbTypeBenefit | `Airport` |
| lbCategoryBenefit | `Fashion` |
| tiers | Silver, Gold, Platinum, VIP, Employee, … |
| isExclusiveToTier | `1` |
| show | Aeropuertos de Argentina, Brasil, Ecuador… elegidos a mano |
| title / lbTitleBenifitContent | `Travel better with <Marca>` |
| subTitle | `Member discount` |
| startDate | `2026-12-04 00:30:00` |
| expiry_date (en-US) | `2027-01-15 23:30:00` |
| lbBodyBenefitContent | Copy + "Scan your member QR code at the till…" + enlace de T&C |
| Idiomas publicados | en-US, ar, zh-HK, zh-CN, fi-FI, fr, de, el, it-IT, ja-JP, ko, pt-BR, ru, es, sv-SE, th-TH |
