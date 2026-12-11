"""Lucio y la guía de ayuda en español."""
import ast
import json
import os
import sys
from pathlib import Path

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from freelasercut import i18n  # noqa: E402

i18n.set_language("en")

from freelasercut.lucio import motore, schede_en, schede_es, schede_it  # noqa: E402
from freelasercut.ui import help_texts, lucio_ui  # noqa: E402

loaded_spanish_without_switching_ui = i18n.language() == "en" and schede_es.SCHEDE[0]["titolo"] == "Grabar"
i18n.set_language("es")


def check(name, condition):
    print(("  OK  " if condition else "  KO  ") + name, flush=True)
    if not condition:
        raise AssertionError(name)


ES = json.load(open(os.path.join(ROOT, "freelasercut", "locale", "es.json"), encoding="utf-8"))
tree = ast.parse(open(os.path.join(ROOT, "freelasercut", "ui", "help_texts.py"), encoding="utf-8").read())
help_sources = set()
for node in ast.walk(tree):
    if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "tr" and node.args:
        try:
            value = ast.literal_eval(node.args[0])
        except (ValueError, TypeError):
            continue
        if isinstance(value, str):
            help_sources.add(value)

check("Todas las cadenas de ayuda tienen traducción española", help_sources <= ES.keys())
app_sources = set()
for source_path in Path(ROOT, "freelasercut").rglob("*.py"):
    source_tree = ast.parse(source_path.read_text(encoding="utf-8"))
    for node in ast.walk(source_tree):
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id == "tr" and node.args:
            try:
                value = ast.literal_eval(node.args[0])
            except (ValueError, TypeError):
                continue
            if isinstance(value, str):
                app_sources.add(value)
check("Todas las cadenas literales de la interfaz tienen traducción española", app_sources <= ES.keys())
check("Rótulos dinámicos de la guía contextual en español",
      all(ES.get(source) for source in ("Menu {0}", "Colonna «{0}»", "Opzioni", "Adesso: {0}")))
check("Lucio dispone del mismo archivo de temas que el italiano", [
    s["id"] for s in schede_es.SCHEDE
] == [s["id"] for s in schede_it.SCHEDE])
check("Cada tema conserva al menos el 60 % de sus formas de pregunta",
      all(len(es["domande"]) >= len(it["domande"]) * 0.6
          for es, it in zip(schede_es.SCHEDE, schede_it.SCHEDE)))
check("El archivo español no cambia el idioma de la interfaz al cargarse",
      loaded_spanish_without_switching_ui)
macro = next(s for s in schede_es.SCHEDE if s["id"] == "macro")
check("Las referencias de texto también se localizan al español",
      macro["titolo"] == ES["Macro…"] and ES["Macro…"] in macro["risposta"])
check("Preguntas de comandos y frases del panel están completas",
      set(schede_es.DOMANDE_COMANDI) == set(schede_it.DOMANDE_COMANDI)
      and set(schede_es.FRASI) == set(schede_en.FRASI))
check("Lucio está habilitado para español", "es" in motore.LINGUE)
check("La interfaz activa el asistente en español",
      lucio_ui.disponibile() and lucio_ui.LINGUE == motore.LINGUE)
check("Las respuestas de comandos se generan con la interfaz española",
      motore.Lucio([{"chiave": "save", "titolo": "Guardar", "dove": "Archivo", "tasti": "Ctrl+S",
                    "testo": "Guarda el proyecto."}], "es").rispondi("¿Dónde está Guardar?")[1][0]["risposta"]
      .startswith("Dónde: Archivo"))

workflow = open(os.path.join(ROOT, ".github", "workflows", "build-windows.yml"), encoding="utf-8").read()
check("El flujo manual compila y publica el instalador de Windows",
      "workflow_dispatch:" in workflow and "runs-on: windows-latest" in workflow
      and 'python-version: "3.14"' in workflow and "choco install nsis -y" in workflow
      and "python build/prepara_installer.py" in workflow and "makensis" in workflow
      and "actions/upload-artifact@v4" in workflow)
