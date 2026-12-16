"""Extrae, de los conciertos que SOLO están en la biografía, los títulos de obras de los programas
(texto libre). Es una extracción automática de candidatos: se toman los títulos entre comillas
de los párrafos que son líneas de programa («Primera parte…», «“Título”, Compositor…»,
«Programa:/Repertorio:»). La revisión manual se aplica en datos/obras_biografia_correcciones.csv
(eliminar / renombrar / añadir) y el resultado es resultados/obras_biografia.csv.
Los conciertos que también están en la tabla NO se leen aquí (su programa viene ya de la tabla),
para no contar dos veces las mismas obras.
"""
import re, importlib, pandas as pd
from config import *

bio = importlib.import_module("03_extraer_biografia")
Q = re.compile(r'[“«"\']{1,2}([^”»"]{3,100}?)[”»"\']{1,2}')
PARTE = re.compile(r'^\s*(primera|segunda|tercera|cuarta|quinta)\s+parte|^\s*(I|II|III|IV|V|\d)[\.\-]\s|^\s*[“«"]', re.I)
COMPOSITOR = re.compile(r'^[\s\)]*(?:\([^)]{0,60}\))?[\s,\.\-—]*(?:de [^,;"]{2,40}?,\s*)?([A-ZÁÉÍÓÚ][A-Za-zÁÉÍÓÚáéíóúñüÑ’\'\.\- ]{2,28}?)\s*(?:[;\.,\(—:]|$)')

def candidatos():
    paras, entradas, _ = bio.segmentar()
    fin = {s: e for s, e in entradas}
    b = pd.read_csv(RESULTADOS / "biografia_actuaciones.csv", dtype=str, keep_default_na=False)
    b = b[b.id_tabla == ""]
    filas = []
    for r in b.itertuples():
        s = int(r.idx_parrafo)
        for i in range(s, fin[s]):
            t = paras[i].text
            if i == s:
                m = re.search(r'(?:Programa|Repertorio)\s*:\s*(.+)$', t, re.S | re.I)
                if not m: continue
                t = m.group(1)
            elif not PARTE.match(t) or len(t) > 1500:
                continue
            for q in Q.finditer(t):
                titulo = re.sub(r'^(?:primera|segunda|tercera)\s+parte[\.\-—\s]*(?:[IVX]+\.\s*)?', '', q.group(1).strip(), flags=re.I)
                if len(titulo.split()) > 9: continue
                resto = t[q.end(): q.end() + 90]
                c = COMPOSITOR.match(resto)
                filas.append(dict(n_biografia=r.n, anio=r.anio, tipo=r.tipo, titulo=titulo, compositor=c.group(1).strip() if c else ""))
    return pd.DataFrame(filas)

def main():
    c = candidatos()
    c.to_csv(RESULTADOS / "obras_biografia_candidatas.csv", index=False, encoding="utf-8-sig")
    corr_f = DATOS / "obras_biografia_correcciones.csv"
    if corr_f.exists():
        corr = pd.read_csv(corr_f, dtype=str, keep_default_na=False)
        # accion: eliminar (n_biografia, titulo) | renombrar (-> titulo_nuevo, compositor_nuevo) | anadir
        for r in corr.itertuples():
            if r.accion == "anadir":
                c = pd.concat([c, pd.DataFrame([dict(n_biografia=r.n_biografia, anio="", tipo="", titulo=r.titulo_nuevo, compositor=r.compositor_nuevo)])])
            else:
                m = (c.n_biografia == r.n_biografia) & (c.titulo == r.titulo)
                if r.accion == "eliminar": c = c[~m]
                elif r.accion == "renombrar":
                    c.loc[m, "titulo"] = r.titulo_nuevo
                    if r.compositor_nuevo: c.loc[m, "compositor"] = r.compositor_nuevo
    meta = pd.read_csv(RESULTADOS / "biografia_actuaciones.csv", dtype=str, keep_default_na=False)[["n", "anio", "tipo"]].rename(columns={"n": "n_biografia", "anio": "a", "tipo": "t"})
    c = c.drop(columns=["anio", "tipo"]).merge(meta, on="n_biografia", how="left").rename(columns={"a": "anio", "t": "tipo"})
    c.to_csv(RESULTADOS / "obras_biografia.csv", index=False, encoding="utf-8-sig")
    print(len(c), "obras en", c.n_biografia.nunique(), "conciertos de la biografía")

if __name__ == "__main__":
    main()
