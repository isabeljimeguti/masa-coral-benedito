"""Une los conciertos de la tabla y los de la biografía SIN contarlos dos veces.

- Tabla: conciertos con la Masa Coral (resultados/conciertos_masa_coral.csv).
- Biografía: actuaciones (resultados/biografia_actuaciones.csv).
- Cruce: la columna 'id_tabla' de datos/curacion_biografia.csv indica qué entrada de la biografía
  es el mismo concierto que uno de la tabla (verificado por fecha y descripción). Si hay cruce,
  se cuenta UN solo concierto (fuente = 'tabla y biografía') y se conserva la clasificación de la tabla.
- No se cuentan: actos en la sede donde el coro no actúa y conciertos 'No celebrado'.
Salida: resultados/conciertos_unificados.csv
"""
import re, pandas as pd
from config import *

def fecha_tabla(f):
    nums = re.findall(r"\d{1,2}", f)
    dia = int(nums[0]) if len(nums) >= 2 else None
    mes = int(nums[-1]) if len(nums) >= 2 else None
    return dia, mes

def main():
    t = pd.read_csv(RESULTADOS / "conciertos_masa_coral.csv", dtype=str, keep_default_na=False)
    b = pd.read_csv(RESULTADOS / "biografia_actuaciones.csv", dtype=str, keep_default_na=False)
    excl = t[t.tipo.isin(["Acto en la sede", "No celebrado"])]
    t = t[~t.tipo.isin(["Acto en la sede", "No celebrado"])]
    cruzadas = {r.id_tabla: r for r in b.itertuples() if r.id_tabla}
    filas = []
    for r in t.itertuples():
        dia, mes = fecha_tabla(r.fecha)
        anio = int(r.anio) if r.anio.isdigit() else None
        br = cruzadas.get(r.id_concierto)
        fuente = "tabla y biografía" if br is not None else "solo tabla"
        grupos = r.agrupaciones
        if br is not None and br.agrupaciones:     # se completan las agrupaciones con las de la biografía
            g = [x.strip() for x in grupos.split(";") if x.strip()]
            for x in br.agrupaciones.split(";"):
                x = x.strip()
                if x and x not in g and not (x.startswith("Orquesta") and any(y.startswith("Orquesta") and y != "Orquesta (sin especificar)" for y in g)): g.append(x)
            g = [x for x in g if not (x.endswith("(sin especificar)") and len(g) > 1)]
            if any(x.startswith("Orquesta") and x != "Orquesta propia de la Masa Coral" for x in g):
                g = [x for x in g if x != "Orquesta propia de la Masa Coral"]    # la biografía da el nombre concreto
            grupos = "; ".join(g)
            if br.tipo != r.tipo:
                print(f"  AVISO tipo distinto: tabla {r.id_concierto} ({r.tipo}) vs biografía n={br.n} ({br.tipo}); se conserva la tabla")
        filas.append(dict(anio=anio, mes=mes, dia=dia, fecha_texto=f"{r.fecha}/{r.anio}", tipo=r.tipo, fiabilidad=r.fiabilidad,
                          participacion="conjunta", agrupaciones=grupos, n_conciertos=1, fuente=fuente,
                          id_tabla=r.id_concierto, n_biografia=br.n if br is not None else "", nota=r.motivo if r.fiabilidad != "segura" else ""))
    for r in b.itertuples():
        if r.id_tabla: continue
        mes = int(float(r.mes)) if r.mes not in ("", "nan") else None
        dia = int(float(r.dia)) if r.dia not in ("", "nan") else None
        ft = "/".join(str(x) for x in [dia, mes, r.anio] if x not in (None, ""))
        filas.append(dict(anio=int(float(r.anio)), mes=mes, dia=dia, fecha_texto=ft, tipo=r.tipo, fiabilidad=r.fiabilidad,
                          participacion=r.participacion, agrupaciones=r.agrupaciones, n_conciertos=int(r.n_conciertos),
                          fuente="solo biografía", id_tabla="", n_biografia=r.n, nota=r.nota))
    u = pd.DataFrame(filas).sort_values(["anio", "mes", "dia"], na_position="last").reset_index(drop=True)
    for c in ("anio", "mes", "dia"): u[c] = u[c].astype("Int64")
    u.insert(0, "id", range(1, len(u) + 1))
    u.to_csv(RESULTADOS / "conciertos_unificados.csv", index=False, encoding="utf-8-sig")
    excl.to_csv(RESULTADOS / "conciertos_tabla_excluidos.csv", index=False, encoding="utf-8-sig")
    print(f"Unificados: {len(u)} registros ({u.n_conciertos.sum()} conciertos). Fuentes:")
    print(u.groupby("fuente").n_conciertos.sum().to_string())
    print(u.groupby("tipo").n_conciertos.sum().to_string())
    print("Excluidos de la tabla:", len(excl))
    # control anti-duplicados: dos registros con el mismo año/mes/día
    dup = u[u.dia.notna()].groupby(["anio", "mes", "dia"]).filter(lambda g: len(g) > 1)
    if len(dup): print("Misma fecha en varios registros (comprobar que son conciertos distintos):\n", dup[["id","fecha_texto","tipo","fuente","agrupaciones"]].to_string())

if __name__ == "__main__":
    main()
