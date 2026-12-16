# Proceso: programar u ocultar banners

## Regla principal

- Los campos **Valid From / Valid To** (`validFrom` / `validTo`) de los bloques **no funcionan**. **[M][R]**
- Para programar un banner: se deja el bloque **publicado con `Hidden` activo** y el día que toca se desactiva `Hidden` y se publica. Para quitarlo, al revés. **[M]**

## Por qué no se usa Scheduled Publishing

Umbraco programa **nodos enteros, no campos sueltos**. Programar la Home con Scheduled Publishing publicaría todo el nodo en esa fecha, con cualquier otro cambio que haya en borrador. **[M]**

## Pasos para ocultar o mostrar un banner

1. Abrir el nodo (Home en PROD o Shop). **[M]**
2. Para **cada idioma** afectado, localizar el bloque por título y descripción en su idioma (no por posición ni por `udi`, que no coincide entre idiomas). **[U]**
3. Cambiar **Hidden** (`hidden`): `1` oculto, `0` visible. **[U]**
4. Guardar y publicar **las culturas tocadas**.
5. Snippet en `03-snippets-js.md` ("Cambiar Hidden de un bloque en varias culturas").

## Ocultar solo en algunos aeropuertos

- `hideInLocations` (aeropuertos) o `hideInCountries` (países) del bloque. **[U]**
- Al quitar aeropuertos de un "Hide In Locations" hay que comprobar que no se quedan sin banner. **[M]**

## Cómo se verifica

- Valor de `hidden` en cada cultura (snippet de lectura). **[U]**
- La app lee PROD. **[T]**

## Errores y trampas

| Trampa | Solución |
|---|---|
| Un banner con `validTo` pasado sigue saliendo **[M]** | Ocultarlo con `hidden`. |
| Cambios que no se pueden automatizar con Scheduled Publishing **[M]** | Hace falta que una persona lo haga ese día. Avisar al usuario con antelación. |
| Ocultar en un idioma y olvidar el resto **[U]** | Las listas varían por idioma: repetir en cada cultura. |
