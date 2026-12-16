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
- Formato exacto de la tabla (columnas, cabeceras): **[NV]**. Propuesta si no hay una ya hecha (confirmar con el usuario):

| Entorno | ID | Estado |
|---|---|---|
| Stage | 5xxxx | Published |
| PROD | 2xxxx | Unpublished / Scheduled |

## Plantillas de comentarios

No hay plantillas guardadas. **[NV]** El contenido mínimo del comentario al crear el benefit es: que está creado, el ID y el pantallazo. **[M]**

## Capturas

- Se sacan de la **app beta**, a la que da acceso el equipo de IT. **[M]**
- Se adjuntan al ticket. Si van como adjunto o dentro del comentario: **[NV]**.

## Reglas

- **Los errores del material se cuentan en el chat, nunca se comentan directamente en JIRA.** Se decide con el usuario y después se actúa. **[M][R]**
- Nunca usar un enlace de JIRA como URL de T&C. Si el brief trae uno, las T&C hay que crearlas a mano en Magento (tarea aparte). **[R]**
- Las imágenes adjuntas al ticket no se pueden subir a Umbraco desde JIRA: las sube el usuario. **[T][M]**

## Personas

| Persona | Rol | Fuente |
|---|---|---|
| Julio de los Perales | Manager del proyecto Avolta (WPP) | **[M]** |
| Ariana Valecillos | Responsable de contenido y, sobre todo, de los benefits | **[M]** |
| María Bayón | Envía peticiones de la Home | **[M]** |
| Laura Ortega | Envía peticiones de la Home, enfocadas en España | **[M]** |
| Daniel Arrojo | IT de Avolta: incidencias y dudas técnicas | **[M]** |
