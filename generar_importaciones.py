"""Genera importaciones.html a partir de importaciones.json y plantilla_importaciones.html.
Uso: python3 -I generar_importaciones.py importaciones.json importaciones.html
No pongas en el JSON saldos, precios, el nombre del importador ni contactos: el repo es público."""
import json, sys, pathlib
datos = json.loads(pathlib.Path(sys.argv[1]).read_text(encoding="utf-8"))
aqui = pathlib.Path(__file__).resolve().parent
plantilla = (aqui / "plantilla_importaciones.html").read_text(encoding="utf-8")
js = json.dumps(datos, ensure_ascii=False).replace("</", "<\\/")
pathlib.Path(sys.argv[2]).write_text(plantilla.replace("/*IMP*/null", js, 1), encoding="utf-8")
