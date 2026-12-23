---
name: umbraco-tecnico
description: Convenciones técnicas y trampas conocidas del Umbraco 13.5.2 de Club Avolta y Avolta GO - IDs entre entornos, fechas en UTC, publicar varias culturas por JS desde el backoffice, campos que no heredan. Úsala antes de tocar datos en Umbraco.
---

# Umbraco: convenciones técnicas

## Cómo se trabaja

- Desde el **backoffice en el navegador**, con la sesión que abre el usuario con sus credenciales. Navegador principal: el **integrado de la app de Copilot** (`openBrowserPage`, `runPlaywrightCode`, `readPage`, `clickElement`, `typeInPage`, `screenshotPage`...). Alternativa: el MCP `playwright` de `.vscode/mcp.json`.
- Para cambios repetitivos se ejecuta JS en el backoffice con los servicios de AngularJS de Umbraco 13 (`contentResource`, etc.). Con `runPlaywrightCode` se usa `page.evaluate` desde una página del backoffice ya cargada; las variables no persisten entre llamadas y hay que esperar `waitForLoadState('load')` antes de evaluar. Snippets probados (lectura) y de escritura en [03-snippets-js.md](../../../agent-system/knowledge/umbraco/03-snippets-js.md): **lee siempre el estado con un snippet de lectura antes de escribir**.
- Detalle por proceso, alias de campos, IDs y aeropuertos: [00-INDICE.md](../../../agent-system/knowledge/umbraco/00-INDICE.md). Lo marcado **[NV]** no está verificado: pregunta al usuario antes de darlo por bueno.
- La API privada de Umbraco no se usa sin el visto bueno de Seguridad de Avolta.
- Para **leer** contenido sin tocar nada: `cms.clubavolta.com` (PROD) y `cms-uat.clubavolta.com` (stage).

## IDs entre entornos

- Stage: IDs 5xxxx. PROD: IDs 2xxxx.
- Los **UDI/GUID son iguales** entre stage y PROD; los IDs numéricos no. Para localizar en PROD algo de stage, usa el GUID.

## Fechas

- `releaseDate` / `expireDate` (Scheduled Publishing) se guardan en **UTC**.
- Los campos de contenido (`startDate`, `expiry_date`) van en **hora de Madrid**.
- Desfase: 1 h en invierno, 2 h en verano.

## Publicar por JS

```js
// en cada variante (cultura) que has modificado:
v.save = true;      // obligatorio
v.publish = true;   // para publicarla
// después, una sola llamada:
contentResource.publish(content, false, []);   // (content, isNew, files, showNotifications)
```

- El tercer parámetro es `files`, no la lista de culturas: las culturas se eligen con `v.save` y `v.publish`.
- Si ninguna variante tiene `v.save = true`, devuelve 404 "No variants flagged for saving".

## Campos por idioma

- En `benefitt` (local): `logoImage` y `lbImagesBenefit` varían por idioma y **no heredan** del inglés.
- En `benefit_Global`: además `imageDefault` y `expiry_date` varían por idioma.
- Regla de trabajo: las imágenes solo se ponen en la variante en inglés.

## Subir imágenes (adjunto de JIRA → Umbraco stage)

Probado el 17-12-26 (DCR-30140). Solo en **stage**; en PROD no se sube media (Transfer now la arrastra).

1. Abre el nodo en stage (`#/content/content/edit/{id}?mculture=en-US`) y quita la imagen actual del campo (botón *Remove* de la tarjeta; solo cambia el formulario).
2. En **una sola** llamada `runPlaywrightCode`, con la pestaña de JIRA y la de Umbraco abiertas (`page.context().pages()`): en la de JIRA `fetch('/rest/api/3/attachment/content/{id}')` → `btoa` (el contenido pasa de pestaña a pestaña como variable Node, no lo devuelvas) y en la de Umbraco crea un `File` con `DataTransfer` y lanza `dragenter`, `dragover` y `drop` (`DragEvent`, `bubbles`) sobre el `div.dropzone` del `umb-property[data-element="property-{alias}"]`. El selector sube el fichero y crea el medio.
3. *Save and publish...* (botón del pie) → en el diálogo, solo las variantes que quieras → *Save and publish*. Relee el nodo y comprueba el nombre del medio (Umbraco lo renombra a partir del fichero).
4. Para vaciar el campo en otros idiomas: `getById`, `p.value = null`, `v.save = v.publish = true` solo en esas variantes y `contentResource.publish(c, false, [])`.

No funcionan: `POST umbracoapi/media/PostAddFile` (404), `mediaResource.save` con `fileManager` ni hay `input[type=file]` en la raíz de Media.

## Trampas conocidas

- **Available for all airports** no funciona: hay que seleccionar los aeropuertos a mano.
- **validFrom / validTo** de los bloques de banner no funcionan: se usa Hidden.
- **DEEPLINK con destino vacío** rompe el carrusel en la app: deja `cTAActionType` vacío.
- **Espacios de ancho cero** en textos pegados desde briefs: límpialos.
- URLs de imagen en campos de texto: siempre `https://cms.clubavolta.com/media/...`, nunca stage ni `cms-uat`.
- La app (también la beta) lee **PROD**.
