# Proceso: transferir un benefit a PROD

## Requisito previo

La marca ha aprobado el benefit con el pantallazo de la app beta subido a JIRA. **[M]**

## Pasos

1. En **stage**, abrir el benefit. **[M]**
2. En el desplegable del botón **Save and publish**, elegir **Transfer now**. **[M]**
   - Arrastra todas las dependencias creadas en stage (media, etc.). **[M]**
   - El nombre exacto de cada opción del desplegable, salvo "Transfer now": **[NV]**.
3. Ir a **PROD** (`https://club-avolta.euwest01.umbraco.io/umbraco`). **[T]**
4. Buscar el benefit en el mismo lugar del árbol (o por GUID). **[T]**
5. **Despublicarlo a mano** para que no se vea antes de tiempo. **[M]**
6. Anotar el **ID de PROD** en la tabla de la descripción del ticket de JIRA. **[M]**
7. Cuando esté listo: abrir **Scheduled Publishing** y poner:
   - **Publish** = publish date (cuándo aparece en la app con la etiqueta "Coming Soon"). **[M]**
   - **Unpublish** = fecha de fin. **[M]**
8. Guardar la programación. Botón exacto: **[NV]**.

## Fechas

- Publish date: aparece en la app con "Coming Soon" si la start date aún no ha llegado. **[M]**
- Start date (`startDate`): el benefit se vuelve activo. **[M]**
- Scheduled Publishing guarda en **UTC**; `startDate` y `expiry_date` van en **hora de Madrid**. Diferencia: 1 h en invierno, 2 h en verano. **[T]** Comprobado en un benefit de stage: `expiry_date` 23:30 y Unpublish 22:30 UTC. **[U]**

## Cómo se verifica

- En PROD, el benefit está despublicado y tiene la programación puesta. **[M]**
- La app (también la beta) lee **PROD**. **[T]**

## Errores y trampas

| Trampa | Solución |
|---|---|
| Al transferir, el benefit llega publicado a PROD y se ve antes de tiempo. **[M]** | Despublicarlo en cuanto llegue. |
| Los IDs numéricos de stage (5xxxx) y PROD (2xxxx) no coinciden. **[T]** | Anotar los dos en JIRA; buscar por GUID. |
| Hay aeropuertos que existen en stage y no en PROD. **[M]** | Avisar al usuario; no inventar un aeropuerto equivalente. |
