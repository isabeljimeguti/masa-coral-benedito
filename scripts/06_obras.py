"""Programas de los conciertos unificados -> ranking de obras.

Para cada concierto unificado se toma su programa de UNA sola fuente:
  - si el concierto está en la tabla (con o sin biografía): programa de la tabla (una fila por obra);
  - si solo está en la biografía: obras extraídas de la biografía (05_extraer_obras_biografia.py).
Así una obra no se cuenta dos veces por aparecer el mismo concierto en ambos documentos.
Una obra se cuenta una vez por concierto (aunque se interprete por partes).
Los títulos se unifican con datos/alias_obras.csv (variantes de escritura de la misma obra).
Salidas: resultados/obras_programas.csv, ranking_obras_global.csv, ranking_obras_por_tipo.csv, cobertura_programas.csv
"""
import re, pandas as pd
from collections import Counter
from config import *

GENERICOS = {"Cataluña","León","Galicia","Asturias","Vasconia","Andalucía","Salamanca","Soria","Murcia","Castilla","La Bañeza","Extremadura","Palencia","Madrid","Eanda y coro","Director","Obertura solemne"}

def clave(t):
    t2 = re.sub(r"\s*\([^)]*\)\s*$", "", t).strip() or t.strip("() ")
    return norm(re.sub(r"(?<=\w)-(?=\w)", "", t2))

def limpiar_compositor(c):
    c = re.sub(r"\s+", " ", c).strip(" .;,—-")
    return "" if (c in GENERICOS or len(c) < 3 or c.endswith(" J")) else c

def main():
    u = pd.read_csv(RESULTADOS / "conciertos_unificados.csv", dtype=str, keep_default_na=False)
    f = pd.read_csv(RESULTADOS / "filas_obras.csv", dtype=str, keep_default_na=False)
    ob = pd.read_csv(RESULTADOS / "obras_biografia.csv", dtype=str, keep_default_na=False)
    alias = pd.read_csv(DATOS / "alias_obras.csv", dtype=str, keep_default_na=False)
    reglas = [(re.compile(r.patron_clave), r.titulo_canonico, r.compositor_canonico) for r in alias.itertuples()]
    filas = []
    for r in u.itertuples():
        if r.id_tabla:
            for x in f[f.id_concierto == r.id_tabla].itertuples():
                if x.obra.strip(): filas.append((r.id, r.tipo, x.obra.split("\n")[0].strip(), x.compositor, "tabla"))
        elif r.n_biografia:
            for x in ob[ob.n_biografia == r.n_biografia].itertuples():
                filas.append((r.id, r.tipo, x.titulo, x.compositor, "biografía"))
    d = pd.DataFrame(filas, columns=["id_concierto", "tipo", "titulo_original", "compositor_original", "fuente_programa"])
    d["k"] = d.titulo_original.map(clave)
    tit, comp = [], []
    for r in d.itertuples():
        for rx, t, c in reglas:
            if rx.search(r.k): tit.append(t); comp.append(c); break
        else: tit.append(None); comp.append(None)
    d["titulo"], d["compositor"] = tit, comp
    # sin alias: título original sin paréntesis finales; compositor = el más frecuente entre sus apariciones
    sin = d.titulo.isna()
    d.loc[sin, "titulo"] = d[sin].titulo_original.str.replace(r"\s*\([^)]*\)\s*$", "", regex=True).str.strip(" «»“”\"").str.replace(r"(?<=\w)-(?=\w)", "", regex=True)
    d["clave_final"] = d.titulo.map(norm)
    cc = {}
    for kf, g in d[sin | (d.compositor == "")].groupby("clave_final"):
        vals = [limpiar_compositor(x) for x in g.compositor_original]
        vals = [v for v in vals if v]
        cc[kf] = Counter(vals).most_common(1)[0][0] if vals else ""
    d["compositor"] = [c if c else cc.get(k, "") for c, k in zip(d.compositor, d.clave_final)]
    d = d[d.titulo != "(ignorar)"]
    d = d.drop_duplicates(["id_concierto", "clave_final"])      # una vez por concierto
    d.drop(columns=["k"]).to_csv(RESULTADOS / "obras_programas.csv", index=False, encoding="utf-8-sig")

    def ranking(sub):
        g = sub.groupby("clave_final").agg(titulo=("titulo", lambda s: Counter(s).most_common(1)[0][0]),
                                           compositor=("compositor", lambda s: Counter([x for x in s if x]).most_common(1)[0][0] if any(s) else ""),
                                           n_conciertos=("id_concierto", "nunique")).reset_index(drop=True)
        return g.sort_values(["n_conciertos", "titulo"], ascending=[False, True]).reset_index(drop=True)
    glob = ranking(d); glob.to_csv(RESULTADOS / "ranking_obras_global.csv", index=False, encoding="utf-8-sig")
    por = []
    for tipo in ["Sola", "Con banda", "Con orquesta"]:
        r = ranking(d[d.tipo == tipo]); r.insert(0, "tipo", tipo); por.append(r)
    pd.concat(por).to_csv(RESULTADOS / "ranking_obras_por_tipo.csv", index=False, encoding="utf-8-sig")
    # cobertura: cuántos conciertos de cada tipo tienen programa detallado
    con = set(d.id_concierto)
    u["con_programa"] = u.id.isin(con)
    u["n"] = u.n_conciertos.astype(int)
    u["n_prog"] = u.n * u.con_programa
    cov = u.groupby("tipo").agg(conciertos=("n", "sum"), con_programa=("n_prog", "sum")).reset_index()
    cov.to_csv(RESULTADOS / "cobertura_programas.csv", index=False, encoding="utf-8-sig")
    print(cov.to_string()); print(len(d), "obras-concierto;", d.clave_final.nunique(), "obras distintas")
    print(glob.head(25).to_string())
    for tipo in ["Sola", "Con banda", "Con orquesta"]:
        print("==", tipo); print(ranking(d[d.tipo == tipo]).head(12).to_string())

if __name__ == "__main__":
    main()
