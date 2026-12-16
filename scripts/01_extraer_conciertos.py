"""Lee la tabla de conciertos (docx) y la guarda como CSV, una fila por obra,
agrupando las filas en conciertos (id_concierto).

Un concierto = filas consecutivas con el mismo año y fecha. Se abre un concierto
nuevo si cambia la fecha o si cambia el texto de 'observaciones'.
Salida: resultados/filas_obras.csv
"""
import docx, pandas as pd
from config import FUENTE_CONCIERTOS, RESULTADOS

def leer_filas():
    t = docx.Document(str(FUENTE_CONCIERTOS)).tables[0]
    filas = []
    for r in t.rows:
        celdas, previa = [], None
        for c in r.cells:               # las celdas combinadas se repiten: se descartan
            if c._tc is previa: continue
            previa = c._tc
            celdas.append(c.text.strip())
        filas.append(celdas)
    return filas[2:]                    # fila 0 = título, fila 1 = cabecera

def main():
    out, anio, actual, cid = [], None, None, 0
    for f in leer_filas():
        f += [""] * (7 - len(f))
        if f[0]: anio = f[0]
        fecha, obs = f[1], f[6]
        nuevo = (actual is None or anio != actual["anio"]
                 or (fecha and fecha != actual["fecha"])
                 or (obs and actual["obs"] and obs != actual["obs"]))
        if nuevo:
            cid += 1
            actual = dict(anio=anio, fecha=fecha, obs=obs)
        elif obs and not actual["obs"]:
            actual["obs"] = obs
        out.append(dict(id_concierto=cid, anio=anio, fecha=actual["fecha"], compositor=f[2],
                        obra=f[3], notas=f[4], agrupacion=f[5], observaciones=obs))
    df = pd.DataFrame(out)
    # las observaciones del concierto se rellenan en todas sus filas
    df["observaciones"] = df.groupby("id_concierto")["observaciones"].transform(lambda s: next((x for x in s if x), ""))
    RESULTADOS.mkdir(exist_ok=True)
    df.to_csv(RESULTADOS / "filas_obras.csv", index=False, encoding="utf-8-sig")
    print(f"{len(df)} filas, {df.id_concierto.nunique()} conciertos -> resultados/filas_obras.csv")

if __name__ == "__main__":
    main()
