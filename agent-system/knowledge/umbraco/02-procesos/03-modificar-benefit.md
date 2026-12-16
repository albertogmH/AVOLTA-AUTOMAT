# Proceso: modificar un benefit

## Entrada esperada

Ticket de JIRA o mensaje con el cambio (copy nuevo, fechas, tiers, aeropuertos, imagen…). **[M]**

## Pasos

1. **Si el benefit solo está en stage:** se cambia en stage y se vuelve a publicar en stage. **[M]**
2. **Si el benefit ya está en PROD:**
   1. Se corrige **en stage**. **[M]**
   2. Se vuelve a lanzar **Transfer now** desde el propio benefit (desplegable del botón *Save and publish*). **[M]**
   3. Solo se edita a mano en los dos entornos si Umbraco falla. **[M]**
3. Comprobar en PROD que el cambio ha llegado. Cómo comprueba Transfer now el resultado: **[NV]**.

## Casos concretos

| Cambio | Regla |
|---|---|
| Ampliar la vigencia a otro mes | Cambiar `expiry_date` y la fecha de Unpublish. **No** cambiar el sufijo `\| AAAA-MM` del nombre. **[M]** |
| Cambiar tiers | Campo `tiers`. "All Tiers" = 6 tiers; Diamond no se usa salvo Okinawa. **[M][R]** |
| Cambiar aeropuertos | Local: `airports`. Global: `show`. **[U]** |
| Cambiar copy | En cada variante de idioma afectada. Si la traducción llega tarde, la escribe el agente y se publica directamente. **[M][R]** |

## Cómo se localiza un benefit en PROD a partir de stage

Por **GUID/UDI**, que es igual en los dos entornos; el ID numérico no lo es. **[T]** Snippet en `03-snippets-js.md`.

## Errores y trampas

| Trampa | Solución |
|---|---|
| Editar a mano solo en PROD deja stage desactualizado y el siguiente Transfer now pisa el cambio. **[NV]** (deducción) | Cambiar siempre en stage y transferir. |
| Un benefit transferido antes de un cambio se queda en PROD con los datos viejos. **[M]** | Volver a lanzar Transfer now tras cada cambio. |
