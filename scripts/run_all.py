"""Ejecuta todo el análisis en orden. Uso:  python3 run_all.py   (desde la carpeta scripts)"""
import runpy, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parent))
for s in ["01_extraer_conciertos", "02_clasificar_conciertos", "03_extraer_biografia", "04_unificar_conciertos",
          "05_extraer_obras_biografia", "06_obras", "07_graficos", "08_informe_word"]:
    print(f"\n=== {s} ===")
    runpy.run_path(str(Path(__file__).parent / f"{s}.py"), run_name="__main__")
