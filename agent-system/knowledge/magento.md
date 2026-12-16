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

### Categorias

- [2026-12-16 · div2 · media] Renombrar/activar Include in Menu por store view: reutiliza `magentoCategoryActions/main.py`
  (`open_store_form`, `name_controls`, `category_flag_input`, `save_and_reload`) desde un script temporal con
  `admin_session`, con UN guardado por vista (nombre + menu juntos): ~25 s/vista, 1 worker, 27 vistas en ~11 min
  sin 429. Lista de vistas y estado actual: `get_storeviews` + una lectura por vista (~7 s).
- [2026-12-16 · todos · media] Si el nuevo nombre hay que ponerlo en la mayoria de vistas, es mas rapido escribirlo UNA
  vez en All Store Views (scope global): toda vista con "Use Default Value" marcado lo hereda. Solo hace falta
  override por vista en las que ya tienen nombre propio o deben quedar distintas. Include in Menu igual (`use_default`).
  Cambiar el global afecta a todas las vistas con default: confirmar alcance antes.
- [2026-12-16 · div2 · media] Una categoria puede tener Include in Menu desactivado (default) en vistas ajenas al
  pais del ticket; el alcance sale del campo "Affected Countries" del ticket, no de "todas las vistas".
- [2026-12-16 · todos · media] `storesDB/stores.db` (tabla `stores`: division, store_id, store_url, country...) es la fuente de
  URLs por division. No contiene vistas antiguas/inactivas del Admin (div2: 2,7,37,38,39,40,57-60,69,70 faltan).
  Para verificar en front anade un parametro (p. ej. `?newSV`) para saltar la cache.

## Errores conocidos y solucion

_(sintoma -> causa -> solucion)_

## Tiempos de referencia

_(operacion · DIV · duracion media por item · workers usados · resultado)_
