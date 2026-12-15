# Contrato CLPBANNER

Tipo y carpeta: `CLPBANNER`. Banners superiores de Category Landing Pages (CLP):
paginas con el contenido de una categoria Magento enlazadas desde los megamenus
de la home. Dos variantes internas: imagen simple (`banner-image`) y hero con
fondo, texto y boton (`hero-banner`). HERO no es otro componente, carpeta ni
ampliacion del descubrimiento. El resto de banners complejos sigue NON_SIMPLE.
Contrato de autoria estatico, no prueba de auction/SDK. No anadir atributos,
clases, CSS ni comportamientos que no esten en la documentacion de Topsort o que
el usuario no haya indicado.

## Descubrimiento Desde La Home

Por cada home/store/idioma seleccionado:

1. Inventariar TODOS los megamenus del navbar (nombre y Category ID del wrapper,
   igual que MENUBANNER). Excluir el de Brands/Brand Boutique (Brands, Marcas,
   Boutiques, etc.): son Brand Boutiques, no CLP. Registrarlo como EXCLUIDO con su
   nombre. Si no se sabe si una entrada es de marcas: AMBIGUOUS, preguntar.
   Entradas sin megamenu (enlace directo) se tratan como seccion de un solo
   enlace, con Category ID de wrapper desconocido; nunca inventarlo.
2. Recoger SOLO los enlaces de la lista de enlaces del megamenu, con su nivel:
   1 = enlace principal, 2 = sublink, 3 = subsublink, etc., y su orden. No recoger
   enlaces de `.banner-blocks`, promos ni otros bloques. Agrupar por menu padre.
3. Normalizar cada URL (path + query, sin host ni fragmento) y deduplicar en toda la
   home: una CLP se visita y se implementa una vez. Las repeticiones se anotan
   donde aparecen como "duplicada de [ruta del primer menu]", sin segundo bloque.
   Dos URLs distintas con el mismo Category ID de breadcrumb tambien son una CLP.
4. Enlaces a otro host, no categoria (PDP, buscador, PDF, marca) o no HTTPS:
   reportar sin visitar.

Visita autorizada: abrir con un unico controlador de red solo esas URLs del
megamenu, hasta dos paginas en curso tras el preflight y con cupo global, mismo host
que la home seleccionada, HTTPS publico, validando cada redireccion. Es la unica
excepcion a "no crawl": no seguir enlaces dentro de la CLP, banners, paginacion,
filtros ni productos. Redireccion a otro host, home o pagina no categoria:
BLOCKED para esa CLP. Un fallo no elimina el resto del lote.
Aplicar [Control De Peticiones Y Recuperacion 429](../../topsort-checker/SKILL.md#control-de-peticiones-y-recuperacion-429)
a todas las llamadas y recursos internos, con la exclusion static/media del
VCL segun checker. Un 429 pausa toda la red, no solo esa CLP. Solo despues del
preflight global secuencial pueden solaparse dos paginas bajo el mismo contador
y trabajar hasta dos procesos locales sin red, segun [Procesamiento Paralelo Tras El Preflight](../../topsort-checker/SKILL.md#procesamiento-paralelo-tras-el-preflight).
Una CLP compartida se captura una sola vez; la comparacion y escritura final
esperan los resultados locales.

## Category ID

Ultimo crumb del breadcrumb, clase `category[ID]`:

```html
<li class="item category95" aria-current="page"><strong>Liquor</strong></li>
```

ID = sufijo numerico de la clase del ultimo `li` (`95`). Es el mismo en todos los
idiomas, sirve para correlacionarlos; no es Store ID. Sin breadcrumb, sin clase
`category[ID]` o ultimo crumb que no corresponde a la URL: BLOCKED para esa CLP,
sin inventar ID ni comentario WPP.

## Clasificacion Por CLP

Evaluar el primer bloque de contenido de la categoria, encima del listado de
productos/filtros. Confirmar selectores en la pagina real; no asumirlos. Contenido
bajo el listado no cuenta.

Banner simple: un unico bloque de imagen (normalmente Page Builder Image: `figure`
con imagen desktop `pagebuilder-mobile-hidden` y mobile `pagebuilder-mobile-only`)
con link opcional; sin texto, CTA, boton, caption, overlay, slider, video ni
varias imagenes.

Hero compatible: un unico banner superior con fondo desktop/mobile identificable
y region de texto/CTA que pueda mapearse a la plantilla Hero de este contrato,
conservando contenido, enlaces, estilos, Row y variantes existentes. Puede ser
una categoria padre (Beauty, Liquor, etc.), pero su nombre o nivel no demuestran
compatibilidad. Los campos dinamicos vacios no impiden usar la variante.
Sliders, videos, grids, multiples promos u otros layouts no representables sin
perdida siguen NON_SIMPLE; seleccion incierta: AMBIGUOUS; fuente insuficiente:
ERROR/BLOCKED. No convertir todos los antiguos NON_SIMPLE automaticamente.

| Estado | Evidencia | Accion |
| --- | --- | --- |
| SKIPPED_ALREADY_TOPSORT | Tags Topsort reales en el bloque superior (incluso parciales o mirror) | "Ya esta implementado", sin HTML; parcial: "Estructura incompleta; sin cambios" |
| SIMPLE_NO_TOPSORT | Banner simple sin tags Topsort | Convertir conservando imagen(es), alt y link |
| HERO_NO_TOPSORT | Hero compatible con fondo, texto/CTA y fuente suficiente, sin tags Topsort | Convertir como variante HERO dentro de CLPBANNER, con su CSS |
| NO_BANNER | Sin banner ni bloque de contenido superior | Sin HTML ni implementacion: la CLP se omite; solo se reporta "No hay banner" |
| NON_SIMPLE | Banner complejo no compatible con SIMPLE ni HERO (slider, video, grid, multiples promos u otro layout) | Reportar tipo observado; sin implementacion ni HTML |
| AMBIGUOUS | Bloque no clasificable, simple mas otro contenido, imagen sin identificar | Reportar; sin implementacion |
| ERROR/BLOCKED | Acceso, redireccion, sin Category ID, fuente insuficiente | Reportar motivo; sin implementacion |

Tags en scripts, clases o fuera del bloque superior no cuentan. Check solo: sin
HTML, ni siquiera para SIMPLE_NO_TOPSORT o HERO_NO_TOPSORT. NO_BANNER nunca genera HTML ni bloque
vacio, ni en check ni en implementacion.

Categorias de nivel 0 (enlace principal del megamenu, nivel 1 del arbol: Beauty,
Liquor, etc.): solo se reportan con su estado observado y la nota "Nivel 0: solo
reporte"; nunca se implementan ni generan HTML/bloque, aunque sean
SIMPLE_NO_TOPSORT o HERO_NO_TOPSORT, y `topsort-magento` no las guarda. No cambia
el resto de CLP ni CLPCONTENT.

Heroes de Virtual Try-On, tools y tools de belleza (p. ej. Beauty Tools, Beauty
Finders › Virtual Try-On): nunca se implementan como HERO. Se reportan con su estado
observado y la nota "Tools: solo reporte", sin HTML ni fichero en `landing-hero/`,
sin `TO IMPLEMENT (HERO)` y sin entrada en la hoja To implement del Excel; aunque
sean HERO_NO_TOPSORT. No cambia el resto de CLP.

Solo en la variante SIMPLE, el enlace es opcional: sin anchor ni `ctaLink:href` no es
incompleto por ese motivo. Si hay anchor, comprobar su binding. No informar
"falta link" por ausencia de destino, `href="#"` o implementacion vacia.
Los bindings de imagen incorrectos siguen siendo incidencias reales.

## HTML De Autoria

Esta seccion aplica solo a la variante SIMPLE, sin cambios por incorporar HERO.
Plantilla oficial de Topsort. Mantener literales `context="true"`,
`predefined="true"`, `rank="1"`, id `banner-image` y los dos bindings de imagen.
El anchor y su `data-ts-field="ctaLink:href"` solo se incluyen al conservar un
enlace original. Plantilla con enlace:

```html
<topsort-banner id="banner-image" context="true">
  <topsort-banner-slot rank="1" predefined="true">
    <a data-ts-field="ctaLink:href" href="LINK">
      <figure>
        <img
          class="pagebuilder-mobile-hidden"
          src="DESKTOP_IMAGE"
          alt="ALT"
          data-ts-field="mainImage:src, altText:alt"
        />
        <img
          class="pagebuilder-mobile-only"
          src="MOBILE_IMAGE"
          alt="ALT"
          data-ts-field="mobileImage:src, altText:alt"
        />
      </figure>
    </a>
  </topsort-banner-slot>
</topsort-banner>
```

Variables: `mainImage` (desktop), `mobileImage` (mobile), `altText`. Sustituir
`DESKTOP_IMAGE`/`MOBILE_IMAGE` siempre, para evitar problemas.

- Imagenes y alt: conservar `src` y `alt` reales. Alt vacio queda `alt=""`
  (documentacion: vacio si el banner no tiene informacion importante). Sin
  imagen mobile distinta identificable: AMBIGUOUS, reportar; no duplicar la
  desktop por iniciativa.
- Link: conservar el destino del banner original. URLs RELATIVAS (ver regla comun
  abajo). Al convertir un banner existente sin Topsort, incluir el anchor con
  `data-ts-field="ctaLink:href"` solo si el original tenia enlace. Si no lo tenia,
  no crear anchor ni binding de enlace: `figure` va directamente dentro de
  `topsort-banner-slot`, sin introducir `href="#"`. No marcarlo como defecto.
- Sin banner (NO_BANNER): no se crea implementacion vacia ni HTML para esa CLP
  (esas paginas no se implementan). El reporte solo indica "No hay banner; sin HTML".
- Sin CSS, `width`/`height` ni ningun atributo que no este en la plantilla oficial.
- Fuente live: usar URLs renderizadas, nunca inventar `{{media}}`/`{{store}}`.
  Fuente local con directivas Magento: preservarlas literalmente sin ejecutarlas.

## Hero Dentro De CLPBANNER

Plantilla suministrada por el usuario para HERO. Mantener `context="true"`,
`id="hero-banner"`, un solo slot `predefined="true"` y `rank="1"`. No usar
`banner-image`, `figure`, `ctaLink`, Swiper, CSS Trending ni width/height.
Los destinos dinamicos vacios son validos: el nodo y binding deben existir,
pero no requieren copy, URLs ficticias o placeholders. Los valores vacios del
siguiente esquema son intencionales; conservar los valores reales de la fuente
cuando existan, nunca sustituirlos por el contenido del ejemplo del usuario.

```html
<topsort-banner context="true" id="hero-banner">
    <topsort-banner-slot rank="1" predefined="true">
        <div class="brand-banner" data-ts-color="#fff" data-ts-field="color:data-ts-color">
            <img
                data-ts-field="mainImage:src, altText:alt"
                src=""
                alt=""
                class="brand-banner__background-img desktop-version"
            />
            <img
                data-ts-field="mobileImage:src, altText:alt"
                src=""
                alt=""
                class="brand-banner__background-img mobile-version"
            />
            <div class="brand-banner__text">
                <div class="brand-banner__text-inner">
                    <span data-ts-field="headline:textContent" class="brand-banner__title h4"></span>
                    <span data-ts-field="subtitle:textContent" class="brand-banner__subtitle d-none d-md-block"></span>
                    <p data-ts-field="description:textContent"></p>
                    <a data-ts-field="ctaText:textContent, target:href" class="brand-banner__btn" href=""></a>
                </div>
            </div>
        </div>
    </topsort-banner-slot>
</topsort-banner>
```

### Fuente, Row Y Campos Dinamicos

- Extraer las imagenes de fondo desktop/mobile de los atributos/estilos disponibles
  sin descargarlas, segun Captura HTML del checker. No deducir una mobile a partir
  de la desktop. Una URL intencionalmente vacia y mapeada es valida; una imagen
  que existe pero cuya URL o variante no puede identificarse es fuente insuficiente.
- Conservar headline, subtitle, descripcion, CTA, destino, alt, color real y
  cualquier texto/enlace o atributo de accesibilidad existente. Anadir los nodos
  dinamicos documentados vacios cuando falten, sin inventar contenido. No exigir
  texto estatico por required TRUE del CSV ni reportar un campo dinamico vacio
  como defecto. Distinguir siempre vacio intencional de captura incompleta.
- Mantener literalmente los bindings del esquema, incluidos `subtitle:textContent`
  y `altText:alt`; no intercambiar headline y ctaText ni target y ctaLink. Un
  binding `variable:destino` identifica la variable y la propiedad/atributo a
  actualizar; no exige rellenar ese destino con un default estatico.
- Conservar el Row de Page Builder, sus wrappers, clases, atributos y CSS
  existentes. Quitar SOLO sus imagenes de fondo desktop/mobile sustituidas por
  las imagenes del hero y reemplazar su contenido seleccionado por el hero.
  No borrar reglas completas, padding, dimensiones, colores ni estilos ajenos.
  Si no se puede aislar esa eliminacion (por ejemplo, regla externa compartida
  no disponible), pedir fuente de autoria y marcar BLOCKED; no afirmar que el
  fondo original se ha retirado ni modificar CSS global/live.
- Conservar wrappers `.container`, estilos inline, clases `brand-banner--dark`,
  `brand-banner__btn--dark`, enlaces dentro de descripcion y variantes
  loggedIn/guest o `data-bind` SOLO si ya existen en la fuente y se identifican
  sin ambiguedad. No duplicar ramas ni insertar logica de login por copiar el
  ejemplo. Varias ramas preservadas siguen dentro del unico slot rank 1.
  No aplanar HTML de la descripcion a texto: preservar sus enlaces con el
  binding documentado. La conversion estatica no garantiza su conservacion
  despues de una actualizacion runtime mediante `textContent`.
- Usar URLs renderizadas normales en capturas live, sin inventar widgets ni
  directivas Magento. Si la fuente de autoria ya contiene `{{widget ...}}`,
  `{{store ...}}` o `{{media ...}}`, preservarlas literalmente, sin ejecutarlas.
  Aplicar la regla comun de href relativos; no copiar destinos o imagenes del
  ejemplo a otras tiendas, categorias o idiomas.

### CSS Hero Obligatorio Por Bloque

Cada bloque HERO convertido lleva el siguiente `<style>` completo inmediatamente
despues de `</topsort-banner>`, en el HTML y en el codigo identico del reporte.
Conservar tambien los estilos originales indicados arriba. No aplicar este
stylesheet al banner SIMPLE ni a CLPCONTENT. Aunque un HTML por megamenu agrupe
varias CLP, cada hero mantiene su CSS para poder copiarlo de forma independiente
desde su comentario Categoria; no moverlo a un archivo global ni deduplicarlo
entre CLP. Si ya hay tags Topsort, no generar ni insertar CSS por iniciativa.

```html
<style>
    .section-banner {
        margin-left: auto;
        margin-right: auto;
        max-width: calc(100% - 4rem);
    }

    @media (max-width: 768px) {
        .section-banner {
            margin-left: -3rem;
            margin-right: -3rem;
            padding: 0 5rem !important;
            max-width: unset;
        }
    }

    .brand-banner {
        font-size: 1.6rem;
        line-height: 2.4rem;
        position: static;
        padding: 8.2rem 0;
        color: #ffffff;
    }

    .brand-banner--dark {
        color: inherit;
    }

    @media (max-width: 768px) {
        .brand-banner {
            padding: 3.5em 0;
        }
    }

    .brand-banner__title {
        font-size: 2.9rem;
        font-weight: 300;
        line-height: 4rem;
        margin: 0px 0px 2.5rem;
    }

    @media (max-width: 768px) {
        .brand-banner__title {
            font-size: 2.6rem;
            line-height: 3.8rem;
        }
    }

    @media not all and (max-width: 768px) {
        .brand-banner__text-inner {
            max-width: 37.5rem;
            padding-left: 10%;
        }
    }

    .brand-banner__btn {
        display: inline-block;
        padding: 1.2rem 3rem;
        background-color: #fff;
        font-size: 1.6rem;
        letter-spacing: 0.1rem;
    }

    .brand-banner__btn:hover {
        text-decoration: underline;
    }

    .brand-banner__btn--dark {
        background: #252525;
        color: #fff !important;
    }

    @media only screen and (max-width: 640px) {
        div.section-banner {
            margin: 0px !important;
            padding: 20% !important;
        }
    }

    @media (max-width: 768px) {
        a.brand-banner__btn {
            margin-top: 0em;
        }
    }
</style>
```

## URLs Relativas (Regla Comun)

Todo `href` generado (en CLPBANNER, TRENDING y MENUBANNER) que apunte al mismo
host de la home se entrega relativo: path + query + fragmento, empezando por `/`
(`/en/196/liquor.html`), para que un cambio de dominio no rompa los enlaces. Se
conserva el segmento `/idioma/store_id/`. Hosts distintos y directivas Magento
quedan intactos. Imagenes (`src`, `srcset`) pueden quedar absolutas. Al comparar
stores, resolver siempre contra la home: relativo y absoluto equivalentes son
iguales; diferencias de Store ID en el path siguen siendo diferencias reales.
Aplica solo a nuevas generaciones; no reescribir salidas anteriores.

## Entrega Por Store E Idioma (Modo A)

Modo A (ver [Modos De Reporte](#modos-de-reporte-a-y-b)); el modo B usa su propia
estructura por DIV. Misma estructura TRENDING: `CLPBANNER-[host]/report.md` unico en la carpeta padre y,
en `[idioma]/`, solo HTML. Los grupos equivalentes entre idiomas usan `shared/`,
tambien solo con HTML. HTML por megamenu (seccion), nunca por CLP:
`[SECCION]-store-[IDs]-[idioma].html`; `SECCION` = nombre del megamenu en
mayusculas ASCII sin acentos, espacios a guion (`LIQUOR`, `SPECIAL-OFFERS`).
En grupos multidioma, `[idioma]` enumera los codigos reales ordenados y separados
por `_`, por ejemplo `ch_en_zh`; los IDs tambien van ordenados y sin duplicados.
Colision de nombres: anadir `-[CategoryID]`. Category ID padre va en el
comentario y reporte, no en el filename. No se genera HTML para Brands.

Cada HTML: comentario informativo (miembros `NOMBRE ID:<store_id> - <URL>`,
`IDIOMA: EN`, `<Seccion> - Category ID:<ID del wrapper>`), linea en blanco y, para
cada CLP convertida en orden del menu, el comentario
`<!-- Categoria <nombre real de la categoria> -->`, inmediatamente encima del
comentario WPP, seguido del bloque sin lineas en blanco intermedias. Una linea
en blanco separa las entradas. Validar nombres para no romper comentarios.
Si se comparte entre idiomas, enumerar todos en `IDIOMA: CH, EN, ZH` y los
nombres reales distintos de la categoria en el comentario, separados por ` / `;
son metadatos, no cambios al contenido del banner.

```html
<!-- Categoria Liquor -->
<!-- WPP Cat95 Barcelona Deliver 06/11/26 Topsort -->
<topsort-banner id="banner-image" context="true">...</topsort-banner>

<!-- Categoria Whisky -->
<!-- WPP Cat97 Barcelona Deliver 06/11/26 Topsort -->
<topsort-banner id="banner-image" context="true">...</topsort-banner>
```

(Los `...` son abreviatura de este documento; la salida lleva el bloque completo.)
`Cat[ID]` es el Category ID del breadcrumb de esa CLP; el nombre general y la fecha
siguen la regla comun del implementer. Se copia a Magento desde el comentario
Categoria, incluyendo WPP y su bloque, nunca el informativo. Solo entran CLP
convertidas (SIMPLE_NO_TOPSORT o HERO_NO_TOPSORT); NO_BANNER no entra.
Indicar variante SIMPLE/HERO en el reporte. Cada bloque conserva Categoria/WPP
y su HTML de reemplazo, incluido Row cuando corresponda y CSS propio de HERO.
Los IDs de banners se validan por la pagina CLP a la que se copiara cada bloque,
no como si todo el archivo por megamenu fuera una unica pagina publicable.

`report.md`: una seccion por store/idioma (encabezado, `Idioma`, `Resumen`), la
lista de megamenus excluidos y, por cada megamenu, titulo `NOMBRE (Category ID:N)`
con enlace directo al HTML y el arbol de CLP con su nivel por indentacion
(nivel 1, 2, 3...):

```
LIQUOR (Category ID:95) - HTML
- Liquor - category95 - [Link](https://madrid.shopdutyfree.com/es/18/liquor) - SIMPLE_NO_TOPSORT
  - Whisky - category97 - [Link](https://madrid.shopdutyfree.com/es/18/liquor/whisky) - NO_BANNER
    - Scotch - category101 - [Link](https://madrid.shopdutyfree.com/es/18/liquor/whisky/scotch) - NON_SIMPLE: slider
```

Cada linea: nombre, `category[ID]`, enlace Markdown con texto `Link` y la URL
ABSOLUTA de la categoria (host de la home + path; solo en el reporte, el HTML
sigue con `href` relativos), y estado (con tipo observado para
NON_SIMPLE/AMBIGUOUS, motivo para BLOCKED, "duplicada de ..." si procede). Despues
del arbol, el codigo COMPLETO del HTML de la seccion en un bloque fenced `html`,
identico al archivo. No tablas de implementacion. Comparar tambien entre idiomas
y compartir HTML si coinciden megamenu/Category IDs, estados, orden, imagenes
desktop/mobile, alt, textos del banner, links resueltos y estructura funcional,
incluidas variante SIMPLE/HERO, color, Row/CSS y ramas loggedIn/guest si existen.
El idioma y los nombres traducidos de categoria usados solo como metadatos no
impiden agrupar; diferencias reales en alt/textos/URLs si lo impiden. No eliminar
idioma o Store ID de los destinos para forzar igualdad. Un archivo comun por
grupo, todos sus miembros en el comentario y reporte, codigo completo una sola
vez y enlaces directos desde cada store. Resumen raiz:
CLP omitidas (ya implementadas, NO_BANNER, NON_SIMPLE, AMBIGUOUS, BLOCKED) con Store ID,
Category ID y motivo. Chat: misma estructura sin archivos.

## Plantilla Vacia Para Copiar (Reporte MD)

Todo `report.md` de CLPBANNER (modo A y B) incluye UNA sola vez, al principio, con este
orden: titulo, resumen, plantilla y despues la lista de HTML/megamenus (en modo A, el
`report.md` de `CLPBANNER-[host]/`, antes de la primera seccion de store), una seccion
con el encabezado literal `## CLPBANNER copy/paste attachment - empty SIMPLE template` con una frase
(plantilla reutilizable; rellenar imagenes y alt antes de usarla; no es una
implementacion de ninguna categoria `NO_BANNER`) y UN bloque fenced `html` con
EXACTAMENTE la plantilla de abajo (corregida por el usuario: comentario
`WPP BANNER CATEGORY`, `data-ts-no-fallback` en el slot, y `figure` con
`data-content-type`, `data-appearance`, `data-element` y `data-pb-style`). Las URLs
de imagen son solo de ejemplo (no se veran): se mantienen tal cual, igual que
`alt=""`; sin anchor ni `ctaLink:href`; bindings intactos. No se repite por
megamenu, categoria ni tienda, y no se incluye en los HTML por alcance. En chat sin
archivos se ofrece igual, una sola vez. El idioma de las etiquetas sigue el del
reporte pedido. Esta plantilla (y cualquier "empty banner" pedido) usa esta forma,
no la de [HTML De Autoria](#html-de-autoria).

```html
<!-- WPP BANNER CATEGORY -->
<topsort-banner id="banner-image" context="true">
    <topsort-banner-slot rank="1" predefined="true" data-ts-no-fallback>
        <figure
            data-content-type="image"
            data-appearance="full-width"
            data-element="main"
            data-pb-style="HBQNFU8">
            <img
                class="pagebuilder-mobile-hidden"
                src="https://mediafiles.shopdutyfree.com/plpherobanners/PLP_Hero_Special_DT_Banner3.png"
                alt=""
                data-ts-field="mainImage:src, altText:alt"
            />
            <img
                class="pagebuilder-mobile-only"
                src="https://mediafiles.shopdutyfree.com/plpherobanners/PLP_Hero_Special_MB_Banner3.png"
                alt=""
                data-ts-field="mobileImage:src, altText:alt"
            />
        </figure>
    </topsort-banner-slot>
</topsort-banner>
```

## Modos De Reporte (A Y B)

CLPBANNER tiene dos modos de reporte. Antes de capturar, el agente ofrece ambos y
recomienda B; el usuario elige. Solo CLPBANNER: el resto de tipos no cambia.

- **Modo A, sin Magento (store por store).** Comportamiento de
  [Entrega Por Store E Idioma](#entrega-por-store-e-idioma-modo-a), sin cambios de
  contenido. Se usa si el usuario no quiere usar Magento o declina el inventario.
- **Modo B, con Magento (por categoria y bloque).** Preferido y mas rapido: ahorra
  llamadas y el usuario no inicia sesion: el agente ejecuta el script de inventario,
  que se autentica solo con las credenciales de `.env` sin que el agente las lea (login
  manual solo como respaldo si el script queda BLOCKED). Requiere que el usuario acepte un inventario de
  SOLO LECTURA del Admin, segun
  [Inventario De Bloques (Solo Lectura)](../../topsort-magento/SKILL.md#inventario-de-bloques-solo-lectura).
  La oferta describe ese alcance (solo metadatos de bloques `banner-category-`, sin
  abrir bloques ni guardar, paginacion a 200 que el Admin puede recordar; se puede
  pedir "B sin cambiar la paginacion") y elegir B
  tras ella ES la aceptacion explicita: no se pide una segunda confirmacion. Este es
  el texto canonico del alcance; agente y skill remiten aqui. Si el usuario ya
  nombra B en el pedido, se enuncia ese alcance en una linea informativa antes de
  abrir el Admin, sin otra confirmacion. DIV y
  entorno los declara el usuario; si faltan en el pedido, se piden en una unica
  pregunta breve, nunca se infieren. Sin eleccion de B o con inventario BLOCKED,
  ofrecer el modo A y esperar confirmacion; el inventario no autoriza guardar.

### Uso Del Mapa En La Captura (Modo B)

Con el mapa, la unidad de trabajo es la CATEGORIA/BLOQUE, no la tienda: se recogen
todas las categorias de los megamenus con el descubrimiento de este contrato y el
mapa indica que bloques hay que cambiar.

- El inventario de megamenus (solo home) se hace en TODAS las homes seleccionadas,
  para no perder categorias que existan solo en una tienda; solo las CLP se muestrean.
- Bloque All Store Views: una tienda de referencia por categoria mas una muestra
  de consistencia (1-2 tiendas). Bloque con alcance por vistas: una tienda por bloque.
- Los limites de red, el preflight y el descubrimiento acotado no cambian.
  Contradicciones entre web y mapa: discrepancia reportada, no asumida.
- Lo que no vive en bloques `banner-category-` sigue por tienda/home con su formato
  normal: MENUBANNER, TRENDING, CLPCONTENT y el HERO de landing (contenido de la
  pagina de categoria, no un bloque `banner-category-`; en modo B va por tienda).

### Cobertura Del Muestreo (Modo B)

El muestreo ahorra visitas, nunca deja paginas sin decidir. Antes de cerrar el
modo B, construir y comprobar la matriz categoria x bloque Magento (con su
alcance) x tiendas, usando la resolucion por Category ID del mapa:

1. **Toda categoria descubierta en cualquier home** tiene al menos una CLP visitada
   (en una tienda donde exista), o queda BLOCKED/pendiente con motivo. Una
   categoria que solo aparece en algunas tiendas se visita en una de ellas.
2. **Todo bloque del mapa** (All Store Views o por vistas) queda cubierto por una
   tienda de referencia; un bloque por vistas cubre solo sus vistas, y cada
   bloque distinto que pise al All Store Views en una vista cuenta como bloque
   propio con su propia visita. Mismo identifier con varios bloques: uno por bloque.
   El HERO de landing no vive en un bloque: si una CLP de referencia o de muestra
   es HERO (o hay duda de que una tienda no lo sea), cada tienda afectada se visita.
3. **Muestra de consistencia** (1-2 tiendas por bloque All Store Views): elegir
   tiendas distintas en idioma, terminal o host. Si la muestra difiere de la
   referencia (estado, imagen, texto, link o estructura), no extrapolar: visitar
   mas tiendas del bloque hasta explicar la diferencia o cubrirlas todas.
4. **Cualquier duda se resuelve pidiendo la pagina**: hueco o vista sin mapear,
   discrepancia web/mapa, NO_BANNER con bloque habilitado o al reves, AMBIGUOUS,
   identidad incierta o categoria sin Category ID fiable en una tienda/CLP aun no
   visitada. Se captura la CLP de esa tienda (con los mismos limites de red,
   preflight y descubrimiento acotado) en vez de suponer; para esa categoria/tienda
   el trabajo equivale al modo A. Esto nunca repite una URL ya capturada: una
   captura insuficiente, redireccion invalida, 403 o timeout de una CLP ya
   intentada queda ERROR/BLOCKED (las CLP no se reintentan, solo se reportan), y la
   duda se resuelve visitando OTRA tienda del mismo bloque o listandola en Review.
   Todas las visitas adicionales se limitan a las homes seleccionadas y a las CLP
   descubiertas en sus megamenus, mismo host y HTTPS; sin crawl nuevo ni destinos
   ampliados.
   **Enlace con ID desconocido:** todo enlace de megamenu (de cualquier home) cuyo
   Category ID, o URL normalizada si aun no se conoce su ID, no coincida con ninguna
   categoria ya resuelta (CLP visitada o mapa del inventario) se visita en una tienda
   donde exista, antes de cerrar el modo B. Nunca hereda estado, bloque ni ID de otra
   categoria por nombre, idioma o posicion. Si esa visita no es posible, queda
   ERROR/BLOCKED o Review con motivo, nunca "sin cambios".
5. **Sin extrapolar silenciosamente.** Una tienda no visitada solo hereda el
   estado de su bloque si el mapa la asigna con certeza a un bloque ya visitado;
   en otro caso se visita o se lista en Review como no verificada por muestreo.
6. **Resumen de cobertura** en el `report.md`: categorias descubiertas/resueltas,
   bloques del mapa/cubiertos, tiendas visitadas y heredadas (con su bloque), y
   pendientes/BLOCKED con motivo. Un bloque del mapa sin ninguna categoria
   descubierta se lista como no verificado. No declarar el modo B completo si alguna
   categoria o bloque carece de CLP visitada o de motivo registrado.

### Formato Del Modo B

Carpeta unica POR DIV: `topsortGeneration/[fecha]/CLPBANNER-div[N]/` (varias DIV en
un pedido = una carpeta por DIV; el modo A mantiene `CLPBANNER-[host]`). El resumen
raiz y el reporte raiz del pedido apuntan a esta carpeta para CLPBANNER.

`report.md`: tras el resumen y la unica
[plantilla vacia](#plantilla-vacia-para-copiar-reporte-md), la lista de ficheros HTML
(enlaces, sin duplicar el codigo al final) y, por megamenu, UNA lista plana de categorias. Cada entrada:

`[ID] - nombres en cada idioma (ruta padre) - [Link](URL) - estado(s) por tienda resumido(s)`

Si hay que implementar, se anade en una linea propia (sub-item) justo debajo de la
cabecera `TO IMPLEMENT (SIMPLE): block <id> (<alcance>) [Block link](URL) for <tiendas> - enlace al HTML`
(o `TO IMPLEMENT (HERO): landing content for <tiendas>`, sin id de bloque Magento ni
Block link) y el CODIGO del banner dentro de la propia entrada en un bloque fenced `html`, con los
comentarios `<!-- Categoria ... -->` y `<!-- WPP Cat[ID] ... -->`. Nunca en la misma
linea que la cabecera. `Block link` es la URL de edicion del bloque en el Admin
aprobado de la DIV, construida con el block ID real:
`[origen Admin aprobado]cms/block/edit/block_id/[ID]/` (por ejemplo
`https://div8.shopdutyfree.com/adminpanel/cms/block/edit/block_id/1179/`). Es solo
una referencia de navegacion: no autoriza guardar ni abrir el Admin automaticamente,
y sin block ID confirmado no se genera. Con mas de una
implementacion (varios bloques/alcances/HERO por tienda), cada una va en una linea
`Implementation i/n` con su bloque, tiendas y codigo; con una sola no hace falta.
Las tiendas solo se listan donde su estado difiere. Los huecos ("no enabled
banner-category block covers these store views") y las discrepancias van en lineas
aparte. Los fences dentro de la lista se alinean con el contenido del item para renderizar:

````markdown
- [95] - Liquor (EN) / Licores (ES) (Home) - [Link](https://madrid.shopdutyfree.com/es/18/liquor) - SIMPLE_NO_TOPSORT
  - TO IMPLEMENT (SIMPLE): block 312 (All Store Views) [Block link](https://div2.shopdutyfree.com/adminpanel/cms/block/edit/block_id/312/) for Madrid ES, Madrid EN - Open HTML
  ```html
  <!-- Categoria Liquor / Licores -->
  <!-- WPP Cat95 Madrid 06/11/26 Topsort -->
  <topsort-banner id="banner-image" context="true">...</topsort-banner>
  ```
````

Categorias a crear (modo B): las categorias `NO_BANNER` inspeccionadas en TODAS las
tiendas seleccionadas, sin ningun bloque `banner-category-` que las cubra (ni siquiera deshabilitado), se
consideran banners nuevos SIMPLE a crear de cero, uno por categoria, siempre en
All Store Views (una sola vez para todas las vistas). Siguen sin HTML ni
implementacion por categoria en el reporte: la plantilla unica de
[Plantilla Vacia Para Copiar](#plantilla-vacia-para-copiar-reporte-md) es el contenido
que se usa. Esas categorias son tareas manuales salvo que, tras guardar en los bloques
existentes, el usuario confirme la pregunta de
[Creacion De Bloques Nuevos](../../topsort-magento/SKILL.md#creacion-de-bloques-nuevos-clpbanner-simple),
que las crea con topsort-magento. Un bloque existente que no se ve (deshabilitado,
hueco de vistas) no entra: se reporta. Las categorias de nivel 0 (enlace principal
del megamenu: Beauty, Liquor...) NUNCA entran en esta lista ni en To create, aunque
sean `NO_BANNER` sin bloque: se reportan como "Nivel 0: solo reporte" y no se crea
ningun bloque para ellas. Una categoria `NO_BANNER` solo en
algunas tiendas, o `BLOCKED`/`NON_SIMPLE`/`AMBIGUOUS`, no entra en esa lista: va a
Review. El resumen del `report.md` indica cuantas categorias se recomienda crear.

Carpetas de HTML segun el alcance Magento, con la misma cabecera informativa, los
comentarios Categoria/WPP, el CSS HERO por bloque y los `href` relativos vigentes:

| Alcance | Ruta | Contenido |
| --- | --- | --- |
| Bloques All Store Views | `all-store-views/[SECCION]-[CategoryID del megamenu].html` | Una cabecera con las tiendas del pedido |
| Bloques con alcance por vistas | `scoped-blocks/[SECCION]-store-[IDs]-[idiomas].html` | Tiendas e idiomas del bloque, ordenados con `_` |
| HERO (contenido de landing) | `landing-hero/[SECCION]-[host]-store-[ID]-[idioma].html` | Un fichero por tienda, con el host en el nombre |

En modo B el HTML de un HERO va siempre en `landing-hero/` por tienda, porque es
contenido de la pagina de categoria; no cambia su estado `HERO_NO_TOPSORT` ni su
clasificacion. Un hero que viviera dentro de un bloque `banner-category-` queda
fuera de este formato: se reporta sin HTML (AMBIGUOUS) hasta tener su fuente de
autoria. Los ficheros de `landing-hero/` no son destino de guardado con
[topsort-magento](../../topsort-magento/SKILL.md) sin un mapping explicito del
usuario. Los nombres de `all-store-views/` siguen la misma
regla de colision que el modo A (`[SECCION]-[CategoryID del megamenu].html`); antes de
escribir se valida que no haya colisiones de nombre y no se sobrescribe ninguna salida
existente.

### Excel De Checklist (Opcional)

Con entrega MD de CLPBANNER se ofrece por defecto, y el usuario puede declinarlo; aceptarlo
(o pedir el Excel) es la peticion expresa del script local y del fichero fuera del paquete
MD + HTML, y no autoriza guardar nada en Magento:
`CLPBANNER-[div|host]-checklist.xlsx` en la raiz de la ejecucion
(`topsortGeneration/[fecha]/`, junto al `report.md` raiz), con checkboxes nativos. Es un
anadido OPCIONAL que no altera el comportamiento del modo A (si se genera en modo A:
filas por tienda x categoria y las pestanas Summary, To implement y Review: To create
se omite en modo A, que no usa el inventario Magento). Orden
OBLIGATORIO de pestanas: 1 Summary, 2 To implement, 3 To create (solo modo B), 4 Review; en
`xlsxwriter` el orden es el de creacion de las hojas, asi que se crean en ese orden
(Summary primero, rellenandola al final) y se verifica `sheetnames`. Las
categorias se muestran como `[ID] - [Nombre]` en una sola columna, nunca separadas en
ID y nombre. Codigo de colores unico en todo el libro: implemented verde (`#E2F0D9`/
`#70AD47`), created azul (`#DDEBF7`/`#4472C4`), pending amarillo (`#FFF2CC`/`#FFC000`),
tambien en celdas con formato condicional y en el grafico.

- **Summary:** UNA sola tabla global (una fila `CLPBANNER`, no una fila por tipo ni por
  workstream) con `To implement`, `Implemented`, `Created`, `Pending` y `Progress`.
  `To implement` es el total de tareas del libro (filas de la pestana To implement + filas de
  To create); el nombre se mantiene a proposito, es la unica tabla global y no se separa por tipo;
  `Pending` = To implement - Implemented - Created; `Progress` = (Implemented +
  Created) / To implement, con `IF(total=0,0,...)`. Solo `Progress` lleva formato `0%`;
  los conteos usan formato `0`, nunca porcentaje (error visto: conteos mostrados como
  `4300%`). Los formatos de celda se asignan por columna, no se copian de la columna
  `Progress`. GRAFICO CIRCULAR/anillo con tres porciones (Implemented, Created, Pending)
  junto a la tabla, con valores en cache escritos en las formulas para que se vea
  correcto antes del primer recalculo. Debajo, "Coverage by store" (categoria x tiendas,
  done/pending por formulas ligadas a los checkboxes de To implement; pending amarillo,
  done verde) y, solo en modo B, debajo de esa, la tabla de creacion con cabeceras `Category [ID] -
  [Name]`, `Megamenu`, `Created`, en ese orden, igual que Coverage by store (una fila
  por categoria de To create, sin Type, sin columna por tienda; `created` azul /
  `pending` amarillo ligados al checkbox de To create). En la pestana To create el
  orden sigue siendo `Megamenu`, `Category [ID] - [Name]`, `Created`.
  Inmovilizar (freeze panes) SOLO las filas 1 y 2 de Summary (titulo y subtitulo,
  `freeze_panes(2, 0)`); no inmovilizar la cabecera de la tabla `Component` ni el
  titulo del grafico, que deben desplazarse con la hoja.
- **To implement:** una fila por implementacion. Modo B: por bloque, con Megamenu,
  Category, tipo, bloque Magento, columna `Block link` justo despues (celda con el
  texto `LINK` y la URL de edicion del bloque; `n/a` en HERO), alcance, tiendas
  cubiertas, enlace al HTML, checkbox Implemented y Notes. Modo A: por tienda x categoria.
- **To create (modo B):** banners SIMPLE a crear de cero, una fila por categoria de
  [Categorias a crear](#formato-del-modo-b). Arriba, la linea literal `Recommended: create in
  All Store Views`, seguida de una frase en el idioma del reporte. Columnas EXACTAS: `Megamenu`,
  `Category [ID] - [Name]` y `Created` (checkbox nativo). Sin bloque Magento, `Block
  link`, tiendas cubiertas, tipo (siempre SIMPLE) ni HTML, porque el bloque no existe.
- **Review:** ambiguas, no simples, timeouts y huecos, sin checkbox.

Checkboxes: se escriben con `Worksheet.insert_checkbox` de `xlsxwriter` (propiedad de
celda nativa, requiere version que lo soporte). El libro se genera COMPLETO con
`xlsxwriter` en cada ejecucion; nunca guardar un `.xlsx` con `openpyxl` (solo se permite abrirlo en solo lectura), porque
lo reescribe y los checkboxes nativos pasan a mostrarse como `FALSE`/`TRUE`. Para conservar
el estado marcado al regenerar, leer el libro antiguo en solo lectura y reescribir
cada checkbox con su booleano. Las rutas relativas a HTML se escriben con prefijo
`external:` y `/` como separador. Tras generar, verificar con `openpyxl` en solo
lectura (nunca guardar): orden de pestanas, conteos y formatos numericos/porcentaje de
la tabla global, valores del grafico, cabeceras exactas de To create y la presencia de
`xl/featurePropertyBag/featurePropertyBag.xml` con `Checkbox`.

`xlsxwriter` queda fijado en `requirements.txt` del repo y, si ya esta instalado en el
entorno del proyecto (`.venv`), se usa directamente con un script local desechable.
Si falta, no instalarlo sin permiso expreso del usuario, por pedido, tras mostrarle la
version fija y la ruta del entorno; sin permiso, omitir el Excel e informarlo. No anadir
otras dependencias. Neutralizacion de datos no confiables (titulos,
identifiers, nombres de vista, textos y URLs leidos del Admin o de la web): todo
valor procedente del Admin o de la web se escribe con escritura explicita de cadena
(`write_string`, nunca como formula) y, si empieza por `=`, `+`, `-`, `@`, tabulador o
retorno de carro, se prefija con comilla simple. Las formulas legitimas quedan solo
en celdas generadas por el script, los enlaces a HTML son solo rutas locales
relativas y el unico enlace externo permitido es el `Block link`, construido solo
con el origen Admin aprobado y el block ID numerico. En comentarios HTML
y reportes se escapa `-->` y el Markdown de esos valores. El Excel no autoriza guardar
en Magento ni publicar. Los IDs de bloque y URLs de edicion del Admin que contiene son los
mismos del `report.md` de modo B: elegir B ya incluye ese mapa en el paquete de salida (bajo
`topsortGeneration/`, fuera de git).

## Template Y Revision Propia

[CSV SIMPLE](../assets/clp-banner.csv): once columnas, tres campos; required TRUE:
mainImage, mobileImage; FALSE: altText. El `ctaLink:href` de la plantilla es un
binding del anchor y no figura en el CSV; no anadirlo sin confirmacion del usuario.
CSV entregado no autoriza importacion.

[CSV HERO](../assets/hero-banner.csv): conservar el adjunto del usuario sin
anadir ni renombrar campos; once columnas, ocho variables. TRUE: headline,
mainImage, mobileImage, description, ctaText, target. FALSE: ctaAriaLabel, color.
El HTML suministrado tiene bindings subtitle y altText que no figuran en este
CSV, y no tiene mapping de ctaAriaLabel. Conservar ambos contratos tal cual,
sin inventar fields ni anadir `ctaAriaLabel:aria-label`; no presentar el CSV
como esquema exhaustivo de los bindings ni exigir defaults CMS. Una importacion
o ajuste del template creativo requiere resolver esa discrepancia con el usuario.
No usar el CSV SIMPLE para validar HERO ni viceversa.

Check comun enfocado: megamenu de Brands excluido; links solo de listas de megamenu;
sin URLs/Category IDs repetidos; estado por CLP segun tabla; ID unico por pagina;
NO_BANNER y NON_SIMPLE sin HTML; heroes compatibles no omitidos solo por contener
texto/CTA; fuentes insuficientes bloqueadas y tags previos omitidos sin reparacion.

Check SIMPLE: dos bindings de imagen y atributos literales de las nuevas salidas; anchor y
`ctaLink:href` solo si habia enlace original; `figure`
directamente en el slot para banners originales sin enlace; `src` sustituidos;
sin HTML para CLP NO_BANNER; links relativos y opcionales en fuentes existentes;
comentario Categoria inmediatamente antes de WPP `Cat[ID]`, con nombre real e
ID del breadcrumb; equivalencia entre stores/idiomas y metadatos de todos sus
miembros; arbol y niveles correctos; codigo del reporte igual al HTML;
segunda conversion omite CLP con tags. No afirmar ejecucion CMS, subasta o SDK.

Check HERO: `hero-banner`, context true, un slot predefined rank 1; mappings
de color, ambas imagenes/alt, headline, subtitle, description y CTA/target
exactos; nodos dinamicos vacios validos, sin placeholders inventados; contenido,
URLs, color, accesibilidad, Magento, Row, estilos y ramas existentes conservados,
salvo las imagenes de fondo del Row sustituidas de forma acotada; stylesheet
completo una vez por hero tras su cierre. No doble wrapping ni nuevos bloques
ausentes; segunda conversion SKIPPED_ALREADY_TOPSORT. Comprobar variante y
CSS en comparacion/agrupacion, metadatos Categoria/WPP y codigo del reporte
identico al HTML. Sin fuente de autoria suficiente, no afirmar fidelidad CMS
ni validar carga de imagenes, login, SDK o actualizacion dinamica.
