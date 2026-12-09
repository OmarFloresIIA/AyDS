"""
Carga 20 registros de prueba variados (95% normales, 5% alertas) en SQLite
y opcionalmente en PostgreSQL local para visualizarlos en pgAdmin.

Uso desde Implementación/:
    python cargar_datos_prueba.py
    python cargar_datos_prueba.py --postgres --pg-pass TU_CONTRASENA
"""
import argparse
from datetime import datetime, timedelta
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "src")))

from rave_core import (
    EstadoMovimiento,
    RegistroAcceso,
    RepositorioHibridoSQLite,
    TipoAlerta,
    TipoEvento,
)

RUTA_SQLITE = os.path.join(os.path.dirname(__file__), "rave_demo.sqlite")


def generar_20_registros() -> list[RegistroAcceso]:
    """Genera 20 movimientos realistas: 19 autorizados (95%) y 1 en alerta (5%)."""
    base = datetime.now().replace(hour=7, minute=5, second=12, microsecond=0)

    datos = [
        # (minutos_despues, boleta, placa, evento, entrada, conf, estado, alerta)
        (0,   "2023630145", "M78KLP", TipoEvento.ENTRADA, "entradaJDB", 0.96, EstadoMovimiento.AUTORIZADO_AUTO, TipoAlerta.NINGUNA),
        (6,   "2021630412", "K45RTY", TipoEvento.ENTRADA, "entradaV",   0.98, EstadoMovimiento.AUTORIZADO_AUTO, TipoAlerta.NINGUNA),
        (11,  "2024630089", "G19BMX", TipoEvento.ENTRADA, "entradaJDB", 0.95, EstadoMovimiento.AUTORIZADO_AUTO, TipoAlerta.NINGUNA),
        (17,  "2022630771", "P88JKL", TipoEvento.ENTRADA, "entradaV",   0.94, EstadoMovimiento.AUTORIZADO_AUTO, TipoAlerta.NINGUNA),
        (23,  "2023630210", "A12BCD", TipoEvento.ENTRADA, "entradaJDB", 0.97, EstadoMovimiento.AUTORIZADO_AUTO, TipoAlerta.NINGUNA),
        (31,  "2022630534", "Z90XCV", TipoEvento.ENTRADA, "entradaJDB", 0.93, EstadoMovimiento.AUTORIZADO_AUTO, TipoAlerta.NINGUNA),
        (42,  "2024630318", "H34NMQ", TipoEvento.ENTRADA, "entradaV",   0.99, EstadoMovimiento.AUTORIZADO_AUTO, TipoAlerta.NINGUNA),
        (55,  "2021630890", "T56WXZ", TipoEvento.ENTRADA, "entradaJDB", 0.95, EstadoMovimiento.AUTORIZADO_AUTO, TipoAlerta.NINGUNA),
        (78,  "2023630602", "L21VBN", TipoEvento.ENTRADA, "entradaV",   0.92, EstadoMovimiento.AUTORIZADO_AUTO, TipoAlerta.NINGUNA),
        (95,  "2022630119", "R67FGH", TipoEvento.ENTRADA, "entradaJDB", 0.96, EstadoMovimiento.AUTORIZADO_AUTO, TipoAlerta.NINGUNA),
        # Salidas normales coincidentes (varios entrando en entradaJDB y saliendo por entradaV o viceversa)
        (210, "2023630145", "M78KLP", TipoEvento.SALIDA,  "entradaV",   0.97, EstadoMovimiento.AUTORIZADO_AUTO, TipoAlerta.NINGUNA),
        (245, "2021630412", "K45RTY", TipoEvento.SALIDA,  "entradaJDB", 0.96, EstadoMovimiento.AUTORIZADO_AUTO, TipoAlerta.NINGUNA),
        (280, "2024630089", "G19BMX", TipoEvento.SALIDA,  "entradaJDB", 0.94, EstadoMovimiento.AUTORIZADO_AUTO, TipoAlerta.NINGUNA),
        (315, "2022630771", "P88JKL", TipoEvento.SALIDA,  "entradaV",   0.95, EstadoMovimiento.AUTORIZADO_AUTO, TipoAlerta.NINGUNA),
        (350, "2023630210", "A12BCD", TipoEvento.SALIDA,  "entradaV",   0.98, EstadoMovimiento.AUTORIZADO_AUTO, TipoAlerta.NINGUNA),
        (385, "2022630534", "Z90XCV", TipoEvento.SALIDA,  "entradaJDB", 0.93, EstadoMovimiento.AUTORIZADO_AUTO, TipoAlerta.NINGUNA),
        (410, "2024630318", "H34NMQ", TipoEvento.SALIDA,  "entradaJDB", 0.96, EstadoMovimiento.AUTORIZADO_AUTO, TipoAlerta.NINGUNA),
        (430, "2023630602", "L21VBN", TipoEvento.SALIDA,  "entradaV",   0.95, EstadoMovimiento.AUTORIZADO_AUTO, TipoAlerta.NINGUNA),
        (445, "2022630119", "R67FGH", TipoEvento.SALIDA,  "entradaV",   0.97, EstadoMovimiento.AUTORIZADO_AUTO, TipoAlerta.NINGUNA),
        # 1 alerta (5% de 20): entró en entradaJDB con T56WXZ e intenta salir por entradaV con X99ZZZ
        (455, "2021630890", "X99ZZZ", TipoEvento.SALIDA,  "entradaV",   0.94, EstadoMovimiento.EN_ALERTA, TipoAlerta.DISCREPANCIA_PLACA),
    ]

    registros = []
    for idx, (mins, boleta, placa, ev, caseta, conf, est, al) in enumerate(datos, start=1):
        pref = "ent" if ev == TipoEvento.ENTRADA else "sal"
        registros.append(
            RegistroAcceso(
                boleta=boleta,
                placa=placa,
                tipo_evento=ev,
                caseta=caseta,
                fecha_hora=base + timedelta(minutes=mins),
                confianza_ocr=conf,
                estado=est,
                tipo_alerta=al,
                ruta_fotografia=f"capturas/{pref}_{idx:02d}_{placa}.jpg",
                sincronizado=True,
            )
        )
    return registros


def cargar_en_sqlite(registros: list[RegistroAcceso]) -> None:
    repo = RepositorioHibridoSQLite(RUTA_SQLITE)
    repo.conn.execute("DELETE FROM registros_acceso")
    repo.conn.execute("DELETE FROM sqlite_sequence WHERE name='registros_acceso'")
    repo.conn.commit()
    for reg in registros:
        repo.guardar(reg)
    print(f"[SQLite] ✔ Se cargaron {len(registros)} registros en: {RUTA_SQLITE}")


def cargar_en_postgres(registros: list[RegistroAcceso], host: str, port: int, dbname: str, user: str, password: str) -> None:
    try:
        import psycopg2
    except ImportError:
        print("[PostgreSQL] ✘ Falta instalar el conector. Ejecuta: pip install psycopg2-binary")
        return

    conn = psycopg2.connect(host=host, port=port, dbname=dbname, user=user, password=password)
    cur = conn.cursor()
    cur.execute(
        """
        CREATE TABLE IF NOT EXISTS registros_acceso (
            id_registro SERIAL PRIMARY KEY,
            boleta VARCHAR(10) NOT NULL,
            placa VARCHAR(10) NOT NULL,
            tipo_evento VARCHAR(10) NOT NULL,
            fecha_hora TIMESTAMP NOT NULL,
            confianza_ocr REAL NOT NULL,
            estado VARCHAR(20) NOT NULL,
            tipo_alerta VARCHAR(25) NOT NULL,
            ruta_fotografia VARCHAR(255),
            id_guardia_resolucion VARCHAR(20),
            motivo_resolucion VARCHAR(200),
            sincronizado BOOLEAN NOT NULL DEFAULT TRUE
        )
        """
    )
    cur.execute("TRUNCATE TABLE registros_acceso RESTART IDENTITY")
    for reg in registros:
        cur.execute(
            """
            INSERT INTO registros_acceso (
                boleta, placa, tipo_evento, fecha_hora, confianza_ocr,
                estado, tipo_alerta, ruta_fotografia, id_guardia_resolucion,
                motivo_resolucion, sincronizado
            ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
            """,
            (
                reg.boleta,
                reg.placa,
                reg.tipo_evento.value,
                reg.fecha_hora,
                reg.confianza_ocr,
                reg.estado.value,
                reg.tipo_alerta.value,
                reg.ruta_fotografia,
                reg.id_guardia_resolucion,
                reg.motivo_resolucion,
                reg.sincronizado,
            ),
        )
    conn.commit()
    cur.close()
    conn.close()
    print(f"[PostgreSQL] ✔ Se cargaron {len(registros)} registros en la base '{dbname}' (listo para ver en pgAdmin).")


def main() -> None:
    parser = argparse.ArgumentParser(description="Carga 20 registros de prueba (95% OK / 5% alerta) para RAVE.")
    parser.add_argument("--postgres", action="store_true", help="También cargar los datos en PostgreSQL local (pgAdmin).")
    parser.add_argument("--pg-host", default="localhost")
    parser.add_argument("--pg-port", type=int, default=5432)
    parser.add_argument("--pg-db", default="bd_rave")
    parser.add_argument("--pg-user", default="postgres")
    parser.add_argument("--pg-pass", default=os.environ.get("PGPASSWORD", ""))
    args = parser.parse_args()

    registros = generar_20_registros()
    cargar_en_sqlite(registros)

    if args.postgres:
        if not args.pg_pass:
            args.pg_pass = input(f"Contraseña de PostgreSQL para '{args.pg_user}': ")
        cargar_en_postgres(registros, args.pg_host, args.pg_port, args.pg_db, args.pg_user, args.pg_pass)


if __name__ == "__main__":
    main()
