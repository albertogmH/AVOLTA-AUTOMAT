# Contrato MENUBANNER

Tipo y carpeta: `MENUBANNER`. Banners de los desplegables del navbar de la home;
no son Trending ni un carrusel Swiper. Contrato de autoria, no prueba de SDK.

## Inventario Y Seleccion

Inspeccionar TODAS las entradas principales del navbar por home/store/idioma,
incluidas las que no tienen banners o no son elegibles para conversion. Nombre:
span del enlace principal o etiqueta del button. Categoria ID: sufijo numerico
de `.megamenu-wrapper[id="megamenu-wrapper-27"]`, corroborado con
`button[aria-controls="megamenu-wrapper-27"]`. No confundir con Store ID.
Registrar orden, nombre, Category ID, wrapper, region `.banner-blocks`, variantes
mobile/desktop, originales y tags Topsort por categoria. Entradas sin wrapper/ID
se reportan con dato desconocido, nunca se inventa una categoria.

Solo implementar estas tres familias con los IDs EXACTOS siguientes:

| Categoria | ID Topsort |
| --- | --- |
| Beauty | beauty-menu-banner-1 |
| Liquor | liquor-menu-banner-1 |
| Accessories | accessories-menu-banner-1 |

`accessories` es la grafia autorizada del ID en HTML nuevo. La variante historica
`accesories-menu-banner-1` tambien es valida y se conserva donde ya existe (ver
Defectos En Categorias Ya Implementadas). En otros idiomas,
identificar la familia por evidencia de navegacion/metadata de esa home, no por
posicion, numero global supuesto o traduccion inventada. Identidad incierta:
AMBIGUOUS, sin conversion. Otras entradas: reportar SIN_CAMBIOS_FUERA_DE_ALCANCE.

Inspeccionar ambas regiones `.banner-blocks.d-md-none` y
`.banner-blocks.d-none.d-md-flex` si existen. Un mirror de la misma fuente no
es otra campana ni otro banner original. No sumar copias mobile/desktop. Si
difieren y no se puede establecer la fuente original, bloquear esa categoria.
No modificar listas de enlaces, navbar, wrapper ni Page Builder de la pagina.

Tags Topsort reales dentro de la region de una categoria (incluido mirror):
SKIPPED_ALREADY_TOPSORT, aunque parcial, sin HTML nuevo ni reparacion implicita.
Continuar con las otras categorias. Solo declarar la home ya implementada si
TODAS sus categorias elegibles estan implementadas; no basta con una categoria.
En implementacion, una categoria elegible sin region tambien se crea con cero
fallbacks si el inventario es suficiente. En check solo, registrar ABSENT sin
generar. Fuente incompleta no equivale a cero banners.

## HTML De Autoria

Entregar un solo bloque por categoria, sin navbar ni wrapper `.banner-blocks`,
sin `<topsort-banner-mirror>`, location, language, estilos `--ts-banner-*` ni
comentarios/atributos de runtime. Todo HTML MENUBANNER, tenga o no slots
`data-ts-no-fallback`, lleva ARRIBA, antes del comentario WPP y del banner, este
bloque `<style>` canonico (identico en todos, una sola vez; es el unico CSS
permitido):

```html
<style>
.menu-banners topsort-banner[data-ts-no-fallback] {
    display: none;
}
.menu-banners topsort-banner-slot[data-ts-no-fallback] {
    display: none;
}
</style>
```

Forma autorizada del contenedor:

```html
<topsort-banner context width="600" height="400" id="beauty-menu-banner-1">
  <div class="menu-banners">
    <!-- Tres slots predefined, en orden HTML 1, 2, 3. -->
  </div>
</topsort-banner>
```

Cambiar solo el ID por el de la familia confirmada. Usar `context` sin valor;
no anadir `data-ts-no-context` del ejemplo anterior: el ultimo ejemplo de autoria
confirmado usa solo `context`. No copiar CSS de Trending ni anadir otro CSS que el
`<style>` canonico de arriba. Los HTML ya generados antes de esta regla no lo llevan:
no se regeneran, pero al guardarlos con topsort-magento se les antepone (ver la skill de
Magento); un reporte nuevo lo incluye siempre.

Cada slot contiene esta estructura de destinos dinamicos. Ejemplo vacio para un
slot sin fallback; no es una creatividad ni un motivo para marcar campos pendientes:

```html
<topsort-banner-slot predefined rank="1" data-ts-no-fallback>
  <div class="menu-banners__item">
    <a data-ts-field="target:href" class="menu-banners__itemImg -desktop">
      <img data-ts-field="mobileImage:src, altText: alt" class="only-mobile" alt="">
      <img data-ts-field="mainImage:src, altText: alt" class="only-desktop" alt="">
    </a>
    <div class="menu-banners__content">
      <p data-ts-field="headline:textContent" class="menu-banners__text"></p>
      <a data-ts-field="target:href, ctaText:textContent, ctaAriaLabel:aria-label"></a>
    </div>
  </div>
</topsort-banner-slot>
```

En slots con fallback, conservar imagenes mobile/desktop, srcset/sources si los
hay, alt, headline, CTA, aria-label y cada href autentico. Los href de imagen y
CTA pueden diferir: no igualarlos por compartir variable `target`. Si falta una
imagen/aria-label/texto, conservar destino dinamico sin inventar contenido ni
copiar otra campana. No usar `src=""`, `href="#"` ni placeholders como relleno.
Parsear mappings por pares separados por coma, tolerando espacios; variables y
propiedades case-sensitive. No aplicar los cuatro bindings de Trending.

## Ranks Y Fallbacks

Siempre EXACTAMENTE tres slots `predefined`, ranks unicos en orden DOM 1,2,3.
Con N originales visibles, conservar su orden relativo en los ultimos N ranks:

| Originales | Ranks con fallback | Ranks data-ts-no-fallback |
| --- | --- | --- |
| 0 | ninguno | 1,2,3 |
| 1 | 3 | 1,2 |
| 2 | 2,3 | 1 |
| 3 | 1,2,3 | ninguno |

Prioridad de permanencia 3, luego 2, luego 1; NO invertir el orden HTML ni el
orden de los originales. Slots nuevos sin fallback mantienen la estructura y
bindings vacios; no duplicar imagenes/copy de los visibles. `data-ts-no-fallback`
en el slot, no en el banner completo: no ocultar fallbacks reales por accidente.
El atributo permite ocultar cuando no hay respuesta/consentimiento, pero esa
conducta requiere SDK y no queda probada por inspeccion estatica.
Mas de tres originales: BLOCKED, pedir seleccion; no descartar silenciosamente.
Los megamenus solo tienen tres posiciones: el HTML generado y todo snippet
guardable llevan EXACTAMENTE tres slots con ranks 1, 2, 3; nunca un rank 4 o
superior ni mas de tres slots. Hasta que el usuario elija tres, la categoria
BLOCKED no genera HTML ni entrada TO IMPLEMENT.

### Defectos En Categorias Ya Implementadas

Una categoria con tags Topsort reales sigue siendo SKIPPED_ALREADY_TOPSORT: sin
HTML nuevo, sin TO IMPLEMENT y sin guardado. El reporte anota, solo como
informacion, sus defectos detectables:

- `ID_MISMATCH`: el `id` del `<topsort-banner>` no corresponde a su familia
  (p. ej. `beauty-menu-banner-1` en una categoria Accessories, `liquor-menu-banners`,
  `accessory-menu-banner-1` o sin `id`). En Accessories, `accessories-menu-banner-1` y
  `accesories-menu-banner-1` son AMBOS validos: el HTML ya implementado conserva la
  grafia que tenga y no es defecto. La grafia `accessories` del contrato solo fija el ID
  de los HTML nuevos.
- `RANK_OVER_3`: ranks 4 o superiores, ranks repetidos o slots distintos de tres.
  Es solo reporte: elegir que slot sobra exige decision del usuario.
- `LINK_TEMPLATE`: `link_block.phtml` o `link_inline.phtml` en un `href`.

Solo `ID_MISMATCH` es reparable y unicamente con peticion explicita del usuario para
ese pedido: genera la entrada `TO IMPLEMENT (REPAIR ID): <id actual> -> <id esperado>`
(modo B), sin HTML nuevo; el cambio es solo el valor del atributo `id`, con el resto
del bloque intacto. `<id esperado>` = prefijo de la familia correcta + `-menu-banner-1`;
en Accessories, la grafia que usen los demas bloques Accessories ya Topsort de esa
misma DIV (la mayoritaria) y, sin evidencia, `accessories`. Si el HTML ya tiene un id
valido de la familia, no se cambia. Sin esa peticion, una categoria ya Topsort no se
toca aunque tenga defectos.

El ejemplo de usuario incluye `{{block class="Magento\Cms\Block\Block"
block_id="menu_banner_additional"}}` y creatividades en slots nofallback.
Preservarlos solo si existen en la autoria suministrada, nunca agregarlos desde
el ejemplo ni inferir la directiva desde su DOM renderizado. Si el bloque opaco
impide saber el conteo/origen, pedir fuente; no duplicar su contenido expandido.

## Magento Y Fuentes

Autoria local: preservar directivas autenticas sin ejecutarlas. Captura live:
conservar URLs renderizadas, nunca inventar widgets/media/store. Los `href` al
mismo host de la home se entregan relativos (path+query+fragmento desde `/`,
conservando `/idioma/store_id/`), segun URLs Relativas del contrato CLPBANNER;
imagenes y otros hosts quedan como estan.
Trabajar con copia desconectada; no modificar/publicar la web.

Los `href` del reporte son los renderizados de la home (absolutos, o relativos del mismo
host); el reporte no inventa directivas. Al guardar con topsort-magento se restauran
en el snippet las directivas del bloque actual (`{{store direct_url=...}}`, widget de
categoria) segun
[Href Con Directivas Magento](../../topsort-magento/SKILL.md#href-con-directivas-magento-menubanner).

Dentro de `href="{{widget ...}}"`, Category Link debe usar exclusivamente
`template="Magento_Catalog::category/widget/link/link_href.phtml"`.
`link_block.phtml` y `link_inline.phtml` generan markup, no una URL; no entregarlos
en atributos. En conversion autorizada, corregir solo ese template manteniendo
id_path y demas datos, y registrar el ajuste. En categorias ya implementadas,
reportar defecto sin reparar salvo peticion expresa. Preservar literalmente las
comillas de la sintaxis Magento; un parser HTML generico puede no hacer round-trip.
Dialogo CMS: Template -> Category Link URL Only, no el Block preseleccionado.
Si se autoriza despues una comprobacion de pagina guardada: en view-source buscar
`href="<div`; deben ser cero coincidencias. No guardar/publicar para probarlo.

## Entrega Por Store E Idioma

Mantener fecha, grupo tipo/hostname, idiomas, confirmacion MD/chat y comparacion
conservadora del implementer. MENUBANNER sigue exactamente la estructura TRENDING:
`MENUBANNER-[host]/report.md` unico en la carpeta padre. Dentro del reporte, una
seccion por store/idioma con TODAS las categorias del navbar en orden y su
nombre/Category ID/estado. Cada categoria convertida incluye HTML completo y
enlace directo a su archivo en la subcarpeta de idioma. No MD por store/idioma
ni reportes dentro de carpetas de idiomas: estas contienen solo HTML.
No tablas de implementacion. Esta estructura rige tambien para futuros tipos
cuando tengan contrato soportado, no habilita tipos aun UNSUPPORTED.

HTML independiente por categoria para copiar solo su bloque:
`[idioma]/[CATEGORIA]-store-[IDs]-[idioma].html`. Prefijos exactos `BEAUTY`,
`LIQUOR` y `ACCESSORIES`; ejemplo `en/BEAUTY-store-196_198-en.html`.
Category ID permanece en el reporte y comentario, no en el filename. No cambiar
el ID Topsort `accessories-menu-banner-1` por usar `ACCESSORIES` en el filename.
Validar ausencia de colisiones; renombrado conserva bytes y actualiza enlaces,
sin regenerar contenido. Comentario con todos
los nombres/Store IDs/URLs, con idioma en mayusculas junto a cada nombre;
`IDIOMA: <IDIOMA EN MAYUSCULAS>` y `<Categoria> - Category ID:<ID>` en lineas
separadas. Despues del comentario informativo y una linea en blanco, incluir
`<!-- WPP <Nombre general de la tienda> <dd/mm/aa> Topsort -->` inmediatamente
antes del banner, segun la regla comun del implementer; el `<style>` canonico va justo
antes del comentario WPP, tras la linea en blanco. Desde el `<style>` hasta el cierre
del banner se copia a Magento; el comentario informativo no. No concatenar varias
categorias en un unico fragmento pegable. `report.md` del grupo contiene las
secciones de cada store/idioma y enlaza directamente los HTML; conservar resumen
raiz de omitidas/defectos. Una categoria
omitida se registra con su Store ID y Category ID aunque otras se conviertan.
Home totalmente implementada: indicarlo tambien en resumen general, sin HTML.

Solo compartir HTML entre stores si coinciden familia/Category ID, fallbacks,
campos (incluidos CTA/mobile), URLs completas, contexto y estructura de los tres
slots; conservar en el reporte padre todas las identidades de store/idioma
asociadas, con enlace y codigo comun completos.
No crear HTML para categorias ya implementadas o fuera de alcance. En chat usar
la misma estructura de home/idioma y categorias, sin crear archivos.

## Modos De Reporte (A Y B)

Como CLPBANNER, MENUBANNER tiene dos modos de reporte. Antes de capturar, el agente
ofrece ambos y recomienda B; el usuario elige.

- **Modo A, sin Magento (store por store).** Comportamiento de
  [Entrega Por Store E Idioma](#entrega-por-store-e-idioma), sin cambios.
- **Modo B, con Magento (por bloque, una carpeta por DIV).** Pensado para que el
  mismo agente guarde despues con [topsort-magento](../../topsort-magento/SKILL.md#guardado-menubanner-en-bloques-existentes).
  Requiere que el usuario acepte un inventario de SOLO LECTURA de los
  bloques `menu_banner_[Category ID]` de Beauty, Liquor y Accessories, segun
  [Inventario MENUBANNER](../../topsort-magento/SKILL.md#inventario-menubanner-solo-lectura);
  el login lo hace el script de inventario con las credenciales de `.env` sin que el
  agente las lea ([login automatico](../../topsort-magento/SKILL.md#login-automatico-por-script);
  manual solo como respaldo si queda BLOCKED).
  Texto canonico del alcance que ofrece el agente: «solo lectura de metadatos
  (id, titulo, identifier, estado, store views) de los bloques `menu_banner_[ID]` de
  Beauty, Liquor y Accessories de esa DIV, sin abrir bloques ni guardar; filtrar el
  grid por Identifier puede persistir preferencias de vista del Admin». Elegir B
  tras esa oferta ES la aceptacion explicita; si el usuario ya nombra B, se enuncia el
  alcance en una linea sin otra confirmacion. DIV y entorno los declara el usuario,
  nunca se infieren. Sin eleccion de B, login declinado o inventario BLOCKED: ofrecer
  el modo A y esperar confirmacion. El inventario no autoriza guardar.

### Captura E Inventario (Modo B)

La unidad de trabajo es el BLOQUE Magento, no la tienda: un mismo bloque
`menu_banner_[ID]` se muestra en varias vistas (el DIV9 de pruebas: 11 vistas EN en un
solo bloque), asi que se sigue el flujo del
[modo B de CLPBANNER](./clp-banner.md#uso-del-mapa-en-la-captura-modo-b): el inventario
dice que bloques hay y la home de una tienda de referencia dice que contienen.

1. Los Category ID elegibles (Beauty, Liquor, Accessories) salen de una home de
   referencia de la DIV (wrapper `megamenu-wrapper-[ID]` y nombre del enlace principal
   como evidencia). Solo esos IDs se consultan en el Admin: nunca el prefijo
   `menu_banner_` completo ni otras categorias (Food, Gifts, New, Promotions...).
2. Inventario de solo lectura por `menu_banner_[ID]` exacto y resolucion por Category
   ID y vista (habilitado, alcance por vistas que pisa All Store Views, huecos,
   NOT_FOUND), segun la skill de Magento. La familia sale del Category ID y del
   identifier, nunca del titulo. El nombre jerarquico del grid se cruza con
   `storesDB/stores.db` (solo lectura); el Store ID exacto de cada vista lo da el
   propio bloque al abrirlo (ver la skill de Magento). Una vista sin tienda en la BD o
   sin home accesible (p. ej. Verona y Naples no estan en la BD del DIV9) queda
   «sin mapear/no verificada», nunca con URL inventada.
3. Cobertura por bloque (preflight y capturas segun el contrato de arriba):
   - Bloque All Store Views: una tienda de referencia mas 1-2 de consistencia.
   - Bloque con alcance por vistas: una tienda de referencia por bloque mas 1-2 de
     consistencia si cubre varias tiendas; elegir tiendas distintas en idioma,
     terminal o host.
   - Cada bloque habilitado del inventario queda cubierto por una tienda con home
     accesible, o `NO_VERIFICADO` con motivo. Mismo identifier con varios bloques
     (idioma, vistas): uno por bloque. No se extrapola entre bloques.
4. De cada home capturada se lee la region de la categoria (las dos regiones
   `.banner-blocks`, banners, ranks, tags Topsort) y se compara con la estructura del
   bloque (Row/HTML Code, HTML ya Topsort u oculto). Si la tienda de consistencia
   difiere de la referencia (banners, CTA, imagenes, textos o links, normalizando el
   Store ID), no se extrapola: se visitan mas tiendas del bloque hasta explicarlo y, si
   no se explica, el bloque es `CONFLICT` (sin HTML ni TO IMPLEMENT). Una home donde la
   categoria no existe en el navbar (p. ej. Casablanca T2 Arrivals EN, sin Accessories)
   no cuenta como cobertura de ese bloque y se anota.
5. Un bloque cubre TODAS sus vistas y su HTML es unico: lo que se guarda llega a todas.
   El reporte lista las vistas cubiertas, cuales se capturaron, cuales se heredan del
   bloque por certeza de asignacion y cuales no estan verificadas; las que no estan en
   la seleccion son impacto fuera de seleccion y entran en la confirmacion del guardado.
   El numero de vistas se cuenta sobre los Store IDs del bloque, no a ojo.
6. Categoria elegible sin ningun bloque habilitado que cubra una vista: `NOT_FOUND`
   o `GAP`. Nunca se crean bloques MENUBANNER. Web y mapa contradictorios: discrepancia
   reportada, no asumida. Region vacia confirmada (sin banners, HTML Code `menu-banners`
   vacio) es un candidato valido: se crea el HTML con tres slots sin fallback.
7. Resumen de cobertura en el `report.md`: bloques del inventario/cubiertos, tiendas
   capturadas y heredadas (con su bloque), vistas no verificadas y pendientes con
   motivo. No declarar el modo B completo si algun bloque carece de tienda visitada o de
   motivo registrado. La cache de pagina de Magento puede retrasar el cambio publico:
   no se vacia desde esta skill y el reporte no afirma que la web ya lo muestre.

### Sondeo De Referencia (DIV1-6, 8, 9, 02/12/26)

Foto de solo lectura, no autoridad: las homes y el Admin mandan. Category ID por DIV
(Beauty / Liquor / Accessories): DIV1 y DIV9 92/123/240; DIV2 61/95/351; DIV3 27/91/71;
DIV4 3/26/130; DIV5 4/33/60; DIV6 84/22/122; DIV8 48/1611/1718. En los ocho DIV existe
`menu_banner_[ID]` para las tres familias (399 bloques, 381 activos, 352 ya con Topsort).
Casos vistos: ids cruzados o mal escritos, bloques con varios HTML Code (los previos
ocultos), Row con HTML Code dentro (DIV3-5, 9) o HTML Code directo (DIV1, 2, 6, 8),
`context` y `context="true"`, CSS `data-ts-no-fallback` anadido, slots fuera de contrato
(uno solo, ranks repetidos o rank 4 en DIV5 y DIV8, `description:textContent` en DIV8),
`link_block.phtml` en DIV4 y DIV6, directiva `menu_banner_additional` solo en DIV3,
bloques vacios (DIV4 Beauty, DIV3 y DIV9 Accessories), identifiers legacy sin ID
(`menu_banner_beauty`...) y variantes `-hash`, `_old`, `_disabled`, `-e` desactivadas.

### Formato Del Modo B

Carpeta unica POR DIV: `topsortGeneration/[fecha]/MENUBANNER-div[N]/` (varias DIV en
un pedido = una carpeta por DIV; el modo A mantiene `MENUBANNER-[host]`). Los
resumenes raiz del pedido apuntan a esta carpeta para MENUBANNER en modo B.

`report.md`: resumen (bloques a implementar, ya Topsort con sus defectos, conflictos,
huecos y NOT_FOUND), lista de ficheros HTML con enlaces y, por familia (Beauty, Liquor,
Accessories), UNA lista plana de bloques. Cada entrada:

`[Category ID] - [Familia] - block <id> (<alcance>) [Block link](URL) - estado - tiendas (idiomas)`

`Block link` es `[origen Admin aprobado]cms/block/edit/block_id/[ID]/`; solo es
referencia de navegacion, sin block ID confirmado no se genera. Si hay que
implementar, justo debajo va un sub-item `TO IMPLEMENT: block <id> (<alcance>)
[Block link](URL) for <tiendas> - enlace al HTML` y el CODIGO en un bloque fenced
`html` (nunca en la misma linea), o, para el repair, `TO IMPLEMENT (REPAIR ID): <id
actual> -> <id esperado>` sin HTML. Estados: `TO IMPLEMENT`, `SKIPPED_ALREADY_TOPSORT`
(con `ID_MISMATCH`, `RANK_OVER_3`, `LINK_TEMPLATE` si aplican), `CONFLICT`, `BLOCKED`,
`NOT_FOUND`, `GAP`. El inventario completo del navbar por home sigue registrandose en
un apendice (nombre, Category ID y estado; fuera de alcance como
`SIN_CAMBIOS_FUERA_DE_ALCANCE`), sin HTML.

````markdown
- [240] - Accessories - block 2499 (Ibiza, scoped) [Block link](https://div1.shopdutyfree.com/adminpanel/cms/block/edit/block_id/2499/) - TO IMPLEMENT - Ibiza EN, Ibiza ES
  - TO IMPLEMENT: block 2499 (scoped) [Block link](https://div1.shopdutyfree.com/adminpanel/cms/block/edit/block_id/2499/) for Ibiza EN, Ibiza ES - Open HTML
  ```html
  <style>
  .menu-banners topsort-banner[data-ts-no-fallback] {
      display: none;
  }
  .menu-banners topsort-banner-slot[data-ts-no-fallback] {
      display: none;
  }
  </style>
  <!-- WPP Duty Free Ibiza 02/12/26 Topsort -->
  <topsort-banner context width="600" height="400" id="accessories-menu-banner-1">...</topsort-banner>
  ```
````

HTML por alcance Magento, con el comentario informativo (nombres/Store IDs/URLs,
idioma en mayusculas, `<Categoria> - Category ID:<ID>` y `Block ID:<id>`), una linea
en blanco, el `<style>` canonico y el comentario WPP pegado al banner:

| Alcance | Ruta | Contenido |
| --- | --- | --- |
| Bloque All Store Views | `all-store-views/[CATEGORIA]-[CategoryID].html` | Una cabecera con las tiendas del pedido |
| Bloque con alcance por vistas | `scoped-blocks/[CATEGORIA]-block-[BlockID]-store-[IDs]-[idiomas].html` | Tiendas e idiomas del bloque, ordenados con `_` |

Prefijos `BEAUTY`, `LIQUOR`, `ACCESSORIES`. Un fichero por bloque Magento, nunca varias
categorias en uno. El fragmento que se guarda en Magento es el `<style>` canonico, el
comentario WPP y el `<topsort-banner>` completo (el informativo no se copia). Antes de escribir se valida
que no haya colisiones de nombre y no se sobrescribe ninguna salida existente. El
modo B no cambia el contenido de los banners ni el ID Topsort `accessories-menu-banner-1`.

## Template Y Revision Propia

[CSV canonico](../assets/mega-menu-banner.csv): once columnas, siete campos;
required TRUE: headline, ctaText, mainImage, mobileImage, target; FALSE: altText,
ctaAriaLabel. Required define creatividad en Topsort, no contenido estatico.
CSV entregado no autoriza importacion. Documentacion de referencia del usuario:
https://www.npmjs.com/package/@topsort/banners (no instala ni cambia dependencias).

Check enfocado: inventario completo; decision por categoria; ID permitido y
unico; banner unico sin mirror/atributos cliente; ranks 1,2,3 y predefined;
tabla nofallback para N=0..3; estructura/bindings de siete campos; defaults,
orden y variantes conservados; widgets URL-only; MD/HTML/enlaces coherentes;
segunda conversion omite tags existentes sin doble wrapping. Mas de tres,
identidad ambigua o fuente incompleta bloquean solo el candidato afectado.
Revisar estaticamente 0/1/2/3 fallbacks, home mixta y home totalmente implementada;
no afirmar ejecucion CMS, consentimiento, subasta, mirror o SDK. En modo B comprobar
ademas: ningun rank 4+ ni mas de tres slots, un HTML por bloque Magento, ningun
bloque con HTML distinto entre sus tiendas, bloques ya Topsort sin TO IMPLEMENT
(salvo REPAIR ID pedido), `<style>` canonico presente una sola vez arriba de cada HTML y carpeta unica por DIV con enlaces coherentes.