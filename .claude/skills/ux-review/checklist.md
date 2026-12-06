# Criterios de evaluación

Cada hallazgo se ata a uno de estos criterios. Si no encaja en ninguno, probablemente es
una opinión y no un hallazgo.

## Heurísticas de Nielsen (resumidas para esta app)

| Código | Heurística | Qué buscar acá |
|---|---|---|
| H1 | Visibilidad del estado | ¿Se sabe si algo se guardó, está cargando o falló? ¿Se ve en qué mes o período estoy? |
| H2 | Lenguaje del usuario | Textos en castellano rioplatense, sin términos técnicos ("período financiero" sin explicar, códigos, IDs) |
| H3 | Control y libertad | ¿Se puede cancelar, deshacer o volver sin perder lo cargado? |
| H4 | Consistencia | Mismo formato de montos, fechas e íconos en web y mobile; mismo nombre para lo mismo |
| H5 | Prevención de errores | Confirmación antes de borrar; validación antes de enviar; montos imposibles |
| H6 | Reconocer antes que recordar | Opciones visibles; no obligar a recordar datos de otra pantalla |
| H7 | Flexibilidad y eficiencia | Atajos para quien carga seguido (carga rápida, valores por defecto) |
| H8 | Diseño minimalista | Información que compite, tarjetas de más, ruido en el inicio |
| H9 | Ayuda ante errores | Mensajes que dicen qué pasó y cómo seguir, no "Error 400" |
| H10 | Ayuda y orientación | Estados vacíos que explican qué hacer; primer uso |

## Accesibilidad (A)

| Código | Criterio | Cómo comprobarlo |
|---|---|---|
| A1 | Contraste de texto | Texto gris claro sobre fondo claro, o al revés en modo oscuro. En web: `getComputedStyle` y la relación 4,5:1 (3:1 para texto grande) |
| A2 | Tamaño de toque | Botones e íconos tocables de al menos 48 dp (mobile) o 44 px (web) |
| A3 | Letra agrandada | Con `font_scale 1.3` (mobile) o zoom 200 % (web): nada cortado, encimado ni fuera de pantalla |
| A4 | Etiquetas | Íconos sin texto con `content-desc` (mobile) o `aria-label` (web) |
| A5 | Modo oscuro | Nada ilegible, sin fondos blancos sueltos, gráficos visibles |

## Reglas propias de la app (R)

| Código | Regla |
|---|---|
| R1 | Montos con formato argentino: `$ 1.234,56`; dólares con `US$`; sin centavos donde es una estimación |
| R2 | Fechas en formato local y en hora de Argentina |
| R3 | Sin scroll horizontal en ningún ancho entre 320 y 1280 px (web) |
| R4 | El botón del ojo oculta todos los montos sensibles de la pantalla |
| R5 | Web y mobile llaman igual a las mismas cosas (secciones, campos, botones) |
| R6 | Colores de categoría de la paleta del proyecto, con texto legible encima |

## Gravedad

| Gravedad | Cuándo |
|---|---|
| Alta | Impide terminar una tarea, pierde datos, muestra un monto o una moneda equivocados, o deja algo ilegible |
| Media | La tarea se termina pero con confusión, pasos de más o un error visible |
| Baja | Detalle visual o de texto que no traba nada |

## Categoría

`bug visual` · `usabilidad` · `consistencia` · `accesibilidad` · `textos`
