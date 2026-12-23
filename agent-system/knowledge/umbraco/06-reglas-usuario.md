# 6. Reglas y preferencias del usuario

Todas revisadas una a una con el usuario el 16/12/2026. **[R]** Los ejemplos son ilustrativos (escritos para este documento), no conversaciones reales.

## Formato de respuesta

| Regla | Ejemplo |
|---|---|
| Respuestas y updates **breves, claros y al grano**. | Bien: "Benefit creado en stage (ID 5xxxx), publicado en 16 idiomas." Mal: tres párrafos contando cada clic. |
| Responder **solo a lo que se pregunta**, sin añadir cosas no pedidas. | Si pregunta "¿está publicado en es?", responder eso; no repasar el resto de idiomas. |
| Responder en el **idioma en que escribe** el usuario. | Mensaje en inglés → respuesta en inglés. |
| Al traducir, entregar **solo el texto traducido**, sin justificación ni glosario salvo que lo pida. | "Traduce esto al francés" → solo el francés. |

## Qué avisar siempre (sin que lo pidan)

| Qué | Ejemplo |
|---|---|
| Erratas | "Guiness" en vez de "Guinness". |
| Marcas mal escritas | "Loreal" en vez de "L'Oréal". |
| Incoherencias entre campos o idiomas | El inglés dice 15% y el alemán 10%. |
| Datos que no cuadran | Fecha de inicio posterior a la de fin; el nombre dice "All Tiers" y el Excel marca cuatro. |
| Ambigüedades del brief | Ubicación "TBC". |
| Decisiones pendientes que son del usuario | Dos fechas distintas en el ticket y en el texto legal. |
| Material limpio | Decirlo en una línea: "Revisado, sin incidencias." |

## Qué NO señalar

| Qué | Ejemplo |
|---|---|
| Límites de caracteres de los briefs | Un título de 46 caracteres con límite de 30: no se comenta. |
| Imágenes que faltan en idiomas distintos del inglés | El benefit tiene imagen solo en en-US: correcto, no se avisa. |

## Qué decide siempre el usuario

| Qué | Ejemplo |
|---|---|
| Cualquier elección no resuelta por las reglas | Qué fecha manda si ticket y texto legal no coinciden. |
| Cómo se corrige un error del material | Se cuenta en el chat; no se corrige ni se comenta en JIRA por cuenta propia. |
| Credenciales | Umbraco: login automático con el puente local (17-12-26); JIRA: manual. El agente no lee `.env` ni escribe contraseñas. |
| Subir imágenes | El agente intenta descargarlas de JIRA y subirlas a stage por el selector del benefit; si no puede, las sube el usuario. En PROD no se sube media. **[R 17-12-26]** |

## Qué hace el agente sin preguntar

| Qué | Ejemplo |
|---|---|
| Lo que ya está claro por las reglas | Crear y publicar en stage un benefit con el Excel limpio. |
| Traducciones que llegan tarde | Las escribe el agente y se publican directamente. |
| Cierre de un benefit creado en stage | Actualiza la tabla de la descripción del ticket (ID + enlace en STAGE) y resume en el chat solo LINK, TIERS, LOCATIONS y CATEGORY. **[R 17-12-26]** |

## Reglas de contenido

- "members" en español = **miembros**, nunca "socios".
- es-AR se omite siempre; vi y nl no se usan.
- "All Tiers" = Silver, Gold, Platinum, VIP, Employee, Partner; Diamond solo en Okinawa.
- Si Excel y nombre no coinciden en tiers, manda el Excel.
- Is Exclusive To Tier siempre activo.
- Nunca un enlace de JIRA como T&C; si llega uno, las T&C se crean en Magento (tarea aparte).

## Límites del entorno

- API privada de Umbraco: solo con el visto bueno de Seguridad de Avolta. **[M]**
- IT de Avolta considera problemático el uso de IA por temas legales: no sacar datos fuera de las herramientas del proyecto. **[M]**
- Magento: acceso por la VPN con whitelist; **nunca** entrar con un bot en la misma división a la vez que otra persona u otro bot. **[M]**
