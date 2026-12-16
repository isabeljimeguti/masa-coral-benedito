"""Selecciona los conciertos con la Masa Coral de Madrid y los clasifica:
   Sola | Con banda | Con orquesta | Acto en la sede (invitaciones).
Además extrae las agrupaciones que colaboran con ella.

Se usa el texto de 'agrupación', 'notas' y 'observaciones' (no los títulos de obras).
datos/clasificacion_manual.csv corrige los casos que el texto no resuelve; se puede editar.
Salidas: resultados/conciertos_masa_coral.csv
"""
import re, pandas as pd
from config import *

ORQ = re.compile(r"orquest|\bor\b|\bor\.|\borq\b|\bsu orquesta\b", re.I)
BAN = re.compile(r"\bbandas?\b", re.I)

# (nombre canónico, patrón) — se evalúa sobre agrupación + observaciones
AGRUPACIONES = [
    ("Banda Municipal de Madrid",          r"banda municipal"),
    ("Banda Republicana",                  r"banda republicana"),
    ("Bandas militares (regimientos)",     r"bandas militares|bandas de los regimientos"),
    ("Orquesta Benedito",                  r"or(?:questa|\.)\s*benedito|orquesta bendito"),
    ("Orquesta del Teatro Real",           r"orquesta del real"),
    ("Orquesta Sinfónica de Madrid",       r"sinf[oó]nica(?: de)? madrid|orquesta arbos|or\.\s*arbos|maestro arbos"),
    ("Orquesta Sinfónica (sin especificar)", r"sinf[oó]nica(?!(?: de)? madrid)"),
    ("Orquesta Clásica de Madrid",         r"or(?:questa|\.)\s*cl[aá]sica"),
    ("Orquesta Filarmónica de Madrid",     r"filarm[oó]nica"),
    ("Orquesta Nacional",                  r"or(?:questa|\.)\s*nacional"),
    ("Orquesta de Cámara de Cádiz",        r"c[aá]mara de c[aá]diz"),
    ("Orquesta de cámara (sin especificar)", r"or[,.]?\s*c[aá]m"),
    ("Orquesta de Educación y Descanso",   r"or\.\s*educaci[oó]n y descanso"),
    ("Orquesta propia de la Masa Coral",   r"masa coral de madrid y su orquesta|y su orquesta"),
    ("Coros Gallegos Rosalía de Castro",   r"coros gallegos"),
    ("Trío Hispano-Húngaro",               r"tr[ií]o hispano"),
    ("Niños del Instituto-Escuela",        r"\bi-e\b"),
]

def evidencia(g):
    return " ".join(g.agrupacion) + " " + " ".join(g.observaciones.iloc[:1]) + " " + " ".join(g.notas)

def main():
    df = pd.read_csv(RESULTADOS / "filas_obras.csv", dtype=str, keep_default_na=False)
    man = pd.read_csv(DATOS / "clasificacion_manual.csv", dtype=str).set_index("id_concierto")
    filas = []
    for cid, g in df.groupby("id_concierto", sort=False):
        todo = " ".join((g.obra + " " + g.notas + " " + g.agrupacion + " " + g.observaciones + " " + g.compositor))
        if not MASA.search(todo): continue
        ev = evidencia(g)
        orq, ban = bool(ORQ.search(ev)), bool(BAN.search(ev))
        tipo = "Con banda y orquesta" if orq and ban else "Con orquesta" if orq else "Con banda" if ban else "Sola"
        fiab, motivo = "segura", "Detectado en el texto de la tabla"
        if cid in man.index:
            tipo, fiab, motivo = man.loc[cid, ["tipo", "fiabilidad", "motivo"]]
        ev2 = " ".join(g.agrupacion) + " " + g.observaciones.iloc[0]
        grupos = [n for n, p in AGRUPACIONES if re.search(p, ev2, re.I)]
        if tipo == "Con orquesta" and not any(x.startswith("Orquesta") for x in grupos):
            grupos.append("Orquesta (sin especificar)")
        if tipo == "Con banda" and not any(x.startswith("Banda") for x in grupos):
            grupos.append("Banda (sin especificar)")
        filas.append(dict(id_concierto=cid, anio=g.anio.iloc[0], fecha=g.fecha.iloc[0], tipo=tipo,
                          fiabilidad=fiab, motivo=motivo, agrupaciones="; ".join(grupos),
                          n_obras=len(g), observaciones=g.observaciones.iloc[0].replace("\n", " ")))
    out = pd.DataFrame(filas)
    out.to_csv(RESULTADOS / "conciertos_masa_coral.csv", index=False, encoding="utf-8-sig")
    print(out.tipo.value_counts().to_string())
    print(out[["id_concierto","anio","fecha","tipo","fiabilidad","agrupaciones"]].to_string())

if __name__ == "__main__":
    main()
