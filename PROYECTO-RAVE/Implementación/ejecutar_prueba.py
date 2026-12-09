"""
Ejecutor paso a paso de pruebas (PA-01 a PA-07) para el video demostración de RAVE.
Guarda los movimientos en rave_demo.sqlite para verificarlos con consultar_bd.py
y despliega la ventana oscura de alerta (alerta_ui.py) cuando la prueba genera alerta.

Uso desde Implementación/:
    python ejecutar_prueba.py PA-01
    python ejecutar_prueba.py PA-02
    python ejecutar_prueba.py PA-03
    python ejecutar_prueba.py PA-04
    python ejecutar_prueba.py PA-05
    python ejecutar_prueba.py PA-06
    python ejecutar_prueba.py PA-07
"""
import os
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE_DIR, "src"))
sys.path.insert(0, BASE_DIR)

from rave_core import (
    ControladorAccesoRAVE,
    EstadoMovimiento,
    RepositorioHibridoSQLite,
    ResultadoOCR,
    ServicioValidacionCredencial,
)
from alerta_ui import mostrar_ventana_alerta

os.system("")
VERDE = "\033[92m"
ROJO = "\033[91m"
AMARILLO = "\033[93m"
AZUL = "\033[96m"
NEGRITA = "\033[1m"
RESET = "\033[0m"

RUTA_SQLITE = os.path.join(BASE_DIR, "rave_demo.sqlite")


class OCRPrueba:
    def __init__(self, placa: str, confianza: float) -> None:
        self.placa = placa
        self.confianza = confianza

    def extraer_placa(self, ruta_imagen: str) -> ResultadoOCR:
        return ResultadoOCR(
            placa=self.placa,
            confianza=self.confianza,
            ruta_imagen=ruta_imagen,
            tiempo_ms=320.0,
        )


def atender_si_alerta(repo: RepositorioHibridoSQLite, reg, ultimo=None) -> None:
    if reg.estado != EstadoMovimiento.EN_ALERTA:
        return
    print(f"{ROJO}{NEGRITA}⚠ ALERTA GENERADA: {reg.tipo_alerta.value} (ID #{reg.id_registro}) -> Desplegando ventana para el Policía...{RESET}")
    decision = mostrar_ventana_alerta(
        reg,
        placa_entrada=ultimo.placa if ultimo else None,
        hora_entrada=ultimo.fecha_hora.strftime("%H:%M:%S") if ultimo else None,
        conf_entrada=ultimo.confianza_ocr if ultimo else None,
        foto_entrada=ultimo.ruta_fotografia if ultimo else None,
        caseta_entrada=ultimo.caseta if ultimo else None,
        modo_conexion="LOCAL",
        repo=repo,
    )
    if decision:
        repo.actualizar_resolucion_manual(
            id_registro=reg.id_registro,
            autorizado=decision["autorizado"],
            id_guardia="POLICIA-TURNO-01",
            motivo=decision["motivo"],
            placa_corregida=decision["placa_corregida"],
        )
        est = "AUTORIZADO_MANUAL" if decision["autorizado"] else "DENEGADO_MANUAL"
        col = VERDE if decision["autorizado"] else ROJO
        print(f"{col}{NEGRITA}✔ Resolución del Policía guardada en BD: {est} | Motivo: {decision['motivo']}{RESET}")


def main() -> None:
    if len(sys.argv) < 2:
        print("Uso: python ejecutar_prueba.py <PA-01 | PA-02 | PA-03 | PA-04 | PA-05 | PA-06 | PA-07>")
        sys.exit(1)

    prueba = sys.argv[1].strip().upper()
    repo = RepositorioHibridoSQLite(RUTA_SQLITE)

    print(f"\n{AZUL}{NEGRITA}=== EJECUTANDO PRUEBA {prueba} ==={RESET}")

    if prueba == "PA-01":
        print("Escenario: Entrada y salida normal con placa coincidente (entradaJDB).")
        ctrl = ControladorAccesoRAVE(repo, OCRPrueba("M78-KLP", 0.96), caseta="entradaJDB")
        r1 = ctrl.registrar_entrada("2025630101", "capturas/pa01_ent.jpg")
        r2 = ctrl.registrar_salida("2025630101", "capturas/pa01_sal.jpg")
        print(f"{VERDE}{NEGRITA}✔ ENTRADA registrada (ID #{r1.id_registro}) | Boleta: {r1.boleta} | Placa: {r1.placa} | {r1.estado.value}{RESET}")
        print(f"{VERDE}{NEGRITA}✔ SALIDA  registrada (ID #{r2.id_registro}) | Boleta: {r2.boleta} | Placa: {r2.placa} | {r2.estado.value}{RESET}")

    elif prueba == "PA-02":
        print("Escenario: Discrepancia de placa al salir (entró M78KLP en entradaJDB, sale X99ZZZ en entradaV).")
        ctrl_ent = ControladorAccesoRAVE(repo, OCRPrueba("M78-KLP", 0.96), caseta="entradaJDB")
        r_ent = ctrl_ent.registrar_entrada("2025630102", "capturas/pa02_ent.jpg")
        print(f"{VERDE}✔ Entrada previa registrada (ID #{r_ent.id_registro}) | Placa: {r_ent.placa} | {r_ent.caseta}{RESET}")

        ctrl_sal = ControladorAccesoRAVE(repo, OCRPrueba("X99-ZZZ", 0.94), caseta="entradaV")
        r_sal = ctrl_sal.registrar_salida("2025630102", "capturas/pa02_sal.jpg")
        atender_si_alerta(repo, r_sal, ultimo=r_ent)

    elif prueba == "PA-03":
        print("Escenario: Intento de salida sin entrada previa registrada (SALIDA_SIN_ENTRADA).")
        ctrl = ControladorAccesoRAVE(repo, OCRPrueba("G12-ABC", 0.93), caseta="entradaV")
        r_sal = ctrl.registrar_salida("2025630103", "capturas/pa03_sal.jpg")
        atender_si_alerta(repo, r_sal, ultimo=None)

    elif prueba == "PA-04":
        print("Escenario: Placa sucia / confianza OCR < 90% (BAJA_CONFIANZA_OCR).")
        ctrl = ControladorAccesoRAVE(repo, OCRPrueba("M7?-KLP", 0.72), caseta="entradaJDB")
        r_ent = ctrl.registrar_entrada("2025630104", "capturas/pa04_borrosa.jpg")
        atender_si_alerta(repo, r_ent, ultimo=None)

    elif prueba == "PA-05":
        print("Escenario: Guardado local sin red (modo_offline=True) y sincronización posterior.")
        ctrl = ControladorAccesoRAVE(repo, OCRPrueba("K45-RTY", 0.97), modo_offline=True, caseta="entradaJDB")
        r_off = ctrl.registrar_entrada("2025630105", "capturas/pa05_offline.jpg")
        print(f"{AMARILLO}✔ Guardado en modo local (ID #{r_off.id_registro}) | sincronizado={r_off.sincronizado}{RESET}")
        n = repo.sincronizar_pendientes()
        print(f"{VERDE}{NEGRITA}✔ Sincronización completada: {n} registro(s) marcados como sincronizados en BD.{RESET}")

    elif prueba == "PA-06":
        print("Escenario: Rechazo de código de barras corrupto o fuera de formato IPN.")
        try:
            ServicioValidacionCredencial.extraer_boleta("CODIGO_INVALIDO_123")
        except ValueError as err:
            print(f"{VERDE}{NEGRITA}✔ Rechazo controlado correcto (ValueError): {err}{RESET}")

    elif prueba == "PA-07":
        print("Escenario: Entrada por entradaJDB (Juan de Dios Bátiz) y salida válida por entradaV (Venus).")
        ctrl_jdb = ControladorAccesoRAVE(repo, OCRPrueba("P88-JKL", 0.96), caseta="entradaJDB")
        ctrl_v = ControladorAccesoRAVE(repo, OCRPrueba("P88-JKL", 0.95), caseta="entradaV")
        r1 = ctrl_jdb.registrar_entrada("2025630107", "capturas/pa07_jdb.jpg")
        r2 = ctrl_v.registrar_salida("2025630107", "capturas/pa07_venus.jpg")
        print(f"{VERDE}{NEGRITA}✔ ENTRADA en {r1.caseta} (ID #{r1.id_registro}) | Boleta: {r1.boleta} | Placa: {r1.placa}{RESET}")
        print(f"{VERDE}{NEGRITA}✔ SALIDA  en {r2.caseta} (ID #{r2.id_registro}) | Boleta: {r2.boleta} | Placa: {r2.placa} | {r2.estado.value}{RESET}")

    else:
        print(f"{ROJO}Prueba desconocida: {prueba}. Usa PA-01 a PA-07.{RESET}")
        sys.exit(1)

    print(f"{AZUL}Tip: verifica en la base de datos con -> python consultar_bd.py{RESET}\n")


if __name__ == "__main__":
    main()
