"""
Consulta rápida en consola de la base de datos local SQLite de RAVE.
Muestra todos los registros, resumen de alertas (%) y permite filtrar por boleta o alertas.

Uso desde Implementación/:
    python consultar_bd.py
    python consultar_bd.py --alertas
    python consultar_bd.py --boleta 2023630145
"""
import argparse
import os
import sqlite3

RUTA_SQLITE = os.path.join(os.path.dirname(__file__), "rave_demo.sqlite")


def main() -> None:
    parser = argparse.ArgumentParser(description="Consulta registros guardados en rave_demo.sqlite (panel terminal Administrador).")
    parser.add_argument("--alertas", action="store_true", help="Mostrar únicamente registros con alerta.")
    parser.add_argument("--boleta", default="", help="Filtrar por número de boleta.")
    parser.add_argument("--entrada", default="", help="Filtrar por acceso (ej. entradaJDB o entradaV).")
    args = parser.parse_args()

    if not os.path.exists(RUTA_SQLITE):
        print("Aún no existe rave_demo.sqlite. Ejecuta primero: python cargar_datos_prueba.py")
        return

    conn = sqlite3.connect(RUTA_SQLITE)
    cur = conn.cursor()

    cur.execute("SELECT COUNT(*), SUM(CASE WHEN estado = 'EN_ALERTA' THEN 1 ELSE 0 END) FROM registros_acceso")
    total, alertas = cur.fetchone()
    alertas = alertas or 0
    ok = total - alertas
    pct_alerta = (alertas / total * 100) if total else 0.0

    print("\n" + "=" * 106)
    print(f"  BASE DE DATOS RAVE (SQLite) | Total: {total} | Normales: {ok} ({100-pct_alerta:.1f}%) | Alertas: {alertas} ({pct_alerta:.1f}%)")
    print("=" * 106)

    query = """
        SELECT id_registro, fecha_hora, caseta, boleta, placa, tipo_evento, confianza_ocr, estado, tipo_alerta
        FROM registros_acceso
    """
    filtros = []
    params = []
    if args.alertas:
        filtros.append("estado = 'EN_ALERTA'")
    if args.boleta:
        filtros.append("boleta = ?")
        params.append(args.boleta.strip())
    if args.entrada:
        filtros.append("caseta = ?")
        params.append(args.entrada.strip())
    if filtros:
        query += " WHERE " + " AND ".join(filtros)
    query += " ORDER BY id_registro DESC"

    cur.execute(query, params)
    filas = cur.fetchall()
    print(f"  {'ID':<4} {'FECHA / HORA':<19} {'ENTRADA':<12} {'BOLETA':<12} {'PLACA':<8} {'EVENTO':<8} {'OCR':<5} {'ESTADO':<16} {'ALERTA'}")
    print("  " + "-" * 102)
    for f in filas:
        fh = f[1].replace("T", " ")[:19]
        print(f"  {f[0]:<4} {fh:<19} {f[2]:<12} {f[3]:<12} {f[4]:<8} {f[5]:<8} {f[6]*100:>3.0f}%  {f[7]:<16} {f[8]}")
    conn.close()


if __name__ == "__main__":
    main()
