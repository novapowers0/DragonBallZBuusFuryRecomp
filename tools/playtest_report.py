"""Summarize local human playtest reports for one ZIP. Never grants release approval."""
import argparse
import csv
from datetime import datetime
import hashlib
from pathlib import Path
import re

FIELDS = "inicio fin jugador equipo zip_sha256 tipo rom perfil capitulo inicio_zona fin_zona control audio guardado_recargado resultado evidencia".split()


def summarize(rows, sha, now):
    players, machines, dates, issues, campaigns = set(), set(), [], [], set()
    for line, row in enumerate(rows, 2):
        def check(value, message):
            if not value:
                raise ValueError(f"Fila {line} — {message}")

        check(all((row.get(k) or "").strip() for k in FIELDS), "faltan campos")
        check(row["zip_sha256"].lower() == sha, "otra compilación")
        check(row["tipo"] in ("humano", "bot", "secuencia"), "tipo desconocido")
        check(row["rom"] in ("ES", "USA") and row["perfil"] in ("Fiel", "Mejorado"), "ROM o perfil")
        check(row["resultado"] in ("ok", "incidencia", "bloqueo"), "resultado")
        for key in ("audio", "guardado_recargado"):
            check(row[key] in ("ok", "fallo", "pendiente"), key)
        for key in ("jugador", "equipo"):
            check(re.fullmatch(r"[a-zA-Z0-9_-]{1,24}", row[key]), "usar identificadores anónimos")
        start, end = [datetime.fromisoformat(row[k]) for k in ("inicio", "fin")]
        check(start.utcoffset() is not None and end.utcoffset() is not None, "falta zona horaria")
        check(start < end <= now, "intervalo inválido o futuro")
        if row["resultado"] != "ok" or "fallo" in (row["audio"], row["guardado_recargado"]):
            issues.append(line)
        if row["tipo"] == "humano":
            players.add(row["jugador"].lower())
            machines.add(row["equipo"].lower())
            dates.extend((start, end))
            campaigns.add((row["rom"], row["perfil"]))
    span = (max(dates) - min(dates)).days if dates else 0
    return {"jugadores": len(players), "equipos": len(machines), "dias_transcurridos": span,
            "combinaciones_con_sesion_humana": sorted(campaigns), "filas_para_revisar": issues}


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("package", type=Path)
    cli.add_argument("sessions", type=Path)
    args = cli.parse_args()
    with args.package.open("rb") as stream:
        sha = hashlib.file_digest(stream, "sha256").hexdigest()
    with args.sessions.open(encoding="utf-8-sig", newline="") as stream:
        rows = csv.DictReader(stream, delimiter=";")
        if rows.fieldnames != FIELDS:
            raise ValueError("Cabecera incorrecta")
        report = summarize(rows, sha, datetime.now().astimezone())
    print(sha)
    for k, v in report.items():
        print(k, v)
    print("Revisar manualmente las evidencias, continuidad de las campañas y cierre de incidencias.")


if __name__ == "__main__":
    main()

