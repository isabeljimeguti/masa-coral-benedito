"""Genera el informe Word (informe/Analisis_conciertos_Masa_Coral.docx) con los resultados y gráficos."""
import pandas as pd
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from config import *

def sombrear(celda, color):
    tcPr = celda._tc.get_or_add_tcPr(); s = OxmlElement("w:shd")
    s.set(qn("w:val"), "clear"); s.set(qn("w:color"), "auto"); s.set(qn("w:fill"), color); tcPr.append(s)

def tabla(doc, cabecera, filas, anchos, tam=9):
    t = doc.add_table(rows=1, cols=len(cabecera)); t.style = "Table Grid"; t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for gc, w in zip(t._tbl.tblGrid.findall(qn("w:gridCol")), anchos): gc.set(qn("w:w"), str(int(w * 567)))
    for c, h, w in zip(t.rows[0].cells, cabecera, anchos):
        c.width = Cm(w); c.text = ""; r = c.paragraphs[0].add_run(h); r.bold = True; r.font.size = Pt(tam); sombrear(c, "E7E6E6")
    trPr = t.rows[0]._tr.get_or_add_trPr(); trPr.append(OxmlElement("w:tblHeader"))
    for f in filas:
        cs = t.add_row().cells
        for c, v, w in zip(cs, f, anchos):
            c.width = Cm(w); c.text = ""; p = c.paragraphs[0]; p.paragraph_format.space_after = Pt(0)
            r = p.add_run(str(v)); r.font.size = Pt(tam)
    for row in t.rows:
        row._tr.get_or_add_trPr().append(OxmlElement("w:cantSplit"))
    doc.add_paragraph().paragraph_format.space_after = Pt(2)
    return t

def parrafo(doc, texto, negrita_ini=None, tam=10.5, cursiva=False):
    p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(6)
    if negrita_ini:
        r = p.add_run(negrita_ini); r.bold = True; r.font.size = Pt(tam)
    r = p.add_run(texto); r.font.size = Pt(tam); r.italic = cursiva
    return p

def viñeta(doc, texto, negrita_ini=None):
    p = doc.add_paragraph(style="List Bullet"); p.paragraph_format.space_after = Pt(2)
    if negrita_ini: r = p.add_run(negrita_ini); r.bold = True; r.font.size = Pt(10.5)
    r = p.add_run(texto); r.font.size = Pt(10.5)

def figura(doc, nombre, ancho_cm, pie):
    doc.add_picture(str(GRAFICOS / nombre), width=Cm(ancho_cm))
    doc.paragraphs[-1].alignment = WD_ALIGN_PARAGRAPH.CENTER
    p = doc.add_paragraph(); p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run(pie); r.italic = True; r.font.size = Pt(9); r.font.color.rgb = RGBColor(0x52, 0x51, 0x4E)

def main():
    u = pd.read_csv(RESULTADOS / "conciertos_unificados.csv", dtype=str, keep_default_na=False)
    u["n"] = u.n_conciertos.astype(int)
    ex = pd.read_csv(RESULTADOS / "conciertos_tabla_excluidos.csv", dtype=str, keep_default_na=False)
    cov = pd.read_csv(RESULTADOS / "cobertura_programas.csv")
    por = pd.read_csv(RESULTADOS / "ranking_obras_por_tipo.csv", keep_default_na=False)
    glob = pd.read_csv(RESULTADOS / "ranking_obras_global.csv", keep_default_na=False)
    ag = pd.read_csv(RESULTADOS / "agrupaciones_ranking.csv", index_col=0).iloc[:, 0]
    total = int(u.n.sum())
    T = u.groupby("tipo").n.sum()
    ambas = int(u[u.fuente == "tabla y biografía"].n.sum()); st = int(u[u.fuente == "solo tabla"].n.sum()); sb = int(u[u.fuente == "solo biografía"].n.sum())
    anios = u[u.anio != ""].anio.astype(int)
    pct = lambda k: f"{T.get(k, 0) / total:.0%}"
    acomp = total - int(T.get("Sola", 0))

    doc = Document()
    s = doc.sections[0]; s.page_width, s.page_height = Cm(21), Cm(29.7)
    s.left_margin = s.right_margin = Cm(2.2); s.top_margin = s.bottom_margin = Cm(2)
    doc.styles["Normal"].font.name = "Calibri"; doc.styles["Normal"].font.size = Pt(10.5)

    doc.add_heading("La Masa Coral de Madrid en concierto", 0)
    parrafo(doc, "Análisis de conciertos, agrupaciones y repertorio a partir de las notas de archivo (programas de mano) y de la reconstrucción biográfica de Rafael Benedito Vives.", cursiva=True)

    doc.add_heading("Resumen", 1)
    viñeta(doc, f" Se documentan {total} conciertos o actuaciones de la Masa Coral de Madrid entre {anios.min()} y {anios.max()} (una vez eliminados los duplicados entre los dos documentos).", "Conciertos:")
    viñeta(doc, f" {T.get('Sola', 0)} ({pct('Sola')}) sin otro conjunto instrumental; {acomp} ({acomp/total:.0%}) acompañada: {T.get('Con orquesta', 0)} con orquesta ({pct('Con orquesta')}), {T.get('Con banda', 0)} con banda ({pct('Con banda')}) y {T.get('Con banda y orquesta', 0)} con banda y orquesta.", "Sola o acompañada:")
    viñeta(doc, f" la Orquesta Sinfónica de Madrid ({ag.get('Orquesta Sinfónica de Madrid', 0)} conciertos), la Banda Municipal de Madrid ({ag.get('Banda Municipal de Madrid', 0)}) y la Orquesta Benedito ({ag.get('Orquesta Benedito', 0)}).", "Principales agrupaciones:")
    g0 = glob.iloc[0]
    viñeta(doc, f" {g0.titulo} ({g0.compositor}) aparece en {g0.n_conciertos} conciertos; entre las canciones populares destacan «Cantos de boda», «La siesta» (Morera) y «Tonada de ronda».", "Obra más frecuente:")

    doc.add_heading("1. Fuentes y método", 1)
    parrafo(doc, "Se parte de dos documentos: la tabla «Conciertos programas de mano archivo» (una fila por obra, con compositor, intérpretes, agrupación y observaciones del concierto) y la «Reconstrucción biográfica» (entradas fechadas con programas y fragmentos de críticas de prensa).")
    viñeta(doc, f" los conciertos que aparecen en los dos documentos se han cruzado uno a uno (por fecha y descripción) y se cuentan una sola vez: {ambas} figuran en ambos, {st} solo en la tabla y {sb} solo en la biografía.", "Sin duplicados:")
    viñeta(doc, f" no se cuentan {len(ex)} registros de la tabla: {int((ex.tipo == 'Acto en la sede').sum())} actos en la sede de la Masa Coral (invitaciones a recitales o conferencias donde no consta que el coro cante) y {int((ex.tipo == 'No celebrado').sum())} concierto cancelado y aplazado (Festival Wagner, 04/05/1919). De la biografía se descartan las noticias que no son actuaciones (juntas, subvenciones, críticas, etc.) y las que se refieren a otras agrupaciones (Masa Coral Manchega, Masa Coral Socialista, coros escolares y universitarios).", "Qué no se cuenta:")
    viñeta(doc, " se clasifica por los conjuntos que aparecen en el acto: «Sola» (solo voces, con o sin piano, solistas o cuarteto de cuerda), «Con banda», «Con orquesta» o «Con banda y orquesta». Si el programa es compartido (la orquesta o la banda toca por su cuenta en el mismo acto) se cuenta como acompañada y se anota. La clasificación de cada concierto, con su justificación, está en resultados/conciertos_unificados.csv (carpeta de análisis).", "Tipo de concierto:")
    viñeta(doc, " cada obra se cuenta una vez por concierto. Las variantes de escritura de un mismo título se han unificado (p. ej. «Cantos de boda»/«Cantos de bodas»). El programa de cada concierto se toma de una sola fuente (la tabla si está allí; si no, la biografía).", "Obras:")

    doc.add_heading("2. ¿Cuántos conciertos hizo sola y cuántos acompañada?", 1)
    figura(doc, "fig1_tipos_de_concierto.png", 15.5, "Figura 1. Conciertos según el tipo de acompañamiento.")
    filas = [[k, int(T.get(k, 0)), f"{T.get(k, 0)/total:.1%}"] for k in ["Sola", "Con banda", "Con orquesta", "Con banda y orquesta"]] + [["Total", total, "100 %"]]
    tabla(doc, ["Tipo", "Conciertos", "Porcentaje"], filas, [6, 3, 3])
    parrafo(doc, "La orquesta es el acompañamiento más frecuente. Entre las actuaciones sin conjunto instrumental hay conciertos en colegios, en la sede de la Masa Coral, retransmisiones radiofónicas y actos benéficos o institucionales.")
    figura(doc, "fig2_conciertos_por_anio.png", 16.5, "Figura 2. Conciertos por año y tipo (los años sin barra no tienen conciertos documentados).")
    pa = pd.read_csv(RESULTADOS / "conciertos_por_anio.csv", index_col=0)
    mx = pa.sum(axis=1).sort_values(ascending=False)
    parrafo(doc, f"Los años con más conciertos documentados son {', '.join(str(a) for a in mx.index[:4])}. Tras 1936 la documentación es mucho más escasa: de los {int(pa.loc[pa.index > 1936].sum().sum())} conciertos posteriores, {int(pa.loc[1946].sum())} son de 1946.")

    doc.add_heading("3. Principales agrupaciones", 1)
    figura(doc, "fig3_agrupaciones.png", 13.5, "Figura 3. Agrupaciones que actuaron con la Masa Coral (se muestran las nombradas con al menos 2 conciertos).")
    filas = [[g, int(n)] for g, n in ag.items() if "sin especificar" not in g][:12]
    tabla(doc, ["Agrupación", "Conciertos"], filas, [10, 3])
    sinesp = int(ag.get("Orquesta (sin especificar)", 0) + ag.get("Orquesta Sinfónica (sin especificar)", 0) + ag.get("Banda (sin especificar)", 0))
    parrafo(doc, f"Además, {sinesp} conciertos mencionan una orquesta o una banda sin dar su nombre. Los totales por agrupación suman más que los conciertos porque en algunos actuaron varias a la vez.")

    doc.add_heading("4. Obras más frecuentes según el tipo de concierto", 1)
    figura(doc, "fig4_obras_por_tipo.png", 17, "Figura 4. Obras más frecuentes en cada tipo de concierto (número de conciertos en que aparecen).")
    for tipo in ["Sola", "Con banda", "Con orquesta"]:
        g = por[por.tipo == tipo].head(10)
        c = cov[cov.tipo == tipo].iloc[0]
        doc.add_heading(f"Masa Coral {tipo.lower()}" if tipo == "Sola" else f"Masa Coral {tipo.lower()}", 2)
        parrafo(doc, f"Programa detallado disponible en {int(c.con_programa)} de {int(c.conciertos)} conciertos.", tam=9.5, cursiva=True)
        tabla(doc, ["#", "Obra", "Compositor", "Conciertos"], [[i + 1, r.titulo, r.compositor, r.n_conciertos] for i, r in enumerate(g.itertuples())], [1, 8, 4.5, 2.5])
    parrafo(doc, "Hay muchos empates en los últimos puestos (varias obras aparecen en 2 o 3 conciertos); se ordenan alfabéticamente. Con la Masa Coral sola predomina el repertorio popular armonizado por Benedito; con banda, el repertorio de zarzuela y canciones populares; con orquesta, el repertorio sinfónico-coral (Haendel, Beethoven, Bach).")

    doc.add_heading("5. Obras más frecuentes en general", 1)
    figura(doc, "fig5_obras_globales.png", 14.5, "Figura 5. Las 15 obras más frecuentes en el conjunto de conciertos.")
    tabla(doc, ["#", "Obra", "Compositor", "Conciertos"], [[i + 1, r.titulo, r.compositor, r.n_conciertos] for i, r in enumerate(glob.head(20).itertuples())], [1, 8, 4.5, 2.5])

    doc.add_heading("6. Cautelas sobre los datos", 1)
    d, i_ = int(u[u.fiabilidad == "dudosa"].n.sum()), int(u[u.fiabilidad == "inferida"].n.sum())
    viñeta(doc, f" {d} conciertos tienen una clasificación dudosa y {i_} inferida (la fuente no nombra a otros conjuntos y se asume que actuó sola, o se deduce el tipo por el programa). Están marcados en resultados/conciertos_unificados.csv.", "Clasificación:")
    cv = cov.set_index("tipo")
    viñeta(doc, f" solo hay programa detallado en {int(cv.con_programa.sum())} de {int(cv.conciertos.sum())} conciertos (Sola {int(cv.loc['Sola'].con_programa)}/{int(cv.loc['Sola'].conciertos)}; banda {int(cv.loc['Con banda'].con_programa)}/{int(cv.loc['Con banda'].conciertos)}; orquesta {int(cv.loc['Con orquesta'].con_programa)}/{int(cv.loc['Con orquesta'].conciertos)}). Los rankings de obras reflejan solo esos programas.", "Cobertura de los programas:")
    viñeta(doc, " en la biografía los programas están en texto libre; los títulos se extrajeron automáticamente (los que figuran entre comillas) y se revisaron y unificaron a mano. Pueden faltar obras que la fuente cita sin comillas, y los compositores de algunas obras de la biografía no constan.", "Extracción de obras:")
    viñeta(doc, " en los conciertos con orquesta o banda, el programa incluye también obras que toca solo el conjunto instrumental, no únicamente las obras corales.", "Programa completo:")
    viñeta(doc, " la fuente habla de «conciertos» en plural sin fechar cada uno (Orfeón Zaragozano, 29-30/05/1925: 2 conciertos; Oviedo, 1927: se cuenta 1). Hay un concierto sin año (Arganzuela).", "Fechas imprecisas:")

    doc.add_page_break()
    doc.add_heading("Anexo. Lista de conciertos", 1)
    parrafo(doc, "Fuente: T = tabla de programas de mano; B = reconstrucción biográfica. Fiabilidad: S = segura, D = dudosa, I = inferida.", tam=9, cursiva=True)
    filas = []
    for r in u.itertuples():
        f = {"tabla y biografía": "T+B", "solo tabla": "T", "solo biografía": "B"}[r.fuente]
        filas.append([r.id, r.fecha_texto, r.tipo, r.agrupaciones.replace("; ", ", ")[:90], f, {"segura": "S", "dudosa": "D", "inferida": "I"}[r.fiabilidad]])
    tabla(doc, ["#", "Fecha", "Tipo", "Agrupaciones", "Fuente", "Fiab."], filas, [0.9, 2.3, 2.8, 7.4, 1.2, 1.0], tam=8)

    out = BASE / "informe"; out.mkdir(exist_ok=True)
    doc.save(out / "Analisis_conciertos_Masa_Coral.docx")
    print("Informe guardado en", out / "Analisis_conciertos_Masa_Coral.docx")

if __name__ == "__main__":
    main()
