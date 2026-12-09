"""
Monitor automático de archivo CSV generado por Barcode to PC para RAVE.
Cada vez que escaneas una credencial desde tu teléfono y Barcode to PC agrega
una fila al CSV, este programa detecta la boleta automáticamente, decide si es
ENTRADA o SALIDA, aplica las reglas de rave_core.py y guarda al instante en
SQLite (y opcionalmente en PostgreSQL local para verlo en vivo en pgAdmin).

Uso desde Implementación/:
    python monitor_csv.py "C:\\ruta\\al\\archivo.csv"
    python monitor_csv.py "C:\\ruta\\al\\archivo.csv" --postgres --pg-pass TU_CONTRASENA
    python monitor_csv.py "C:\\ruta\\al\\archivo.csv" --simular-alerta
"""
import argparse
import csv
import hashlib
import os
import re
import sys
import time

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "src")))

from rave_core import (
    ControladorAccesoRAVE,
    EstadoMovimiento,
    RepositorioHibridoSQLite,
    ResultadoOCR,
    TipoEvento,
)
from alerta_ui import mostrar_ventana_alerta

os.system("")
VERDE = "\033[92m"
ROJO = "\033[91m"
AMARILLO = "\033[93m"
AZUL = "\033[96m"
NEGRITA = "\033[1m"
RESET = "\033[0m"

RUTA_SQLITE = os.path.join(os.path.dirname(__file__), "rave_demo.sqlite")
PATRON_BOLETA_EN_FILA = re.compile(r"\b(\d{10}|PE\d{8}|PP\d{8})\b", re.IGNORECASE)


class OCRSimuladoAuto:
    """Simulador determinista de placa para demostración automática sin cámara OCR."""
    def __init__(self, placa: str, confianza: float = 0.96) -> None:
        self.placa = placa
        self.confianza = confianza

    def extraer_placa(self, ruta_imagen: str) -> ResultadoOCR:
        return ResultadoOCR(
            placa=self.placa,
            confianza=self.confianza,
            ruta_imagen=ruta_imagen,
            tiempo_ms=340.0,
        )


def placa_para_boleta(boleta: str) -> str:
    """Genera una placa consistente (ej. M48KLP) para cada boleta en la demo."""
    digest = hashlib.md5(boleta.encode("utf-8")).hexdigest().upper()
    letras = [c for c in digest if c.isalpha()] or ["M", "K", "L", "P"]
    digitos = [c for c in digest if c.isdigit()] or ["7", "8"]
    return f"{letras[0]}{digitos[0]}{digitos[1 % len(digitos)]}{letras[1 % len(letras)]}{letras[2 % len(letras)]}{letras[3 % len(letras)]}"


def extraer_boleta_de_fila(fila: list[str]) -> str | None:
    for celda in fila:
        m = PATRON_BOLETA_EN_FILA.search(celda.strip())
        if m:
            return m.group(1).upper()
    return None


def guardar_en_postgres(pg_conn, reg) -> int | None:
    if pg_conn is None:
        return None
    cur = pg_conn.cursor()
    cur.execute(
        """
        INSERT INTO registros_acceso (
            boleta, placa, tipo_evento, fecha_hora, confianza_ocr,
            estado, tipo_alerta, ruta_fotografia, id_guardia_resolucion,
            motivo_resolucion, sincronizado
        ) VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        RETURNING id_registro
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
    pg_id = cur.fetchone()[0]
    pg_conn.commit()
    cur.close()
    return pg_id


def actualizar_resolucion_postgres(
    pg_conn,
    pg_id: int | None,
    autorizado: bool,
    id_guardia: str,
    motivo: str,
    placa_corregida: str | None,
) -> None:
    if pg_conn is None or pg_id is None:
        return
    nuevo_estado = "AUTORIZADO_MANUAL" if autorizado else "DENEGADO_MANUAL"
    cur = pg_conn.cursor()
    if placa_corregida:
        cur.execute(
            """
            UPDATE registros_acceso
            SET estado = %s, id_guardia_resolucion = %s, motivo_resolucion = %s, placa = %s
            WHERE id_registro = %s
            """,
            (nuevo_estado, id_guardia, motivo, placa_corregida, pg_id),
        )
    else:
        cur.execute(
            """
            UPDATE registros_acceso
            SET estado = %s, id_guardia_resolucion = %s, motivo_resolucion = %s
            WHERE id_registro = %s
            """,
            (nuevo_estado, id_guardia, motivo, pg_id),
        )
    pg_conn.commit()
    cur.close()


def conectar_postgres(host: str, port: int, dbname: str, user: str, password: str):
    try:
        import psycopg2
    except ImportError:
        print(f"{ROJO}[PostgreSQL] Falta psycopg2-binary. Ejecuta: pip install psycopg2-binary{RESET}")
        return None
    conn = psycopg2.connect(host=host, port=port, dbname=dbname, user=user, password=password)
    print(f"{VERDE}[PostgreSQL] ✔ Conectado a '{dbname}' en {host}:{port} (visible en vivo en pgAdmin).{RESET}")
    return conn


def leer_filas_csv(ruta_csv: str) -> list[list[str]]:
    if not os.path.exists(ruta_csv):
        return []
    with open(ruta_csv, "r", encoding="utf-8-sig", errors="ignore", newline="") as f:
        return [fila for fila in csv.reader(f) if any(c.strip() for c in fila)]


def main() -> None:
    parser = argparse.ArgumentParser(description="Vigila el CSV de Barcode to PC y procesa accesos RAVE en vivo.")
    parser.add_argument(
        "csv_path",
        nargs="?",
        default=os.path.join(os.path.dirname(__file__), "escaneos_barcode.csv"),
        help="Ruta del archivo .csv que escribe Barcode to PC.",
    )
    parser.add_argument("--caseta", default="CASETA-01", help="ID de la caseta que opera este monitor (ej. CASETA-01 o CASETA-02).")
    parser.add_argument("--simular-alerta", action="store_true", help="Fuerza una placa distinta en SALIDA para demostrar DISCREPANCIA_PLACA.")
    parser.add_argument("--postgres", action="store_true", help="Guardar también en vivo en PostgreSQL (pgAdmin).")
    parser.add_argument("--pg-host", default="localhost")
    parser.add_argument("--pg-port", type=int, default=5432)
    parser.add_argument("--pg-db", default="bd_rave")
    parser.add_argument("--pg-user", default="postgres")
    parser.add_argument("--pg-pass", default=os.environ.get("PGPASSWORD", ""))
    args = parser.parse_args()

    repo = RepositorioHibridoSQLite(RUTA_SQLITE)
    pg_conn = None
    if args.postgres:
        if not args.pg_pass:
            args.pg_pass = input(f"Contraseña de PostgreSQL para '{args.pg_user}': ")
        pg_conn = conectar_postgres(args.pg_host, args.pg_port, args.pg_db, args.pg_user, args.pg_pass)

    # Crear CSV vacío si todavía no existe para facilitar pruebas
    if not os.path.exists(args.csv_path):
        with open(args.csv_path, "w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerow(["codigo", "fecha_hora"])

    filas_procesadas = len(leer_filas_csv(args.csv_path))

    print(f"\n{AZUL}{NEGRITA}" + "=" * 70)
    print("   MONITOR AUTOMÁTICO RAVE — ESCUCHANDO CSV DE BARCODE TO PC")
    print("=" * 70 + f"{RESET}")
    print(f"  Archivo CSV vigilado : {args.csv_path}")
    print(f"  Caseta activa        : {args.caseta.upper()}")
    print(f"  Base local SQLite    : {RUTA_SQLITE}")
    print(f"  PostgreSQL (pgAdmin) : {'ACTIVO (' + args.pg_db + ')' if pg_conn else 'Desactivado (usa --postgres para activar)'}")
    print(f"  Modo alerta forzada  : {'SÍ (salidas con placa distinta)' if args.simular_alerta else 'NO (flujo normal)'}")
    print(f"\n{AMARILLO}>> Esperando nuevos escaneos en el CSV... (Ctrl + C para detener){RESET}\n")

    try:
        while True:
            filas = leer_filas_csv(args.csv_path)
            if len(filas) > filas_procesadas:
                nuevas = filas[filas_procesadas:]
                filas_procesadas = len(filas)

                for fila in nuevas:
                    boleta = extraer_boleta_de_fila(fila)
                    if not boleta:
                        print(f"{AMARILLO}[IGNORADO] Fila sin boleta válida (10 dígitos): {fila}{RESET}")
                        continue

                    ultimo = repo.obtener_ultimo_movimiento_autorizado(boleta)
                    es_salida = ultimo is not None and ultimo.tipo_evento == TipoEvento.ENTRADA

                    caseta_id = args.caseta.upper()
                    if es_salida:
                        placa_detectada = "X99ZZZ" if args.simular_alerta else ultimo.placa
                        ctrl = ControladorAccesoRAVE(repo, OCRSimuladoAuto(placa_detectada, 0.95), caseta=caseta_id)
                        reg = ctrl.registrar_salida(boleta, f"capturas/sal_{boleta}.jpg")
                    else:
                        placa_detectada = placa_para_boleta(boleta)
                        ctrl = ControladorAccesoRAVE(repo, OCRSimuladoAuto(placa_detectada, 0.96), caseta=caseta_id)
                        reg = ctrl.registrar_entrada(boleta, f"capturas/ent_{boleta}.jpg")

                    pg_id = guardar_en_postgres(pg_conn, reg)

                    hora = reg.fecha_hora.strftime("%H:%M:%S")
                    if reg.estado == EstadoMovimiento.EN_ALERTA:
                        print(
                            f"{ROJO}{NEGRITA}[{hora}] [{reg.caseta}] ⚠ ALERTA ({reg.tipo_alerta.value}) | "
                            f"Boleta: {reg.boleta} | Placa: {reg.placa} | {reg.tipo_evento.value} | ID #{reg.id_registro}{RESET}"
                        )
                        # Desplegar ventana emergente SOLO cuando ocurre una alerta/discrepancia
                        placa_ent = ultimo.placa if ultimo else None
                        hora_ent = ultimo.fecha_hora.strftime("%H:%M:%S") if ultimo else None
                        conf_ent = ultimo.confianza_ocr if ultimo else None
                        foto_ent = ultimo.ruta_fotografia if ultimo else None
                        caseta_ent = ultimo.caseta if ultimo else None
                        modo_txt = "CONECTADO" if pg_conn else "LOCAL"
                        decision = mostrar_ventana_alerta(
                            reg,
                            placa_entrada=placa_ent,
                            hora_entrada=hora_ent,
                            conf_entrada=conf_ent,
                            foto_entrada=foto_ent,
                            caseta_entrada=caseta_ent,
                            modo_conexion=modo_txt,
                            repo=repo,
                        )
                        if decision:
                            repo.actualizar_resolucion_manual(
                                id_registro=reg.id_registro,
                                autorizado=decision["autorizado"],
                                id_guardia="GUARDIA-TURNO-01",
                                motivo=decision["motivo"],
                                placa_corregida=decision["placa_corregida"],
                            )
                            actualizar_resolucion_postgres(
                                pg_conn,
                                pg_id,
                                decision["autorizado"],
                                "GUARDIA-TURNO-01",
                                decision["motivo"],
                                decision["placa_corregida"],
                            )
                            est_txt = "AUTORIZADO_MANUAL" if decision["autorizado"] else "DENEGADO_MANUAL"
                            col = VERDE if decision["autorizado"] else ROJO
                            print(f"{col}{NEGRITA}   -> Guardia resolvió: {est_txt} | Motivo: {decision['motivo']}{RESET}")
                    else:
                        print(
                            f"{VERDE}{NEGRITA}[{hora}] [{reg.caseta}] ✔ {reg.tipo_evento.value} AUTORIZADA | "
                            f"Boleta: {reg.boleta} | Placa: {reg.placa} (OCR {reg.confianza_ocr*100:.0f}%) | ID #{reg.id_registro}{RESET}"
                        )
            time.sleep(0.5)
    except KeyboardInterrupt:
        print("\nMonitor detenido.")
    finally:
        if pg_conn:
            pg_conn.close()


if __name__ == "__main__":
    main()
