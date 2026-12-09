#!/usr/bin/env python3
"""Genera el reporte diario interactivo (HTML) para Rafa y José.

Uso:
  python3 generar_reporte.py pendientes.json index.html [--anterior snapshot.json] [--fecha AAAA-MM-DD] [--nota "titular"]

pendientes.json: filas del Google Sheet (primera fila = encabezados):
  #, Pendiente, Responsable, Prioridad, Estado, Tema, Detalle de la junta, Min. de la junta,
  Próximo paso (opcional), Última actualización (opcional)
--anterior: pendientes.json del reporte pasado, para "Movimientos" y las variaciones.
La página sale de plantilla.html (misma carpeta) con los datos incrustados.
"""
import argparse, datetime, json, pathlib

SHEET = "https://docs.google.com/spreadsheets/d/1a_VCwexm-mEngjJlptXGlP9BEHwxIYOvPPyY2t28ceE/edit"
GID = 64627215
DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto",
         "septiembre", "octubre", "noviembre", "diciembre"]
CAMPOS = {"#": "n", "Pendiente": "t", "Responsable": "r", "Prioridad": "p", "Estado": "e",
          "Tema": "g", "Detalle de la junta": "d", "Min. de la junta": "m",
          "Próximo paso": "x", "Última actualización": "u"}


def cargar(path):
    rows = json.load(open(path, encoding="utf-8"))
    head = [h.strip() for h in rows[0]]
    out = []
    for i, r in enumerate(rows[1:], start=2):
        r = list(r) + [""] * (len(head) - len(r))
        d = {CAMPOS[h]: str(v).strip() for h, v in zip(head, r) if h in CAMPOS}
        if not d.get("t"):
            continue
        d["r"] = d.get("r") or "Sin asignar"
        d["e"] = d.get("e") or "Pendiente"
        d["row"] = i
        out.append(d)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada"); ap.add_argument("salida")
    ap.add_argument("--anterior"); ap.add_argument("--fecha"); ap.add_argument("--nota", default="")
    a = ap.parse_args()
    f = datetime.date.fromisoformat(a.fecha) if a.fecha else datetime.date.today()
    T = cargar(a.entrada)
    prev = cargar(a.anterior) if a.anterior else None
    mov = []
    if prev is not None:
        pm = {t["n"]: t for t in prev}
        for t in T:
            p = pm.get(t["n"])
            if p is None:
                mov.append({"n": t["n"], "c": "Nuevo en la lista"})
            elif p["e"] != t["e"]:
                mov.append({"n": t["n"], "c": f'{p["e"]} → {t["e"]}'})
            elif (p.get("x") or "") != (t.get("x") or "") or (p.get("d") or "") != (t.get("d") or ""):
                mov.append({"n": t["n"], "c": "Nota actualizada"})
    data = {"items": T, "prev": prev, "mov": mov, "sheet": SHEET, "gid": GID, "nota": a.nota,
            "fecha": f"{DIAS[f.weekday()]} {f.day} de {MESES[f.month-1]} {f.year}"}
    js = json.dumps(data, ensure_ascii=False).replace("</", "<\\/")
    tpl = pathlib.Path(__file__).with_name("plantilla.html").read_text(encoding="utf-8")
    pathlib.Path(a.salida).write_text(tpl.replace("/*DATA*/null", js), encoding="utf-8")


if __name__ == "__main__":
    main()
