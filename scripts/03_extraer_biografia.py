"""Extrae de la reconstrucción biográfica (docx) las entradas que mencionan a la Masa Coral
y las cruza con la curación manual (datos/curacion_biografia.csv).

Una 'entrada' es un párrafo con viñeta (suele empezar por la fecha) más los párrafos sin viñeta
que le siguen (programas, críticas), hasta la siguiente entrada o el siguiente año.
La fecha se lee del comienzo del texto; el año, del encabezado (o del propio texto a partir de 1936).
Salidas: resultados/biografia_actuaciones.csv  (solo las entradas que son actuaciones)
         resultados/biografia_entradas_descartadas.csv
"""
import re, zipfile, docx, pandas as pd
from docx.oxml.ns import qn
from config import *

def segmentar():
    d = docx.Document(str(FUENTE_BIOGRAFIA))
    paras = d.paragraphs
    es_enc = lambda p: p.style.name.startswith("Heading")
    es_ini = lambda p: p._p.pPr is not None and p._p.pPr.numPr is not None
    entradas, cur = [], None
    for i, p in enumerate(paras):
        if es_enc(p):
            if cur is not None: entradas.append((cur, i)); cur = None
        elif es_ini(p):
            if cur is not None: entradas.append((cur, i))
            cur = i
    if cur is not None: entradas.append((cur, len(paras)))
    return paras, entradas, es_enc

def notas_al_pie():
    x = zipfile.ZipFile(str(FUENTE_BIOGRAFIA)).read("word/footnotes.xml").decode()
    return {m[1]: re.sub(r"<[^>]+>", "", m[2]).strip()
            for m in re.finditer(r'<w:footnote [^>]*w:id="(-?\d+)"[^>]*>(.*?)</w:footnote>', x, re.S)}

def parsear_fecha(txt, anio):
    """Devuelve (año, mes, día) con None donde no hay dato."""
    t = txt.strip()
    m = re.match(r"^(\d{1,2})/(\d{2})/(\d{4})", t)                       # 12/04/1958
    if m: return int(m[3]), int(m[2]), int(m[1])
    m = re.match(r"^(\d{2})/(\d{4})", t)                                  # 04/1944
    if m: return int(m[2]), int(m[1]), None
    m = re.match(r"^(?:Antes del |Finales )?(\d{1,2})\??(?:\s*(?:o|-)\s*\d{1,2})?\s*\/\s*(\d{2})", t)  # 12 o 13/12, 29-30/05
    if m: return anio, int(m[2]), int(m[1])
    m = re.match(r"^(?:Finales\s+)?(\d{2})\s*[\(\.]", t)                  # 08(ag)., 06.
    if m: return anio, int(m[1]), None
    return anio, None, None

def main():
    paras, entradas, es_enc = segmentar()
    cabeceras = {i: p.text.strip() for i, p in enumerate(paras) if es_enc(p)}
    sel, fn = [], notas_al_pie()
    for s, e in entradas:
        txt = "\n".join(p.text for p in paras[s:e])
        # la nota al pie (fuente de prensa) también cuenta: su título puede nombrar a la Masa Coral
        for p in paras[s:e]:
            txt += "\n" + " ".join(fn.get(r.get(qn("w:id")), "") for r in p._p.iter(qn("w:footnoteReference")))
        if MASA.search(txt): sel.append((s, e))
    cur = pd.read_csv(DATOS / "curacion_biografia.csv", dtype=str, keep_default_na=False)
    assert len(cur) == len(sel), f"La curación tiene {len(cur)} filas y hay {len(sel)} entradas"
    filas = []
    for n, (s, e) in enumerate(sel, 1):
        c = cur[cur.n == str(n)].iloc[0]
        ant = [k for k in cabeceras if k < s]
        anio = int(cabeceras[max(ant)]) if ant else None
        cabecera = paras[s].text.strip()
        y, mth, d = parsear_fecha(cabecera, anio)
        if c.fecha_manual:
            partes = [int(x) for x in c.fecha_manual.split("-")]
            y, mth, d = partes[0], partes[1] if len(partes) > 1 else None, partes[2] if len(partes) > 2 else None
        filas.append(dict(n=n, idx_parrafo=s, anio=y, mes=mth, dia=d, actuacion=c.actuacion, tipo=c.tipo,
                          fiabilidad=c.fiabilidad, participacion=c.participacion, agrupaciones=c.agrupaciones,
                          id_tabla=c.id_tabla, n_conciertos=c.n_conciertos or "1", nota=c.nota,
                          texto=cabecera, n_parrafos=e - s))
    df = pd.DataFrame(filas)
    df[df.actuacion == "S"].to_csv(RESULTADOS / "biografia_actuaciones.csv", index=False, encoding="utf-8-sig")
    df[df.actuacion != "S"][["n", "anio", "texto", "nota"]].to_csv(RESULTADOS / "biografia_entradas_descartadas.csv", index=False, encoding="utf-8-sig")
    print(f"{len(sel)} entradas con Masa Coral: {(df.actuacion=='S').sum()} actuaciones, {(df.actuacion!='S').sum()} descartadas")
    # comprobación: fecha de la biografía = fecha de la tabla en los casos cruzados
    tab = pd.read_csv(RESULTADOS / "filas_obras.csv", dtype=str, keep_default_na=False).drop_duplicates("id_concierto")
    for _, r in df[(df.actuacion == "S") & (df.id_tabla != "")].iterrows():
        t = tab[tab.id_concierto == r.id_tabla].iloc[0]
        m = re.search(r"(\d{1,2})\D*/\s*(\d{1,2})", t.fecha)
        ok = (m and r.dia and int(m[1]) == r.dia and int(m[2]) == r.mes) or (r.dia is None)
        if not ok: print("  REVISAR fecha:", r.n, r.anio, r.mes, r.dia, "<->", t.id_concierto, t.anio, t.fecha)

if __name__ == "__main__":
    main()
