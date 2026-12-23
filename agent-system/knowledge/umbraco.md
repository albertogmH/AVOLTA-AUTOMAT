# Conocimiento del agente `umbraco`

Memoria tecnica del agente [umbraco](../../.github/agents/umbraco.agent.md), que amplia la base exportada en [umbraco/](umbraco/00-INDICE.md). Lo lee al
empezar cada tarea y lo amplia al terminar. Son **pistas verificables**, no verdades:
si la UI contradice una entrada, manda la UI y se corrige la entrada.

Nunca guardar aqui: credenciales, cookies, tokens, URLs con clave de sesion, datos
personales ni contenido de clientes.

Formato de entrada: `- [AAAA-MM-DD · entorno/ambito · confianza alta|media] Hecho. Como: ...`
Una entrada por aprendizaje, sin duplicados (actualizar la existente). Confianza `media` =
visto una vez; `alta` = confirmado en 2+ tareas.

## Sesion y navegador integrado

- [semilla · todos · media] Login manual del usuario en la pestana del navegador integrado; las
  pestanas comparten sesion. Verificar con el backoffice al reanudar.
- [semilla · todos · media] `runPlaywrightCode`: sin variables persistentes, `page.waitForTimeout` en
  lugar de `setTimeout`, `waitForLoadState('load')` antes de `page.evaluate`.

- [2026-12-17 · UAT · media] Login automatico de Umbraco ID con `utils/umbraco_host_bridge.py`: el CSP de
  `identity.umbraco.com` bloquea `fetch` a 127.0.0.1, asi que una pestana auxiliar
  (`page.context().newPage()`) navega a `/login-cred?t=TOKEN` y rellena `#email`/`#password`/`#next` en
  la misma llamada. El primer `runPlaywrightCode` suele dar timeout de `connectOverCDP`: reintentar con
  `timeoutMs` 45000-60000. `detach` fallo (sin `dotenv`): lanzar el puente adjunto.
- [2026-12-17 · UAT · media] `entityResource.search('texto','Document')` desde `angular.element(document.body).injector()`
  localiza nodos por nombre; el endpoint REST `entity/search` por `fetch` devuelve 417. JIRA: `fetch('/rest/api/3/issue/KEY?...')`
  desde la pestana de JIRA devuelve descripcion, comentarios y adjuntos con la sesion del usuario.

- [2026-12-17 · JIRA · media] La tabla de IDs de la descripcion es `STAGE | PROD` (fila 1 IDs, fila 2 enlaces de edicion de Umbraco); el ID del
  benefit se lee de ahi (ADF, nodo `table`). Mi primera extraccion de texto plano no la mostro: leer el ADF (`/rest/api/3/issue/KEY?fields=description`).
  Comentarios habituales: ingles, una linea, a Ariana Valecillos Estevez; el agente los redacta y los publica el usuario.
  Buscar tickets WPP: `/rest/api/3/search/jql?jql=...&fields=...` (el `/search` clasico ya no se usa).

## Benefits

- [2026-12-17 · UAT · media] DCR-30140 (Bvlgari GWP Turkey, id 59142, `benefitt`): 15 idiomas publicados traian de origen (publicacion del 16-12, no del agente)
  `lbImagesBenefit` = "Versace App Page (1)" (44878) **y** `logoImage` = "Versace Logo FINAL" (47034): benefit clonado de otra marca.
  Revisar y vaciar **ambos** campos en todos los idiomas menos en-US al crear o cambiar un benefit.

- [2026-12-17 · UAT · media] Cambiar la imagen de un benefit por feedback: quitar la actual en el selector, soltar el fichero
  descargado de JIRA sobre `div.dropzone` (drop sintetico con `DataTransfer`), *Save and publish* solo en-US y vaciar
  `lbImagesBenefit` en los idiomas con imagen propia. Ver skill `umbraco-tecnico`, "Subir imagenes". Regla del usuario:
  un campo vacio en otro idioma usa el de en-US; si todos los demas tienen imagen, o se sube en todos o se borra en todos menos en-US.
  `PostAddFile` da 404 y `mediaResource.save` con `fileManager` falla; el drop sintetico funciona.

- [2026-12-17 · PROD · media] Benefit_Global creado por JS directamente en PROD (clon de "Festive Gifts North America", 27660, padre 5601):
  `cr.getScaffold(5601,'benefit_Global')`, rellenar `v.tabs` de cada cultura (invariantes solo en la variante en-US: `benefitName`,
  `lbTypeBenefit`, `lbCategoryBenefit`, `tiers`, `isExclusiveToTier`, `show`, `lbUrlBenefitContent`; por idioma `title`, `subTitle`,
  `lbTitleBenifitContent`, `lbBodyBenefitContent` en `<p>`, `lbCtaText`, `expiry_date` Madrid), `v.name`, `v.save=v.publish=true`, y
  `cr.publish(scaffold, true, [])` → id 27843. Hacerlo en dos llamadas conservando `window.__scaffold` sin navegar. Imagen y logo solo en en-US.

- [2026-12-17 · UAT · media] Benefit local creado entero por JS en stage (DCR-30173, id 59153, China, padre 8638): `cr.getScaffold(8638,'benefitt')`, rellenar
  invariantes solo en en-US y textos en las 16 culturas, `v.save=v.publish=true`, `cr.publish(sc,true,[])`. `v.expireDate` por JS **no se guarda** (queda null):
  el Unpublish se pone por UI (*More publishing options → Schedule*), por variante, 16 veces. Imágenes: drop sintético sobre `div.dropzone` y *Save and publish* solo en-US.
  Datepicker (flatpickr): clic en "Set date" con `b.click()` por `evaluate` (con Playwright lo tapa `ng-transclude`), mes con `.flatpickr-next-month`, día con
  `span[aria-label="March 31, 2027"]`; la hora se confirma con `fill('23')`+Tab y los minutos con `type('30')`+Enter, y hay que repetir los minutos una segunda vez
  (la primera vuelve a :42). El diálogo guarda la hora en Madrid y la convierte a UTC (23:30 CEST → 21:30 UTC). Excel de benefits (13 MB): leído sin descargar, con
  `fetch` desde JIRA + `DecompressionStream('deflate-raw')` sobre el zip y `sharedStrings.xml`; hojas `Cover`, `Reward Content` (G7 nombre, G9 local/global, G11 país,
  G15 ubicación, G17 categoría, G19-29 tiers, G32 publish, G34 start, G36 unpublish, G42-46 textos) y `-`. Fechas = serial de Excel.
- [2026-12-17 · mac · media] `utils/umbraco_host_bridge.py` falla en shell async con "No module named dotenv" aunque `.venv` lo tenga; lanzarlo en
  sync como `(.venv/bin/python utils/umbraco_host_bridge.py > /tmp/bridge.out 2>&1 &)`, leer `/tmp/bridge.out` y `kill` del PID al terminar.

- [2026-12-18 · UAT+PROD · media] Cambio de copy de un benefit ya en PROD **sin publicar en PROD** (DCR-30198, Singleton UK, stage 55022 / PROD 25183, `benefitt`):
  en stage se edita por JS y `cr.publish`; en PROD se editan los mismos campos con `v.save=true`, `v.publish=false` → queda `PublishedPendingChanges`
  (la app sigue viendo lo publicado). No usar Transfer now en ese caso (publica). Campos de la ficha: `lbTitleBenefit` (tarjeta) y `lbTitleBenifitContent`
  (detalle) = Title; `lbSubtitleBenefit` = texto encima del código ("Member special"); `promocode` = código; `lbCtaText` = botón. El RTE guarda `{markup, blocks}`:
  cambiar solo `markup`. Mantener el `<p><a ...>` de T&C de cada cultura (en otros idiomas la URL lleva `?1`).
- [2026-12-18 · UAT+PROD · media] **Unpublish por JS funciona con `cr.saveSchedule(c, false, [], false)`** (no con `publish`/`save`): `v.expireDate='AAAA-MM-DD HH:mm:00'` en
  UTC (23:30 Madrid en verano = 21:30), `v.save=true`, `v.publish=false` en cada variante. En stage no despublica (sigue `Published`); en PROD guarda a la vez los
  cambios pendientes sin publicarlos. Releer `releaseDate`/`expireDate` con `getById`.
- [2026-12-18 · UAT · media] Login automatico: si el boton "Sign in with Umbraco ID" no navega (pestana tras sesion caducada), hacer `page.goto('.../umbraco')`
  completo y volver a pulsarlo; despues `#email`/`#password`/`#next` con el puente. La pestana de PROD caducada queda en `identity.umbraco.com` y se rellena igual.

## Capturas de la app beta

- [2026-12-17 · iOS · alta] iPhone Mirroring **no esta disponible en la UE** (Apple Support, actualizado 14-12-26; el Mac del usuario lo rechaza con "no disponible en este pais o region"). No volver a proponerlo. La beta de iPhone es TestFlight y lee stage/UAT, y no se puede ejecutar en simulador. Capturas necesarias: listado de benefits y el detalle (varias capturas, no larga). Alternativas pendientes de decidir: build de simulador/Android apuntando a UAT con cuenta de pruebas (pedir a IT), Appium/XCUITest con iPhone real por USB, o capturas manuales del usuario.

- [2026-12-18 · UAT→PROD · media] Pasar un benefit a PROD (DCR-30140, stage 59142 → PROD 27852, mismo UDI): (1) corregir en stage y publicar; (2) menu
  *More publishing options* → *Transfer now* (clic real con selector `text="Transfer now" >> visible=true`; con `innerText` el clic no abre), dejar los
  idiomas marcados por defecto, esperar ~10 s a "Transfer complete"; (3) PROD ya tiene sesion por SSO de Umbraco ID (misma ventana); leer el ID nuevo
  en la actividad reciente o por UDI; (4) transferir deja los 16 idiomas **publicados** → `contentResource.unpublish(id, [culturas])` funciona
  (quedan en Draft); (5) *Schedule...*: marcar cada idioma (checkbox `getByRole('checkbox',{name:/^Idioma Unpublished/})`), pulsar el boton **visible**
  `Set date` (el primero del DOM puede estar oculto) y fijar la fecha con la API de flatpickr (`el._flatpickr.setDate('2026-12-30 00:30', true, 'Y-m-d H:i')`);
  el Unpublish ya viene relleno desde stage. La UI usa hora de Madrid y guarda UTC (00:30 Madrid → 23:30 UTC del dia anterior en invierno).
  (6) Tabla JIRA: `PUT /rest/api/3/issue/KEY` con `fields.description` ADF y `X-Atlassian-Token: no-check` da 204.
  Regla del usuario: las horas siempre :30 (la cache se limpia a las :00 de las 12). Si el comentario de la marca y el ticket difieren en una fecha, manda el comentario mas reciente.

- [2026-12-18 · UAT→PROD · media] Actualizar en PROD un benefit que ya existe (DCR-30067, Miles & Smiles, Benefit_Global, stage 54878 → PROD 24437, mismo UDI): no se
  despublica ni programa nada (ya estaba en vivo); solo *Transfer now* con los 16 idiomas por defecto (el diálogo lista 24 culturas, las 8 sin crear no pasan nada) y se
  verifica releyendo ambos nodos con `contentResource.getById`: tras transferir, `updateDate` de PROD = el de stage y todas las props por cultura coinciden. Los IDs de
  stage/PROD venían en la descripción del ticket como texto (no tabla). En JIRA, `fetch('/rest/api/3/issue/KEY?fields=...')` pide login manual si caduca la sesión.

## Banners Home y Shop

- [2026-12-17 · PROD · media] DCR-28998 (Holiday Season 2026): el "toolkit" es el PDF *Digital Commerce Trading Toolkit* + el Excel
  *Implementation Sheet* (hoja `APP`: copies por idioma en columnas; `xx%` sin resolver, el usuario da el valor). Antes de crear
  un banner, buscar en la Home (5677) y en Shopping Banner (5645) bloques visibles con el mismo copy (`%`) en esas ubicaciones
  y **solo cambiar la imagen**. Las culturas distintas de en-US no llevan imagen ni ubicaciones (vacías = heredan de en-US):
  cambiar la imagen solo en en-US. Imagen `Holidays Product 01` ya estaba en PROD (media 26878/26879/26883, mismos bytes).
- [2026-12-17 · PROD · media] Shop banner nuevo: añadir un bloque a `shoppingBanner` en **todas** las culturas creadas (las listas son
  paralelas, 25→26) con `contentData.push` + `layout['Umbraco.BlockList'].push({contentUdi})`; en-US lleva los campos completos
  (clonar el bloque de referencia, `title` "MEMBERS EXCLUSIVE", `description` = copy, tiers, ubicaciones) y las demás solo
  `title` (traducido, copiado del bloque de referencia de esa cultura), `description` (Excel o inglés si no hay traducción: da, id, ms, no, nl, tr-TR, vi, zh) y `hidden:'0'`.
- [2026-12-17 · PROD · media] Subir media a PROD: en `#/media/media/edit/{carpeta}` hay `input[data-element="button-uploadMedia"]`;
  `page.setInputFiles(selector, rutaLocal)` en `runPlaywrightCode` sube el fichero (carpeta de banners/rewards: 8966).
- [2026-12-17 · PROD · alta] Shop banners de campañas (copy "reserve online") van en `Shopping Banner` (5645), no en `Shop R&C Disabled`
  (5634), aunque el aeropuerto tenga `hasOnlineEnabled = 0` (Kuwait, Amman, Belgrade, Zvartnots, Varna, Burgas, Sofia). Lo dijo el usuario:
  "es en shopping banner". Mi deducción por `hasOnlineEnabled` fue errónea: no cambiar de nodo sin preguntar. 5634 quedó como estaba
  (2 bloques, hide: Murcia, Reus, Ibiza).
- [2026-12-17 · PROD · media] Hay ubicaciones de países en `show` del bloque con más de un destino (bloque #62 incluye Istanbul y Sharjah): cambiar su
  imagen afecta a todas esas ubicaciones; avisar al usuario.

- [2026-12-18 · PROD · media] La sesion de PROD caduca sin aviso: `contentResource` lanza un `Object` sin detalle y `GetById` da 500 en todo. Antes de reintentar,
  recargar `/umbraco` (lleva a identity.umbraco.com), relogin con el puente y releer el bloque. Los banners de un solo idioma (p. ej. Ardbeg/Singleton UK, solo en-US)
  se localizan por `title` + `ctaActionText` y se verifican por `udi` tras publicar solo esa cultura.
- [2026-12-18 · PROD+UAT · media] "Replace banner X in {pais}" (DCR-30198, Singleton por Ardbeg en UK): el usuario confirmo reutilizar el bloque de X cambiando
  `title`, `description` **y el deeplink** (`ctaActionText` = `rewards/{id PROD}`); imagen, paises y ubicaciones se quedan. Revisar siempre a que benefit apunta el
  bloque: si se cambia el copy, cambiar tambien el deeplink. En stage, para la captura de la beta, se crea un bloque equivalente (push en `contentData` +
  `layout['Umbraco.BlockList']`, dropdowns como arrays `['4']`, `['DEEPLINK']`, `['left']`) con `rewards/{id stage}` y la imagen del benefit.
- [2026-12-18 · UAT · alta (regla del usuario)] **Banner nuevo solo en en-US = añadir un "hueco vacio" en las demas culturas** de la Home: bloque
  `callToActionBannerV2` con todos los campos vacios salvo `clickable:'0'` y `hidden:'0'` (clonar un hueco existente de esa cultura con `udi` nuevo, `push` en
  `contentData` y `layout`). Sin el hueco, las listas por idioma se desalinean. En PROD (5677) las listas estan alineadas (91 en todas; vi 87).

## Traducciones

## Avolta GO

## Publicar por JS

- [2026-12-16 · todos · media] `contentResource.publish(content, false, [])`: el tercer parametro es `files`,
  no las culturas. Las culturas se eligen con `v.save = true` y `v.publish = true` en cada variante; si
  ninguna lleva `v.save`, 404 "No variants flagged for saving". Ver `umbraco/03-snippets-js.md`, snippet 12.
