# 7. Lo que no sé, contradicciones y datos sin confirmar

## Contradicciones entre fuentes

| Tema | Fuente A | Fuente B | Qué hacer |
|---|---|---|---|
| Imágenes por idioma | Regla: la imagen solo hace falta en inglés; un campo vacío en otro idioma usa el de en-US **[R]** | En Umbraco `logoImage` y `lbImagesBenefit` varían por idioma; un benefit de stage tenía imagen propia en 15 idiomas (clonado de otra marca) **[U]** | Seguir la regla: dejar solo en-US y borrar el resto (o subir en todos). Revisar todas las variantes al cambiar una imagen. |
| "Si no está traducido, la app muestra el inglés" | Regla del usuario **[M]** | En Umbraco, zh-HK, zh-CN, de, ja-JP, no, pt-BR y es **no** tienen idioma de respaldo configurado **[U]** | No sé si la app aplica su propio respaldo. Rellenar siempre los 16 idiomas de los benefits. |
| Formato de publicar por JS | `cr.publish(content, false, [culturas])` **[T]** | El tercer parámetro es `files`; las culturas van en `v.save`/`v.publish` **[U]** | Usar el snippet 12 de `03-snippets-js.md`. |

## Sin confirmar

| Dato | Estado |
|---|---|
| Deeplink de Managed Content: `content-pages/<identifier>` o `managed_content/<identifier>/` | Sin confirmar **[T]**. Preguntar antes de usarlo. |
| IDs de PROD de casi todos los nodos | Solo conozco Home global 5677 y Shop R&C Disabled 5634 **[T][M]**. Buscar por UDI. |

## No verificado (no lo he visto en la práctica)

- Estructura de columnas del Excel de benefits y del de traducciones.
- Clics exactos para crear un nodo, despublicar y guardar Scheduled Publishing (se asume la interfaz estándar de Umbraco 13).
- Opciones del desplegable de *Save and publish* aparte de "Transfer now".
- Cómo comprueba Transfer now el resultado y qué arrastra exactamente.
- Uso de: `typeTags`, `mechanicTags`, `contextTags`, `additionalAirports`, `excludedAirports`, `benefitBanner`, `lbBodyBenefitAdditionalContent`, `parametersContent`, `triggerProgressiveProfileCompletion`, `hide`/`disable` y `*ByType` en globales, `sectionTitle*` en banners V2.
- Criterio para `lbTypeBenefit` (`Airport` / `DownTown`).
- Cuándo un global se publica solo en en-US.
- Uso de los tiers MC Club, MCC1, MCC2 y MCC3.
- Plantillas de comentarios de JIRA y nombres del resto de estados.
- Cómo ve la app beta un benefit que solo está en stage (la app lee PROD).
- Programar Publish/Unpublish por JS (snippet 15).
- URL pública de Avolta GO en cada entorno.
- Si después de escribir por JS hay que recargar el editor.

## Fuera de alcance de este export

- Magento: solo constan las reglas de acceso; no hay procesos documentados. **[M]**
- POEditor (proyecto *Dufrymobile*): ahí están los textos de interfaz de la app; no hay procesos documentados. **[M]**
- Migración a Umbraco 17 (prevista para enero de 2027): cuando ocurra, los snippets de AngularJS dejarán de funcionar, porque el backoffice de Umbraco 14+ ya no usa AngularJS. **[M]** (versión) / conocimiento general de Umbraco (consecuencia).
