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

## Benefits

## Banners Home y Shop

## Traducciones

## Avolta GO

## Publicar por JS

- [2026-12-16 · todos · media] `contentResource.publish(content, false, [])`: el tercer parametro es `files`,
  no las culturas. Las culturas se eligen con `v.save = true` y `v.publish = true` en cada variante; si
  ninguna lleva `v.save`, 404 "No variants flagged for saving". Ver `umbraco/03-snippets-js.md`, snippet 12.
