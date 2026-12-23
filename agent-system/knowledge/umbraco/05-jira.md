# 5. JIRA (y proceso "tareas con JIRA")

JIRA del proyecto: **JIRA Cloud**. **[M]** No he tenido acceso directo a JIRA; todo lo de este fichero sale de lo que contó el usuario.

## Flujo de estados

| Momento | Qué se hace | Fuente |
|---|---|---|
| Ticket asignado | Comprobar que está en **In Progress** | **[M]** |
| Ticket asignado | Comprobar que lleva las labels **`WPP`** y **`WPP-{año}-{mes}`** (por ejemplo `WPP-2026-12`) | **[M]** (el ejemplo de formato es mío) |
| Benefit creado y publicado en stage | Responder en el ticket que está creado + ID en la tabla + pantallazo de la beta | **[M]** |
| La marca revisa | Espera; la marca a veces aprueba rápido y a veces no | **[M]** |
| Aprobado | Transferir a PROD, despublicar allí y anotar el ID de PROD | **[M]** |
| Resto de estados (nombres exactos, quién cierra) | — | **[NV]** |

## Tabla de IDs en la descripción

- Los IDs de Umbraco de stage y de PROD se anotan en **una tabla dentro de la descripción** del ticket; no hay un campo propio. **[M]**
- Formato real **[U 17-12-26]** (visto en DCR-30140, DCR-30010 y otros): tabla ADF de **2 columnas** con cabeceras `STAGE` y `PROD`.
  - Fila 1: ID de stage (5xxxx) | ID de PROD (2xxxx, vacío hasta transferir).
  - Fila 2: enlace de edición de Umbraco, `https://stage-club-avolta.euwest01.umbraco.io/umbraco/#/content/content/edit/{id}` | `https://club-avolta.euwest01.umbraco.io/umbraco/#/content/content/edit/{id}`.
- **El ID del benefit se lee de esa tabla** al hacer cambios o publicaciones (`GET /rest/api/3/issue/{KEY}?fields=description`, ADF: nodo `table`). Si no hay tabla, buscar por nombre con `entityResource.search` y avisar al usuario.
- Para actualizar la tabla: `PUT /rest/api/3/issue/{KEY}` con la descripción ADF completa modificada (solo la celda). Mostrar antes al usuario qué se va a escribir.

## Plantillas de comentarios

Patrón real de los tickets cerrados **[U 17-12-26]**: en **inglés**, una línea, dirigidos a Ariana Valecillos Estévez, con tono cercano y "Thanks! 🙂". Ejemplos:

- Al crear: `Hello {Ariana}, Benefit published under UAT ID: 57889`.
- Cambio de imagen: `Hello {Ariana}, Image applied 🙂 Thanks!`.
- Programado: `{Ariana} scheduled to appear with coming soon on 2026-11-24 Thanks! 🙂`.
- Ariana responde con "shared with the brand", "approved" y cierra ella el ticket ("Closing").

**Regla (17-12-26): el agente redacta el comentario y se lo enseña al usuario; lo publica el usuario.** El agente no comenta en JIRA por su cuenta.

## Capturas

- Se sacan de la **app beta**, a la que da acceso el equipo de IT. **[M]**
- Se adjuntan al ticket. Si van como adjunto o dentro del comentario: **[NV]**.

## Reglas

- **Los errores del material se cuentan en el chat, nunca se comentan directamente en JIRA.** Se decide con el usuario y después se actúa. **[M][R]**
- Nunca usar un enlace de JIRA como URL de T&C. Si el brief trae uno, las T&C hay que crearlas a mano en Magento (tarea aparte). **[R]**
- Las imágenes adjuntas al ticket: el agente las descarga de JIRA (`/rest/api/3/attachment/content/{id}` con la sesión del usuario) y las sube a stage por el selector del benefit; si falla, las sube el usuario. **[R 17-12-26]**

## Personas

| Persona | Rol | Fuente |
|---|---|---|
| Julio de los Perales | Manager del proyecto Avolta (WPP) | **[M]** |
| Ariana Valecillos | Responsable de contenido y, sobre todo, de los benefits | **[M]** |
| María Bayón | Envía peticiones de la Home | **[M]** |
| Laura Ortega | Envía peticiones de la Home, enfocadas en España | **[M]** |
| Daniel Arrojo | IT de Avolta: incidencias y dudas técnicas | **[M]** |
