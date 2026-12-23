# Conocimiento del agente `magento`

Memoria tecnica del agente [magento](../../.github/agents/magento.agent.md). Lo lee al
empezar cada tarea y lo amplia al terminar. Son **pistas verificables**, no verdades:
si la UI contradice una entrada, manda la UI y se corrige la entrada.

Nunca guardar aqui: credenciales, valores de `.env`, cookies, tokens, URLs con clave de
sesion, HTML de bloques con datos personales ni identificadores de sesion.

Formato de entrada: `- [AAAA-MM-DD · DIV/ambito · confianza alta|media] Hecho. Como: ...`
Una entrada por aprendizaje, sin duplicados (actualizar la existente). Confianza `media` =
visto una vez; `alta` = confirmado en 2+ tareas o DIVs.

## Sesion, red y rendimiento

- [semilla · todos · alta] Un 429 se activa a 15 peticiones/10 s por IP (sin `static`/`media`).
  Con `utils/magento_session.py` el ritmo es: >=7 s entre inicios de operacion y <=10
  peticiones contadas por ventana de 10 s, compartido por todos los workers y DIVs.
- [semilla · todos · alta] `setExtraHTTPHeaders` rompe el POST del login
  (`ERR_BLOCKED_BY_CLIENT`); UA y Referer se fijan con `context.route`. `admin_session` ya lo hace.
- [semilla · todos · alta] Rutas Admin: `adminpanel` en la mayoria de DIVs; `div6` usa
  `admin_pah4i6`, `div7` y `div10` usan `admin_x1w3p0`. Ver el mapa en la skill topsort-magento.
- [semilla · todos · media] Paralelismo: solo compensa en operaciones largas (guardado con Page
  Builder, relecturas). Con operaciones <7 s un unico worker ya agota la cadencia global.
- [2026-12-16 · div5 · media] Navegador integrado: login por puente `utils/magento_host_bridge.py`
  (`/cred` desde la propia pagina, CORS al origen Admin) funciona; el fetch a `http://127.0.0.1`
  desde una pagina https no se bloquea. Todas las pestanas del navegador integrado comparten la
  sesion Admin: no hace falta login nuevo por pestana.
- [2026-12-16 · div5 · media] En el navegador integrado `page.evaluate` justo tras `goto` puede dar
  `Execution context was destroyed` (el dashboard sigue navegando): esperar `waitForLoadState('load')`.
  Terminar cada llamada en `about:blank` evita que la herramienta vuelque snapshots de ~15 KB.
- [2026-12-16 · div5 · media] `/pace` del puente desde `about:blank` funciona (Origin `null`); con 2
  paginas en paralelo las operaciones salen separadas >=7 s globalmente (medido: 21 s y 28 s).

- [2026-12-17 · div3 · media] Otro usuario con la misma cuenta Admin invalida la sesion a mitad de lote (aparece la pantalla de login
  y `select[name=store_id]` no sale): relogin con el puente (`/cred` cuenta 5 lecturas) y relanzar solo lo pendiente; mirar
  `update_time` del grid antes de repetir, porque otro puede haber editado ya ese bloque. `URLSearchParams` no existe en el contexto
  de `runPlaywrightCode` (usarlo dentro de `page.evaluate`). El puente en async fallo 3 veces con `No module named dotenv` y funciono
  al reintentar con `--idle-timeout`.

## Content > Blocks

- [semilla · todos · alta] El grid se lee sin abrir bloques via `mui/index/render`
  (namespace `cms_block_listing`); ver `magentoBlockInventory/main.py`.
- [semilla · todos · alta] Page Builder: la edicion del HTML Code es del cliente (no cuenta como
  operacion). Si Save no envia peticion y aparece «Page Builder was rendering for 5 seconds
  without releasing locks» (NOSUBMIT): no reintentar en bucle; comprobar que no existe, abrir
  sesion nueva y retomar.
- [semilla · todos · alta] Un save solo es verificado con mensaje UI de exito **y** reapertura del
  bloque con el codigo persistido identico. 502/504 o timeout al guardar = UNKNOWN: esperar ~1 min
  y comprobar en lectura antes de decidir.
- [semilla · todos · alta] Un bloque con alcance por store views PISA al All Store Views para esas
  vistas; un bloque deshabilitado no cuenta.

## Trucos por area

### Brand Boutiques y bloques por store view

- [2026-12-17 · div3 · media] Brand > bloque: grid `brandboutique_brand_index` (`filters[uri]`/`filters[name]` son LIKE; edit en
  `brandboutique/brand/edit/id/ID/store/0/`). El campo `content` del item lleva `{{block ... block_id="IDENTIFIER"}}` o el widget con
  `block_id="NUM"`; puede haber varios. Una marca puede tener homonimas `common` sin contenido (p. ej. `l-occitane` vs `l-occitane1`).
- [2026-12-21 · div1 · media] Tarea tipo «Update <Marca> Brand Boutique» (Jira con imagenes adjuntas, varias DIVs): la BB es el bloque
  CMS que referencia la marca, uno por DIV (IDs distintos por DIV). Como conseguirlo: 1) grid `brandboutique_brand_index` con
  `filters[name]=<Marca>` (o `filters[uri]`) via `mui/index/render` (Accept JSON); elegir la marca con `content` no vacio (no la
  homonima `common` vacia). 2) Del `content` sacar el `block_id` (widget `block_id="NUM"` o `{{block ... block_id="IDENT"}}`).
  3) `cms_block_listing` con `filters[block_id][from]/[to]` y despues `filters[identifier]` para ver si hay variantes por store
  view (que pisan al All Store Views). 4) En el `content` del bloque buscar los `{{media url=wysiwyg/...}}` actuales: el ticket
  suele nombrar las imagenes igual (p. ej. `Main_Banner_Desktop/Mobile` = hero, `Inspirational_Content_<X>_Desktop/Mobile` =
  bloque de contenido), asi se ubica que fila cambiar. Ej.: DIV1 Elizabeth Arden = brand 6100, bloque 1717 All Store Views.
  Ojo: en DIV2/DIV9 la BB usa `{{block block_id="IDENT"}}` y hay VARIOS bloques activos con ese identifier repartidos por store
  views (idiomas/aeropuertos): hay que actualizar todos los activos; los `_EN`/`_old` que la marca no referencia no se tocan.
  Ej. Elizabeth Arden: DIV2 = 1063, 1319, 1506, 1507, 1508 (1064 inactivo, 1509 `_EN` sin uso); DIV9 = 2288, 2310, 2311, 2583
  (2579 `_EN` sin uso). Cada variante lleva su propia copia de la imagen (`..._1.jpg`, `_2`, ...).
  OJO 2: el `content` de la marca se puede sobrescribir por store view (el grid solo da el de scope 0). En DIV1 las vistas ES usan
  otro bloque (1718 «Elizabeth Arden gold package-ES», All Store Views) que no sale del paso 2. Por eso, buscar tambien en
  `cms_block_listing` con `filters[title]=<Marca>` y `filters[identifier]=<Marca>`, y al final barrer el front de todas las vistas.
  5) Edicion (probado, ~66-72 s/bloque con pace): `cms/block/edit/block_id/ID/` > Page Builder > hero = Row `.category-herobanner`
  (modal «Edit Row», campos Background Image / Background Mobile Image) y contenido = elemento Image cuyo `img[src]` tiene el
  nombre actual (modal «Edit Image», Image / Mobile Image). Abrir edicion: marcar el `.pagebuilder-content-type`, `hover` con
  `force` y hacer `element.click()` por JS en SU `.edit-content-type` (el de `closest('.pagebuilder-content-type') === ct`); el
  click de Playwright con `force` no abre el modal. Cada campo tiene 2 `input[type=file]`: usar `nth(0)` (desktop) y `nth(2)`
  (mobile) con `setInputFiles(rutaLocal)` y esperar ~7 s; comprobar el nombre en `a[href*=wysiwyg]` del modal antes de Save.
  Si el nombre ya existe en la DIV, Magento anade `_1`, `_2`... Save del modal > `#save-button` (`noWaitAfter`) > «You saved
  the block.» > relectura del grid (`content`). El aviso «restricted elements / Invalid HTML» junto al exito no bloquea.
  6) QA: la hace el USUARIO, no el agente (no barrer el front). Entregar UNA URL por bloque/variante (p. ej. 3 idiomas con
  3 bloques = 3 URLs) con formato `https://<host>/<lang>/<store_id>/brands/<uri>?<param>`, sacando host/vista del `storesDB`
  (division es TEXT: `division in ('1','2','9')`) con una vista que solo cubra ese bloque. Confirmar entorno/DIVs/bloques antes de guardar.
- [2026-12-22 · div1-10 · media] Buscar una marca en todas las DIVs: `filters[uri]=<fragmento>` (LIKE) en `brandboutique_brand_index`
  + `cms_block_listing` con `filters[title]`/`filters[identifier]`; una llamada `runPlaywrightCode` con 5 DIVs (login por DIV + 3
  lecturas) tarda ~5 min sin 429. La BB suele ir en marcas `type=only_content` (div6/div7) o en `content` de la `common`; muchas DIVs
  tienen ademas una homonima vacia (`pat-mcgrath` vs `pat-mcgrath-labs`). `content: null` en scope 0 = sin BB global.
- [2026-12-21 · todos · media] Adjuntos de Jira a disco: el evento `download` no funciona en el navegador integrado. Como: en la pestana
  logueada de Jira, `fetch('/rest/api/3/attachment/content/ID')` > base64 devuelto por `runPlaywrightCode` (la salida grande se
  guarda en un fichero temporal) y decodificar con Python a la carpeta `files/` de la sesion (IDs en `fields=attachment`).
- [2026-12-17 · div3 · media] Bloque por identifier (`filters[identifier]`) o por ID (`filters[block_id][from]`/`[to]`): varios bloques
  comparten identifier y se reparten las store views (EN, CH, HK...). El EN por defecto es el de mas vistas. En el grid `store_id` es
  HTML (`<br/>`); un bloque «All Store Views» ya cubre vistas nuevas y no hay que editarlo.
- [2026-12-17 · div3 · media] Anadir store views a un bloque: `cms/block/edit/block_id/ID/`, `select[name="store_id"]` (multiple,
  valores = store_id): poner `option.selected=true` solo a las nuevas y `dispatchEvent(new Event('change',{bubbles:true}))` (equivale a
  Cmd+Click, no desmarca las demas); guardar con `#save-button` (`click` con `noWaitAfter`), esperar `.message-success`
  «You saved the block.»; verificar reabriendo (seleccion previa + nuevas, identifier/titulo/activo iguales). ~26 s/bloque con pace.
  Un aviso «restricted elements / Invalid HTML» junto al exito es del contenido previo y no bloquea el guardado.
- [2026-12-17 · div3 · media] Okinawa DIV3 = 20 store views, IDs 225-244: website `okinawaa` (grupo Okinawa Galleria, 225-228) y website
  `okinawa` (Naha Airport 229-232, Naha Cruise 233-236, Miyako 237-240, Shimojishima 241-244). `storesDB` aun no las contiene.
- [2026-12-17 · div3 · media] Admin Stores > All Stores: filtrar con `#storeGrid_filter_store_title` + Enter (sin filtro solo 20 filas).

### Home de Okinawa (DIV3)

- [2026-12-22 · div3 Okinawa · media] Dos homes: pagina CMS 1442 (website `okinawaa`/Galleria 225-228) usa el bloque `okinawa-home`
  (hero Le Labo); paginas 1473-1476 (website `okinawa`: Naha 229 EN, 230 JA, 231 zh-CN, 232 zh-HK, Miyako, Cruise...) usan
  `okinawa-home-new` = bloques 2114 EN, 2121 JA, 2129 CN, 2130 HK. El hero «Shop your favourites» y la card «Galleria, Naha City»
  (3 cards, `wysiwyg/a_3_.jpg` desktop+mobile) estan en esos bloques, cada uno dentro de un HTML Code (no elemento Image).
  Los bloques 2121/2129 llevan un hero HTML OCULTO de respaldo (`data-pb-style` con `display:none`, texto en ingles) antes del
  visible: editar siempre el visible (`nth(1)`). Preguntar/confirmar QUE imagen del ticket (hero vs card) antes de subirla.
- [2026-12-22 · todos · alta] Editar HTML Code en bloque con Page Builder: tras «Save» del modal hay que salir de pantalla completa
  con `page.locator('[title="Close Full Screen"]').click({force:true})` (getByRole no lo encuentra) y despues `#save-button`.
  Verificar contra el grid con ids `data-pb-style` normalizados; subir imagen por el modal «Edit Row» (Background Image) sin guardar.

### Toolkits de campana (web)

- [2026-12-22 · div9 Malta · media] Tarea «toolkit» = activar una campana global en una localizacion (web + app). Llega PDF
  (componentes por nivel Premium/Executive/Standard, pag. «Activation Levels»), Excel de implementacion (hojas Web-Home, Gifting
  CLP, Gifting Tool, Web-CLPs, Web-PLPs, Web-Top-Menu, Web-Search, APP, Carousel/PLP Assortment con SKUs y `cod_category_dcis`
  40 Beauty, 20 Liquor, 30 Food, 50 Accessories, 60 otros) y carpeta de imagenes por seccion. Nivel, localizacion y fechas van en
  la descripcion del ticket. Hoja `Web-Other` puede ser residuo de otra campana: ignorar. Como valorar: curl de la home y de
  `/gifting` (UA/Referer QA), parsear `main#maincontent` sin bloques ocultos y comparar con el Excel; probar los slugs de las PLP
  nuevas (404 = hay que crearlas). Malta = DIV9 vista 77 (`malta.shopdutyfree.com/en/77/`), solo ingles y SIN categoria
  Accessories (front: `/accessories`, `/accessories/view-all` y `catalog/category/view/id/50` = 404; las subcategorias de Gifting
  de accessories/watches existen pero vacias, «We can't find products»); DIV10 tiene ademas Emporium Malta (62, 63).
  Para saber si una PLP tiene productos en el HTML del servidor: `toolbar-number` y `product-item-link` frente al texto «can't find products».
- [2026-12-22 · div9 · media] El arbol de categorias de DIV9 es UNO para todas las tiendas (Grecia, Malta...): las PLP de un toolkit
  pueden existir ya, creadas para otra localizacion. Holiday Season 2026 = 1614 (inactiva en vista 77), hijas 1615 «Gift bigger...»
  (`love-your-holiday-travel`), 1616 Festive Gift Sets, 1617 Champagne Festival (virtuales por `sap_code`/`sku`, URL
  `/holiday-season-2026/<key>`). Gifts = 1228 (`/gifting`, bloque 2177), Accessories = 240 (desactivada en vista 77). Antes de
  crear PLP, buscar en el arbol. Como leer una categoria sin tocarla: `catalog/category/edit/id/ID/store/SV/` y en `page.evaluate`
  `require(['uiRegistry'], r => r.get('category_form.category_form_data_source').data)` (is_active, url_path, use_default,
  virtual_rule, landing_page...). El arbol: `#tree-div li > a` con «Nombre (ID: n) (count)».
- [2026-12-22 · div9 Malta · media] Mapa Malta (vista 77): home = pagina 244 (Malta); CLP Beauty/Food/Liquor = bloques 1401/1402/1403
  (landing_page en vista 77); megamenu `menu_banner_92/116/1228/123` = 1683/2408/2426/2806 (Malta); content editorial 2805; Gift
  Finder = pagina 2614. COMPARTIDOS con otras tiendas: Gifting `banner-category-1228` (2177, ~12 tiendas), promobar
  `promo-bar-block` (2012, Malta+Cairo), Popular Searches `search-page_popular-categories` EN (2787, All Store Views). Los
  carruseles `homepage-carrousel-1/2/3` de la home son huecos de Adobe Target: el contenido no esta en Magento. Las partes «Global Team / Adobe Target» del PDF no son nuestras.

### Jira (lectura de tickets)

- [2026-12-17 · todos · media] Subtareas de un ticket: en la pestana logueada de Jira (`openBrowserPage`, login lo hace el usuario),
  `fetch('/rest/api/3/issue/KEY?fields=subtasks,description')` en `page.evaluate`; la descripcion es ADF (buscar URLs en el JSON). Las
  cookies de Jira quedan en el navegador integrado; no se guardan credenciales ni cookies en el repo.

- [2026-12-22 · div9 · media] La CLP de una categoria (p. ej. Gifts 1228, Display Mode PAGE) la pinta el tema por el IDENTIFIER
  `banner-category-<catId>` resuelto por vista, NO por el campo `landing_page` («Add CMS block»): cambiar `landing_page` por vista no
  tiene efecto. Para dar contenido propio a una vista de un bloque compartido: crear bloque nuevo solo para esa vista, quitar la vista
  del compartido (cambio de asignacion: confirmacion expresa) y poner al nuevo el identifier `banner-category-<catId>` (Magento no
  deja dos bloques con el mismo identifier en la misma vista). Revertir: quitar la vista/desactivar el nuevo ANTES de devolver la
  vista al compartido. Hecho en Malta: 2930 (Malta) / 2177 (resto).
- [2026-12-22 · div9 · media] Para copiar un bloque Page Builder complejo a otro sin tocar el original: leer su `content` del grid,
  desescapar SOLO el interior de cada `<div data-content-type="html">` con regex (BeautifulSoup rompe las directivas `{{widget ...}}`
  con comillas anidadas), editar el HTML como texto y pegarlo entero en un unico HTML Code de un bloque nuevo (Row + HTML Code).

### Categorias

- [2026-12-23 · div8 Brasil pt (store 50) · media] Diagnostico DCR-30249 (solo lectura). Arbol Admin en ingles (nombres pt = por vista):
  Sauces & Soups 120, Cocoa 238 (Food>Savoury Food), Whisky 1615 > Japanese 1660 (hijo virtual `All Japanese Whiskies` 1900, nombre SIN
  traducir en store 50: es el enlace del filtro lateral), Other Whisky 1661, Digital Tools 2072 > Liquor Finder 2073 (virtuales).
  El producto de cada listado sale del `category_ids` del producto (21740 solo en 120, 15850 solo en 238). 1660 es display_mode PAGE con CLP
  = bloque `banner-category-1660` (1715 pt, carrusel ProductsList Elasticsuite por `sap_code`); 1661 PRODUCTS sin productos + banner 2058.
  2072/2073 usan bloques UNICOS en All Store Views y en ingles (1921, 1920); 1920 es un iframe a `dufry-finder-pro.bestiario.org` con
  `store_view_code` de la vista (`brasil_dufryshopping`) y `lang=pt-PT`: herramienta externa. Dropdown Club Avolta en ingles = bloque
  1284 `header-login-text-block` (All Store Views; hay 2009/2010 con el mismo identifier por vista). `runPlaywrightCode` + `uiRegistry`
  (`category_form.category_form_data_source`, `product_form...product`) lee todo sin guardar. Lanzar el puente con
  `python utils/magento_host_bridge.py` en shell async fallo con `No module named 'dotenv'` (en sync y con `-c`/runpy si funciona):
  usar `python -u -c "import sys,runpy; sys.argv=[...]; runpy.run_path(...)"`.
- [2026-12-23 · div8 Brasil · alta] Guardar un bloque CMS con Page Builder por la UI (click en Save) se queda en «Please wait...» y NO
  persiste («Page Builder was rendering for 5 seconds without releasing locks»). Solucion probada (2 guardados + 1 alta, SAVED_VERIFIED):
  en la pagina del bloque, tras esperar ~10 s a `select[name="store_id"]`, `require(['uiRegistry'], r => { const f =
  r.get('cms_block_form.cms_block_form'); f.source.set('data.store_id',[...]); f.submit(true); })`; tambien sirve en `cms/block/new/`
  con `source.set('data.title'|'identifier'|'is_active'|'store_id'|'content', ...)`. Mensaje de exito `.message-success` «You saved the
  block.» y relectura por el grid JSON (content identico). Anadir una vista a un bloque con el MISMO identifier que otro bloque All Store
  Views funciona (el de vista especifica gana al de store 0): patron del sitio, p. ej. `header-login-text-block` 1284 (EN, All) +
  2010 (PT, vistas pt) y `banner-category-2072` 1921 (EN, All) + 2193 (PT, vista 50). Opcion `Brasil Dufry Shopping` = value 50 (hay
  tambien EN/ES y otros hubs Rio/Guarulhos/Brasilia/Assembleia sin cubrir).
- [2026-12-23 · todos · media] `runPlaywrightCode` da `connectOverCDP: Timeout 30000ms` en rachas de 2-5 intentos aunque el puente y
  la pagina esten bien; la llamada fallida no ejecuta nada. Reintentar con una llamada trivial (`return page.url()`) hasta que responda y
  lanzar enseguida la rutina real. Tras reiniciar el navegador integrado se pierde la sesion Admin (login por puente otra vez).

- [2026-12-23 · div10 Emporium MX · media] PLP «Regalos por menos de X» = categoria VIRTUAL Elasticsuite (2235 `gift-under-550`, hija de
  Mexico 482; hermana 486 `gift-under-25`): la regla `price`/`category_ids`/`stock` y el nombre se editan UNA vez en All Store Views
  (`catalog/category/edit/id/ID/store/0/`); vistas 80 (website 72) y 81 FNF (website 73) heredan nombre y regla (`is_active` por vista).
  Encontrar la categoria por nombre sin tocar nada: POST `catalog/category/suggestCategories/` (`label_part`, `form_key`, `isAjax`).
  El grid `admin/url_rewrite` (UI) con filtro Request Path no devolvio filas fiables: no usarlo. Emporium da 302 a login: sin front publico.
  Editar regla (probado): `#conditions__1--N__operator` (value `<`, change), `#conditions__1--N__value` con `e.value=v` Y
  `e.setAttribute('value',v)`, borrar condicion = `a.rule-param-remove` de su `li`; `#save` con `noWaitAfter` y sondear `.message-success`.
  Verificar por uiRegistry (`virtual_rule.conditions`, `name`, `use_default.name`). Unidad: base currency USD y precios del grid en USD
  (p. ej. $30.50), aunque el titulo viejo decia MXN: la regla vieja `<= 550` era 550 USD. Ticket DCR-29543: `url_key` se dejo igual.
  Los IDs de condicion NO se renumeran en la UI pero si al releer (1--3 pasa a 1--2). La navegacion a store/81 puede dar timeout de `load`
  (10 s): usar `domcontentloaded` y esperar.

- [2026-12-23 · div1 · media] Traducir `url_key` de categorias virtuales por vista ES (DCR-23512, Hoja1 del Excel): arbol con hijos por
  POST `catalog/category/categoriesJson/` (`id`, `store`, `form_key=window.FORM_KEY`); las virtuales llevan `cls` `es-esfeature__logo`.
  Por vista: `catalog/category/edit/id/ID/store/SV/`, abrir `[data-index="search_engine_optimization"] .fieldset-wrapper-title` (los
  inputs no existen hasta abrirla), clic en `use_default[url_key]`, `fill` + `change` en `url_key` (el redirect `url_key_create_redirect`
  queda marcado: URL vieja da 301), `#save` con `noWaitAfter` y `.message-success`; relectura `uiRegistry` (`url_key`). ~27 s/tarea con
  1 pestana. Con 3 pestanas en paralelo aparecieron timeouts, 2 guardados sin persistir y un 502 del front (~10 min): maximo 2 pestanas,
  categorias en orden rotado y NO mas de ~1 guardado cada 8 s. `url_path` del Admin NO sirve para probar el front: el padre cambia por
  vista (`belleza/`, `alimentacion/`, `accesorios/` en ES); sacar los enlaces reales del HTML de la home. Gifting/bebidas ya daban 200 con
  parent en ingles; con 301 de la URL antigua a la nueva en las 25 de Madrid T401 (18). Si se pierde el `deferredResultId` el resultado se
  pierde: lotes cortos (<=25 tareas) y estado por curl de la home (enlaces nuevos vs viejos).
- [2026-12-22 · todos · alta] Bloque NUEVO `banner-category-ID`: SIEMPRE con el codigo Topsort ya puesto (`<topsort-banner
  id="banner-image" context="true"><topsort-banner-slot rank="1" predefined="true"><figure ...>`), plantilla SIMPLE; si la imagen
  es fija de ticket, sin `data-ts-no-fallback`. Pedido expreso del usuario (DCR-30012).
- [2026-12-22 · div9 · media] Crear subcategoria virtual (probado, 3 en DIV9): 1) `catalog/category/add/store/0/parent/P`: name,
  switches `is_active`/`include_in_menu` por su `label.admin__actions-switch-label` (el `label[for]` suelto da 2 coincidencias),
  SEO `url_key`, guardar (id en la URL). En el alta el campo Virtual Category esta `display:none`: no se puede. 2) Editar: la seccion
  `assign_products` viene ABIERTA (clicar el titulo la cierra); clic real en el switch de `is_virtual_category`; `conditions__1__aggregator`
  y `__new_child` (opcion `...|sap_code`) por value+change; esperar `#conditions__1--1__attribute`; operador `()` = «is one of».
  El VALOR solo persiste si se pone `e.value = v` Y `e.setAttribute('value', v)` (el componente serializa el HTML): sin eso se guarda
  vacio y la categoria virtual muestra TODO el catalogo. La condicion `sku` con chooser tambien se guardo vacia: usar solo `sap_code`.
  3) Vista: `store/77`, desmarcar `use_default[is_active]` y activar. Verificar `virtual_rule.conditions` por uiRegistry y el front
  (`toolbar-number`). Listas largas de SKU: JSON local cargado con `setInputFiles` en un input inyectado y leido con `file.text()`.
  El bloque `banner-category-ID` solo se pinta si la categoria tiene Display Mode `PRODUCTS_AND_PAGE` (Static block and products);
  con `PRODUCTS` no sale. Select `display_mode` dentro de `[data-index='display_settings'] > .fieldset-wrapper-title` (plegada).
- [2026-12-22 · div9 · media] Subir imagenes al media sin Page Builder: `POST {ADMIN}pagebuilder/contenttype/image_upload/?isAjax=true`
  (FormData `image`, `param_name=image`, `form_key=window.FORM_KEY`) desde una pagina Admin, con el fichero puesto en un input
  inyectado por `setInputFiles`; responde JSON con `file`/`url` (`wysiwyg/`). `cms/wysiwyg_images/upload` falla («Directory is not
  under storage root path») y su listado `contents` de `wysiwyg` da 504. Comprobar si una imagen ya existe: el CDN `divNprocdn`
  devuelve 200 con un placeholder de 1918 bytes si NO existe (mirar `content-length`); Magento pasa espacios a `_`.
  OJO (2026-12-22, alta): el CDN CACHEA ese placeholder ~7 dias. Si pides al CDN una imagen antes de subirla, al subirla con ese
  nombre seguira saliendo rota (1743/1918 bytes). Comprobar existencia contra el ORIGEN (`https://divN.shopdutyfree.com/media/...`)
  o, si ya se pidio al CDN, subirla con otro nombre (p. ej. sufijo `_mt`) y usar ese. En la URL de QA usar siempre un parametro
  nuevo: una URL `?x` ya pedida antes del cambio devuelve la pagina cacheada.
- [2026-12-16 · div2 · media] Renombrar/activar Include in Menu por store view: reutiliza `magentoCategoryActions/main.py`
  (`open_store_form`, `name_controls`, `category_flag_input`, `save_and_reload`) desde un script temporal con
  `admin_session`, con UN guardado por vista (nombre + menu juntos): ~25 s/vista, 1 worker, 27 vistas en ~11 min
  sin 429. Lista de vistas y estado actual: `get_storeviews` + una lectura por vista (~7 s).
- [2026-12-16 · todos · media] Si el nuevo nombre hay que ponerlo en la mayoria de vistas, es mas rapido escribirlo UNA
  vez en All Store Views (scope global): toda vista con "Use Default Value" marcado lo hereda. Solo hace falta
  override por vista en las que ya tienen nombre propio o deben quedar distintas. Include in Menu igual (`use_default`).
  Cambiar el global afecta a todas las vistas con default: confirmar alcance antes.
- [2026-12-16 · div2 · media] Revertir una vista a lo heredado: marcar `use_default[name]` y `use_default[include_in_menu]`
  y guardar (`SAVED_VERIFIED` = ambos `use_default` marcados tras recargar y nombre = el de All Store Views).
- [2026-12-16 · todos · media] Productos de una categoria por lista de codigos (SKU / SAP): ir a la categoria en
  **All Store Views** > Products in Category > Virtual Category. Si no esta en Yes, ponerlo en Yes y guardar antes de seguir.
  Crear dos condiciones dentro de la regla "If ANY": `SAP Code (sap_code) contains <lista>` y `SKU (sku) contains <lista>`,
  lista separada por comas SIN espacios. Si ya hay condiciones, NO borrarlas (solo si el usuario lo pide). Si no dan los
  codigos, pedirlos; los valores tipo `2.04E+09` del Excel/CSV estan corruptos: ignorarlos o pedirlos.
  Como (UI): `[data-index='assign_products']`, `.rule-param-new-child a` > `select[name*=new_child]` (value
  `...Interceptor|sap_code`/`|sku`) > esperar a que aparezca `conditions__1--N__attribute` > clic en el operador y
  `select_option(label="contains")` (valor interno `{}`) > clic en el valor y `fill`. Guardar con `#save`.
- [2026-12-16 · div2 · alta] En la condicion `sku` el valor tiene "chooser": con Enter la etiqueta no se actualiza y el valor
  se guarda VACIO sin error; hay que pulsar el icono `a.rule-param-apply`. La etiqueta de la regla se trunca (`...`):
  verificar con el `value` real de `#conditions__1--N__value` (y `__operator`), no con el texto visible. Un "technical problem"
  junto a "You saved the category" no implico perdida de datos (verificar igualmente).
- [2026-12-16 · div2 · media] Banner de categoria con imagenes nuevas (bloque `banner-category-ID` existente, Page Builder):
  1) abrir el bloque > Edit with Page Builder, arrastrar una Row (drag con `mouse.down/move steps/up` al borde inferior
  de `.pagebuilder-html`), abrir su Edit y subir con `set_input_files` en los `input[type=file]` de "Background Image" y
  "Background Mobile Image" (dentro de `.admin__field` con ese label); el enlace sale en `a[href]` del campo
  (`https://divNprocdn.../media/wysiwyg/<archivo>`; espacios y parentesis del nombre pasan a `_`). 2) NO guardar la Row ni el
  bloque (solo sube a la division); recargar. 3) En otra pasada, hover del HTML Code > `.edit-content-type`,
  `textarea[name=html]` = plantilla SIMPLE (comentario `WPP BANNER CATEGORY`, `data-ts-no-fallback`) con esos enlaces,
  Save del modal, `Close Full Screen` y `#save-button` (`click(no_wait_after=True)` y sondear `.message-success`).
  Verificar via grid `mui/index/render` (`content`): HTML visible decodificado identico al snippet.
- [2026-12-16 · todos · alta] Un banner de categoria que NO sale en el front aunque el HTML este renderizado: causa =
  `data-ts-no-fallback` en `topsort-banner-slot` (la plantilla vacia SIMPLE lo lleva). Con ese atributo Topsort oculta el
  slot si no sirve anuncio. Cuando el banner es una imagen fija pedida por ticket (sin campana Topsort), generar el HTML
  SIN `data-ts-no-fallback` para que se vea la imagen. Confirmado por el usuario (DIV2, bloque 1604, DCR-29943).
- [2026-12-16 · todos · alta] Cache al verificar en front: `?param` se cachea por valor; si ya pediste `?newSV`, usa otro
  (`?newSV2`...) para ver el cambio. Un bloque All Store Views se ve en todas las vistas con esa categoria.
- [2026-12-16 · todos · media] `Magento login is required` a mitad de un lote suele ser sesion invalidada (otro login con la
  misma cuenta o ejecuciones solapadas): no se escribio nada en esa vista; relanzar solo las pendientes con login nuevo y no
  solapar dos scripts.
- [2026-12-16 · div2 · media] Una categoria puede tener Include in Menu desactivado (default) en vistas ajenas al
  pais del ticket; el alcance sale del campo "Affected Countries" del ticket, no de "todas las vistas".
- [2026-12-16 · todos · media] `storesDB/stores.db` (tabla `stores`: division, store_id, store_url, country...) es la fuente de
  URLs por division. No contiene vistas antiguas/inactivas del Admin (div2: 2,7,37,38,39,40,57-60,69,70 faltan).
  Para verificar en front anade un parametro (p. ej. `?newSV`) para saltar la cache.

- [2026-12-22 · div9 · media] Megamenu: cada categoria nivel 0 pinta `menu_banner_<catId>` resuelto por vista (dos veces: `.banner-blocks
  d-md-none` movil y `d-none d-md-flex` escritorio). El menu Brands tiene su propio bloque (`brand_menu_banners`). Los elementos
  ocultos de Page Builder SI salen en el HTML del front (ocultos por CSS `[data-pb-style=ID]{display:none}`): al verificar, mirar
  visibilidad con el CSS del FRONT; la deteccion sobre el `content` del Admin falla si el oculto es un contenedor.
- [2026-12-22 · div9 Malta · media] «Popular searches» del buscador NO es Magento: lo inyecta Adobe Launch/Target (`adBoxText`, no
  esta en el HTML del servidor). Search Terms (2.4.9) no deja editar popularidad (solo query, store, redirect, display_in_terms).

### Stores > Configuration (por website)

- [2026-12-22 · div1/div2/div9 · media] Config por website: URL directa `admin/system_config/edit/section/<seccion>/website/<id>/`
  (sin secret key en URL). Comprobar el scope con `#store-change-button` (texto = nombre del website). Cada campo:
  `#<seccion>_<grupo>_<campo>` y su `..._inherit` (checkbox «Use Default»). Rutina probada: `inherit.click()` si esta marcado,
  `e.disabled=false`, `e.value=v` + eventos `input`/`change`, `#save` y relectura en navegacion nueva (~25-60 s/website).
- [2026-12-22 · todos · media] Overrides por store view sin abrir cada vista: desde la pagina Admin, `fetch('.../section/<seccion>/store/<sv>/')`
  + `DOMParser`; override = `input[name$="[inherit]"]` SIN atributo `checked` en el HTML servido (43 checkboxes en Sparsh); 1 pace por fetch.
- [2026-12-22 · todos · media] Guardar config: `page.click('#save')` sin `noWaitAfter` cuelga (Timeout 10000 «waiting for scheduled
  navigations») aunque el guardado se haga y se pierde el toast; usar `{noWaitAfter:true}` y sondear `.message-success`
  («You saved the configuration.»). Igual con `button.action-login` del login (el login si entra; seguir desde el dashboard).
- [2026-12-22 · todos · media] Campos `obscure/encrypted` (Client ID, Secret Key, Event Key de Sparsh) devuelven el valor real en
  `input.value` del Admin: se puede comparar en la propia pagina (`match` booleano + longitud) sin volcarlo al chat.
- [2026-12-22 · todos · media] Sparsh Abandoned Cart (`section/sparsh_abandoned_cart`): solo 4 grupos (customers, guests, additional,
  salesforce_api); NO hay interruptor general «Enable extension»: se activa con `enabled_1..3` (customers/guests, scope website/store),
  `send_after_N` en minutos (1440=24h, 2880=48h, 4320=72h; el valor por defecto de `_2/_3` es el mismo) y `additional.email_method`
  (1 Magento Email, 2 Salesforce Email). Cada DIV es una instancia Magento distinta: login y cache por DIV (3 flush).
- [2026-12-22 · todos · media] Cache Management: `admin/cache/`, boton «Flush Magento Cache» (`getByRole`, sin confirmacion) > toast
  «The Magento cache storage has been flushed.» y 0 tipos Invalidated. Cron NO visible en el Admin; solo indicio: aviso de sistema
  «One or more indexers are invalid. Make sure your Magento cron job is running.» (aparecia en div9, no en div1/div2).

## Errores conocidos y solucion

_(sintoma -> causa -> solucion)_

- [2026-12-22 · div9 · media] «Please remove invalid characters: 🎁» al editar HTML Code de pagina/bloque CMS -> el contenido CMS no
  admite emojis (los nombres de categoria si) -> usar la entidad HTML (`&#127873;` para 🎁), se ve igual en el front.
- [2026-12-22 · div9 · media] Editar una pagina CMS grande (home 244, 23 HTML Code) en varias llamadas `runPlaywrightCode` sin
  guardar entre medias funciona: el estado del editor persiste en la pestana. Rutina por elemento: localizar el
  `.pagebuilder-content-type.pagebuilder-html` por `innerText`, hover y click por JS en su `.duplicate-structural`, luego
  `.hide-show-content-type` del ORIGINAL y `.edit-content-type` de la copia (el boton cuyo `closest('.pagebuilder-content-type')`
  es ese elemento). Oculto = `closest('.pagebuilder-content-type-hidden')`. Para ocultar un layout entero, ocultar el
  `.pagebuilder-column-group` (si no quedan columnas vacias). Guardar con `#save-button` y verificar releyendo el grid.
- [2026-12-21 · todos · media] `No module named dotenv` al arrancar `utils/magento_host_bridge.py` en async aunque `.venv` lo tiene
  -> intermitente del arranque -> relanzar con `cd "<repo>" && exec .venv/bin/python utils/magento_host_bridge.py ...` (funciono al 3er intento).
- [2026-12-21 · todos · media] `page.goto: Timeout 10000ms` en una pestana nueva del navegador integrado -> el timeout por defecto es 10 s
  y el Admin tarda mas -> `page.setDefaultNavigationTimeout(60000)` al inicio de cada llamada.
- [2026-12-22 · todos · media] `browserType.connectOverCDP: Timeout 30000ms` intermitente en el navegador integrado (a menudo una de
  cada dos llamadas, incluso tras reiniciarlo) -> conexion CDP inestable, la llamada no llega a ejecutarse -> esperar ~25 s,
  probar con `return page.url()` y relanzar la rutina; no hace falta relogin (la sesion Admin se mantiene).

## Entrega

- [2026-12-21 · todos · alta] Al terminar cambios de contenido en Magento, pasar al usuario UNA URL del front por bloque/variante
  afectada (no todas las vistas) con un parametro anti-cache (p. ej. `?dcr30211`). El QA lo hace el usuario; el agente no barre
  el front. Pedido expresamente por el usuario.

## Tiempos de referencia

_(operacion · DIV · duracion media por item · workers usados · resultado)_

- Cambio de 4 imagenes (hero Row + elemento Image) en bloque BB con Page Builder · div1/div2/div9 · 63-72 s/bloque · 1 worker
  (paralelo 2 pestanas posible) · 11 bloques SAVED_VERIFIED sin 429.
- Config Sparsh Abandoned Cart por website (login + before + overrides + guardado + relectura) · div1/div2/div9 · ~2-3 min/website
  incluyendo login y lectura de store views · 1 worker · 3 websites SAVED_VERIFIED sin 429.
