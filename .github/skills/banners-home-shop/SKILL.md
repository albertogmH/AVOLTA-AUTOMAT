---
name: banners-home-shop
description: Crear, modificar, programar u ocultar banners y carruseles de la Home Screen y de la Shop Page de la app Club Avolta en Umbraco. Úsala para cualquier petición de la Home o de la Shop.
---

# Banners de la Home y de la Shop Page

## Dónde

- Los banners de la Home se crean y modifican **siempre en LIVE (PROD)**, no en stage.
- Hay una sola Home para todos los países: la **global**, nodo 6583 en stage y 5677 en PROD. La única excepción es **Okinawa**: sus ubicaciones tienen Home propia bajo `Countries / OKINAWA / Airports / {ubicación} / Home screen`.
- Los banners de la Home son los bloques **Call To Action Banner V2** (`callToActionBannerV2`). Cada idioma tiene su propia lista.
- La Shop Page funciona de forma muy parecida a la Home (solo banners) y también se trabaja **siempre en LIVE (PROD)**.

## Idiomas

- Un banner nuevo se crea en **inglés con todos los campos** rellenos. En el resto de idiomas solo se traducen el **título y el subtítulo**.
- **Japonés (ja-JP)** queda fuera del trabajo de banners.
- es-AR, vi y nl no se usan.

## carouselV2

- Los idiomas van como campos con sufijo dentro del bloque (`heading_en_us`, `heading_ja_jp`…), no como variantes.
- Las tarjetas igual: `title_*`, `image_*`, `ctaActionText_*`.
- El carouselV2 no tiene campo de logo.
- **Un CTA de tipo DEEPLINK con destino vacío rompe el renderizado** del carrusel en la app. Si una sección no lleva a ningún sitio, deja `cTAActionType` vacío.
- Las URLs de imagen que van en campos de texto deben apuntar a producción: `https://cms.clubavolta.com/media/...`. Comprueba que no apunten a stage ni a `cms-uat`.

## Programar cambios

- Los campos **validFrom** y **validTo** de los bloques **no funcionan**.
- Para programar un banner: se deja el bloque publicado con **Hidden** y el día que toca se cambia el Hidden y se publica.
- Umbraco programa nodos enteros, no campos sueltos: un cambio de un solo bloque no se puede programar con Scheduled Publishing sin arrastrar el resto del nodo.

## Deeplinks

- Benefit: `rewards/{id}`.
- Sección de la app: su nombre, por ejemplo `home` o `shop`.
- Páginas de `managedContent`: **sin confirmar**. La documentación dice `content-pages/<identifier>`, pero el que funciona hoy en la Home global es `managed_content/<identifier>/`. Pregunta al usuario antes de usarlo.

## Detalle

Estructura de nodos y bloques, y ejemplos: [banners de la Home](../../../agent-system/knowledge/umbraco/02-procesos/07-banners-home.md), [Shop](../../../agent-system/knowledge/umbraco/02-procesos/08-banners-shop.md), [programar u ocultar](../../../agent-system/knowledge/umbraco/02-procesos/09-programar-ocultar-banners.md). Lo marcado **[NV]** no está verificado.
