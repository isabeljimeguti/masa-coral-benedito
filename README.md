# Análisis de conciertos de la Masa Coral de Madrid

Qué hace: une los conciertos de la tabla de programas de mano y los de la reconstrucción biográfica (sin duplicarlos), los clasifica (sola / con banda / con orquesta), cuenta agrupaciones y obras, y genera gráficos y un informe Word.

## Cómo ejecutarlo
```
cd scripts
python3 run_all.py        # ejecuta los 8 pasos; necesita python-docx, pandas y matplotlib
```

## Carpetas
- `datos/` documentos de partida y ficheros de **corrección manual** (editables):
  - `curacion_biografia.csv` qué entradas de la biografía son actuaciones, su tipo, agrupaciones y a qué concierto de la tabla equivalen (`id_tabla`).
  - `clasificacion_manual.csv` correcciones de la clasificación de la tabla (conciertos no celebrados, actos en la sede…).
  - `alias_obras.csv` unificación de variantes de títulos de obras.
- `scripts/` 01 extraer tabla · 02 clasificar · 03 extraer biografía · 04 unificar sin duplicados · 05 obras de la biografía · 06 ranking de obras · 07 gráficos · 08 informe Word.
- `resultados/` CSV intermedios y finales (`conciertos_unificados.csv` es la lista final; `ranking_obras_*.csv`).
- `graficos/` figuras PNG.
- `informe/` informe Word.

## Criterios clave
- Un concierto presente en ambos documentos se cuenta una vez (cruce por fecha y descripción, en `id_tabla`).
- No se cuentan actos en la sede donde el coro no canta ni conciertos cancelados.
- Cada obra cuenta una vez por concierto; el programa sale de una sola fuente por concierto.
- Si cambias un CSV de `datos/`, vuelve a lanzar `run_all.py`.

## Resultados principales

He creado el informe en Word y una carpeta con todos los scripts, los datos y los gráficos. Comprobé el informe convirtiéndolo a PDF y se ve bien.

La Masa Coral de Madrid actuó en 172 conciertos entre 1919 y 1958. He incluido los de la biografía además de los de la tabla, y los que salían en los dos documentos están contados una sola vez. De esos 172, 35 estaban en ambos documentos, 23 solo en la tabla y 114 solo en la biografía.

### Sola o acompañada

| Tipo | Conciertos | % |
|---|---|---|
| Con orquesta | 83 | 48 % |
| Sola | 58 | 34 % |
| Con banda | 29 | 17 % |
| Con banda y orquesta | 2 | 1 % |

### Principales agrupaciones
- La Orquesta Sinfónica de Madrid aparece en 30 conciertos.
- La Banda Municipal de Madrid, en 22.
- La Orquesta Benedito, en 17.
- Siguen la Filarmónica (7), la Clásica (6), la Banda Republicana (4) y la Banda de Ingenieros (3).

### Obras más frecuentes
- **En general:** *El Mesías* (Haendel) aparece en 11 conciertos. Le siguen *Cantos de boda*, *El príncipe Igor* y *La siesta* (Morera), con 9 cada una.
- **Con la Masa Coral sola:** predomina el repertorio popular armonizado por Benedito (*Cantos de boda*, *La parroquia*, *La siesta*).
- **Con banda:** *Tonada de ronda*, *Los diamantes de la corona* y *Canción de marineros*.
- **Con orquesta:** *El Mesías*, la *Novena* de Beethoven y el *Magnificat* de Bach.

El informe Word incluye cinco gráficos, tablas con el top de obras de cada tipo y un anexo con la lista de los 172 conciertos.

## Qué no cuento y qué debes saber

- **Excluidos de la tabla:** cuatro actos en la sede de la Masa Coral (invitaciones a recitales o conferencias donde no consta que el coro cante) y el Festival Wagner del 04/05/1919, que figura como «cancelado y aplazado».
- **Excluidos de la biografía:** juntas, subvenciones, críticas y las noticias de otras agrupaciones (Masa Coral Manchega, Masa Coral Socialista, coros escolares y universitarios).
- **Clasificación incierta:** 14 conciertos tienen la clasificación dudosa o inferida, y están marcados en `resultados/conciertos_unificados.csv`. Revisa especialmente los de «Sola» donde la fuente no dice nada sobre otros conjuntos.
- **Ranking de obras parcial:** solo hay programa detallado en 89 de los 172 conciertos. En la biografía los programas están en texto libre y extraje los títulos automáticamente y los revisé; pueden faltar obras que la fuente cita sin comillas.
- **Obras que no son corales:** en los conciertos con orquesta o banda, el programa incluye también las piezas que toca solo el conjunto instrumental.
- **Conciertos que cuentan doble:** los dos del Orfeón Zaragozano (29-30/05/1925) cuentan como dos. Los de Oviedo de 1927 cuentan como uno, aunque la fuente habla en plural sin fechas.

Si algún cruce o clasificación está mal, se corrige en los CSV de `datos/` y se relanza todo con `python3 scripts/run_all.py`.
