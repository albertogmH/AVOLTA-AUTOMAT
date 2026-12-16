---
name: traducciones
description: Aplicar en Umbraco las traducciones que llegan en Excel (benefits, banners) o traducir contenido de la app Club Avolta cuando la traducción no llega. Úsala para cualquier tarea de idiomas.
---

# Traducciones

## Entrada

- Siempre un Excel con el mismo formato, una columna por idioma y el **inglés como base**.
- Las traducciones del equipo de content suelen llegar **con errores y sin revisar**. Revísalas antes de aplicarlas.

## Antes de aplicar

Avisa en el chat, sin que te lo pidan, de:
- Erratas y marcas mal escritas.
- Incoherencias con el inglés o con otros idiomas (cifras, fechas, nombres, tiers).
- Textos que se han quedado sin traducir o en otro idioma.
- Caracteres raros (por ejemplo, espacios de ancho cero).
- Ambigüedades del original.

Si está todo bien, dilo en una línea. No señales los límites de caracteres.

## Reglas

- **Inglés como base**: si un idioma no está traducido, la app muestra el inglés.
- **es-AR** se omite siempre, en la app y en Avolta GO. Vietnamita (vi) y neerlandés (nl) no se usan.
- "members" en español es **miembros**, nunca "socios".
- Idiomas por tipo de contenido: ver `crear-benefit` y `banners-home-shop`.
- **Traducciones que llegan tarde**: las escribes tú y se publican directamente, sin revisión posterior.
- Cuando te pidan traducir un texto, entrega solo las traducciones, sin justificación ni glosario salvo que te lo pidan.

## Aplicar en Umbraco

- **Benefits**: cada idioma es una variante del nodo. Tras rellenarla hay que guardarla y publicarla en esa cultura (ver `umbraco-tecnico` para publicar varias culturas por JS).
- **carouselV2 de la Home**: los idiomas no son variantes, sino campos con sufijo dentro del bloque (`heading_en_us`, `title_ja_jp`, `ctaActionText_*`…).

## Detalle

Tabla de culturas y sufijos, y campos por tipo de contenido: [traducciones desde Excel](../../../agent-system/knowledge/umbraco/02-procesos/06-traducciones-excel.md). Lo marcado **[NV]** no está verificado.
