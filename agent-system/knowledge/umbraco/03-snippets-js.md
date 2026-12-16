# 3. Snippets JS para la consola del backoffice

Se ejecutan en la consola del navegador (o con la herramienta JS del MCP de navegador) **con el backoffice de Umbraco 13 abierto y la sesión iniciada**. Usan los servicios de AngularJS del backoffice.

Estado de cada snippet:

- **Probado (lectura) [U]**: ejecutado el 16/12/2026 en stage y funciona.
- **Firma verificada [U]**: he leído el código fuente de la función en el backoffice, pero no lo he ejecutado (escribe datos).
- **[T]**: patrón documentado en el traspaso del 9/12.
- **[NV]**: no verificado.

> Regla: antes de cualquier snippet que escriba, leer el estado con un snippet de lectura y enseñárselo al usuario.

## 0. Servicios **(Probado [U])**

```js
const inj = angular.element(document.body).injector();
const cr  = inj.get('contentResource');   // contenido
const er  = inj.get('entityResource');    // árbol, búsqueda por ID o UDI
const lr  = inj.get('languageResource');  // idiomas
```

- Precondición: estar en una página del backoffice (`/umbraco#/content`).
- Error si no hay sesión: `angular` existe pero las llamadas fallan; `userService.getCurrentUser()` no devuelve usuario.

## 1. Quién soy y en qué entorno **(Probado [U])**

```js
const u = await inj.get('userService').getCurrentUser();
({ usuario: u.name, entorno: location.host });
```

## 2. Idiomas configurados **(Probado [U])**

```js
(await lr.getAll()).map(l => [l.culture, l.name, l.isDefault ? 'default' : '', l.fallbackLanguageId]);
```

## 3. Leer un nodo: estado de variantes **(Probado [U])**

```js
const c = await cr.getById(58769);
({
  id: c.id, udi: c.udi, tipo: c.contentTypeAlias, ruta: c.path,
  variantes: c.variants.map(v => `${v.language?.culture}: ${v.state}`)
  // state: Published | Draft | PublishedPendingChanges | NotCreated
});
```

## 4. Leer los campos rellenos de una cultura **(Probado [U])**

```js
const c = await cr.getById(58769);
const v = c.variants.find(x => x.language?.culture === 'en-US');
const vals = {};
for (const t of v.tabs) for (const p of t.properties) {
  const val = p.value;
  if (val !== null && val !== '' && !(Array.isArray(val) && !val.length))
    vals[p.alias] = val?.markup ?? val;          // los RTE guardan el HTML en .markup
}
({ nombre: v.name, releaseDate: v.releaseDate, expireDate: v.expireDate, vals });
```

- `releaseDate` / `expireDate` = Scheduled Publishing (UTC).

## 5. Listar los campos de un nodo (etiqueta, alias, editor, si varía) **(Probado [U])**

```js
const c = await cr.getById(58769);
const v = c.variants.find(x => x.language?.culture === 'en-US') || c.variants[0];
v.tabs.flatMap(t => t.properties.map(p =>
  [t.label, p.label, p.alias, p.editor, p.culture ? 'varía' : '-'].join(' | ')));
```

- Nota: `contentTypeResource.getById()` devuelve "Failed to retrieve content type" con un usuario sin acceso a Settings. Por eso se lee la estructura desde un nodo existente. **[U]**

## 6. Hijos de un nodo **(Probado [U])**

```js
(await er.getChildren(4543, 'Document'))
  .map(e => `${e.id} | ${e.name} | ${e.metaData?.ContentTypeAlias}`);
```

## 7. Buscar en PROD lo que hay en stage (por UDI/GUID) **(Probado [U] en stage)**

El UDI es igual en los dos entornos; el ID numérico no. **[T]**

```js
// En stage: const udi = (await cr.getById(58769)).udi;
// En PROD:
const e = await er.getById('umb://document/58ea971f013b4197a2ae783c6e858877', 'Document');
({ idProd: e.id, nombre: e.name, ruta: e.path });
```

## 8. Resolver UDIs a nombres (tiers, aeropuertos, categorías) **(Probado [U])**

```js
const lista = 'umb://document/b33c...,umb://document/6512...'; // valor de un MNTP
await Promise.all(lista.split(',').map(u =>
  er.getById(u, 'Document').then(e => `${e.id} ${e.name}`)));
```

## 9. Estructura de un tipo de bloque por su clave **(Probado [U])**

```js
const sc = await cr.getScaffoldByKeys(-20, ['b411a585-e067-4fd0-a91a-6fd35b34fcab']);
Object.values(sc).map(s => ({
  alias: s.contentTypeAlias,
  campos: s.variants[0].tabs.flatMap(t => t.properties.map(p => `${p.alias} | ${p.editor}`))
}));
```

## 10. Contar bloques de una lista por idioma **(Probado [U])**

```js
const c = await cr.getById(6583);
c.variants.filter(v => v.state !== 'NotCreated').map(v => {
  const p = v.tabs.flatMap(t => t.properties).find(p => p.alias === 'callToActionBannerV2');
  return `${v.language.culture}: ${(p?.value?.contentData || []).length}`;
});
```

## 11. Localizar un bloque por texto en todas las culturas **(Probado [U])**

```js
const c = await cr.getById(6583);
const buscar = 'Save 10% when you Reserve';   // en-US; en otros idiomas, su traducción
c.variants.filter(v => v.state !== 'NotCreated').map(v => {
  const p = v.tabs.flatMap(t => t.properties).find(p => p.alias === 'callToActionBannerV2');
  const i = (p?.value?.contentData || []).findIndex(b =>
    `${b.title || ''} ${b.description || ''}`.includes(buscar));
  return `${v.language.culture}: posición ${i}`;
});
```

Lo que se vio al probarlo en stage **[U]**:

- **El título no es único**: hay varios bloques "Exclusive Savings" que solo se distinguen por `description`. Buscar por título **y** descripción.
- **El `udi` del bloque no sirve para cruzar idiomas**: entre en-US y es solo coincide 1 de 66 bloques. Cada cultura tiene sus propios bloques.
- En `es`, el campo `callsortOrder` está vacío en bloques que en en-US tienen valor.
- Como los textos están traducidos, en cada cultura hay que buscar por su texto traducido.

---

## Snippets que escriben

### 12. Guardar y publicar varias culturas **(Firma verificada [U] · patrón [T])**

```js
const c = await cr.getById(ID);
const culturas = ['en-US', 'es', 'pt-BR'];
for (const v of c.variants) {
  if (!culturas.includes(v.language?.culture)) continue;
  // ... modificar aquí los p.value de esta variante ...
  v.save = true;      // obligatorio en cada variante tocada
  v.publish = true;   // para publicarla
}
await cr.publish(c, false, []);   // (content, isNew, files, showNotifications)
```

- **Corrección respecto al traspaso del 9/12**: allí se apuntó `cr.publish(content, false, [culturas])`. El tercer parámetro es **`files`**, no las culturas; las culturas las deciden los flags `save`/`publish` de cada variante. **[U]**
- Error conocido: si ninguna variante tiene `v.save = true` → 404 **"No variants flagged for saving"**. **[T]**
- Guardar sin publicar: `v.save = true` y `await cr.save(c, false, [])`. **[U]** (firma)
- Después de escribir por JS, **recargar** la pestaña del editor: la vista abierta no se refresca sola. **[NV]**

### 13. Cambiar Hidden de un bloque en varias culturas **(Firma verificada [U] · no ejecutado)**

```js
const c = await cr.getById(ID_HOME);
const alias = 'callToActionBannerV2';
// descripción (subtítulo) exacta del bloque en cada cultura: el título solo no es único
const textos = { 'en-US': 'Save 10% when you Reserve & Collect', 'es': '...' };
const nuevo = '1'; // '1' oculto, '0' visible
for (const v of c.variants) {
  const cul = v.language?.culture;
  if (!textos[cul]) continue;
  const p = v.tabs.flatMap(t => t.properties).find(p => p.alias === alias);
  const b = p.value.contentData.find(b => b.description === textos[cul]);
  if (!b) { console.warn('No encontrado en', cul); continue; }
  b.hidden = nuevo;
  v.save = true; v.publish = true;
}
await cr.publish(c, false, []);
```

- Precondición: comprobar antes con el snippet 11 que cada texto apunta a **un solo** bloque.
- En Avolta GO el ajuste está en los **settings** del bloque: `p.value.settingsData[i].hide`. **[U]** (estructura leída, no escrito)

### 14. Despublicar culturas **(Firma verificada [U] · no ejecutado)**

```js
await cr.unpublish(ID, ['en-US', 'es']);   // (id, cultures)
```

### 15. Programar Publish/Unpublish por JS **[NV]**

El formateador del backoffice envía `releaseDate` y `expireDate` por variante, así que en teoría bastaría con:

```js
v.releaseDate = '2027-01-01 08:00:00'; // UTC
v.expireDate  = '2027-01-31 22:59:00'; // UTC
v.save = true;
await cr.save(c, false, []);
```

No lo he probado: hacerlo desde la ventana **Scheduled Publishing** de la interfaz.

### 16. Transferir a PROD **[NV]**

No hay snippet: **Transfer now** se hace desde el desplegable del botón *Save and publish* en la interfaz. **[M]**
