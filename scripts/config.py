"""Rutas y utilidades comunes a todos los scripts de análisis."""
import re, unicodedata
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
DATOS = BASE / "datos"
RESULTADOS = BASE / "resultados"
GRAFICOS = BASE / "graficos"
FUENTE_CONCIERTOS = DATOS / "CONCIERTOS PROGRAMAS DE MANO ARCHIVO.docx"

MASA = re.compile(r"masa\s+coral", re.I)

def norm(s: str) -> str:
    """Minúsculas, sin acentos ni signos, espacios simples (para comparar títulos)."""
    s = unicodedata.normalize("NFD", s.lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    return re.sub(r"\s+", " ", s).strip()

FUENTE_BIOGRAFIA = DATOS / "RECONSTRUCCIÓN BIOGRÁFICA - copia.docx"
CORAL = re.compile(r"masa\s+coral|\bcor(?:o|os|al|ales)\b|orfe[oó]n|orfeones|voces\s+blancas|capella", re.I)
