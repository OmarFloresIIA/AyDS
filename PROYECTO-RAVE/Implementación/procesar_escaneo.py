"""
Script directo para el componente RUN de Barcode to PC.
Recibe el número de boleta desde el código de barras ({{ barcode }}), registra
automáticamente la ENTRADA o SALIDA en rave_demo.sqlite y, si se activó el modo
de espera con placa distinta (esperar_alerta_vivo.py), dispara la alerta y
despliega la ventana oscura para el Policía.

Comando único para pegar en Barcode to PC (componente RUN):
    python "C:\\Users\\omarf\\Desktop\\ADS\\PROYECTO-RAVE\\Implementación\\procesar_escaneo.py" {{ barcode }}
"""
import argparse
import hashlib
import os
import re
import sys

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(BASE_DIR, "src"))
sys.path.insert(0, BASE_DIR)

from rave_core import (
    ControladorAccesoRAVE,
    EstadoMovimiento,
    RepositorioHibridoSQLite,
    ResultadoOCR,
    TipoEvento,
)
from alerta_ui import mostrar_ventana_alerta

RUTA_SQLITE = os.path.join(BASE_DIR, "rave_demo.sqlite")
FLAG_ALERTA_VIVO = os.path.join(BASE_DIR, ".modo_alerta_vivo.flag")
RESULTADO_VIVO = os.path.join(BASE_DIR, ".ultimo_vivo.txt")
PATRON_BOLETA = re.compile(r"(\d{10}|PE\d{8}|PP\d{8})", re.IGNORECASE)


class OCRSimuladoRun:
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
    digest = hashlib.md5(boleta.encode("utf-8")).hexdigest().upper()
    letras = [c for c in digest if c.isalpha()] or ["M", "K", "L", "P"]
    digitos = [c for c in digest if c.isdigit()] or ["7", "8"]
    return f"{letras[0]}{digitos[0]}{digitos[1 % len(digitos)]}{letras[1 % len(letras)]}{letras[2 % len(letras)]}{letras[3 % len(letras)]}"


def main() -> None:
    parser = argparse.ArgumentParser(description="Registra automáticamente la boleta enviada por Barcode to PC (RUN).")
    parser.add_argument("codigo", help="Código de barras enviado por Barcode to PC ({{ barcode }}).")
    parser.add_argument("--entrada", default="entradaJDB", help="Nombre de la entrada (entradaJDB o entradaV).")
    parser.add_argument("--simular-alerta", action="store_true", help="Fuerza placa distinta en SALIDA.")
    args = parser.parse_args()

    m = PATRON_BOLETA.search(args.codigo.strip())
    if not m:
        print(f"[RAVE ERROR] Código sin boleta válida: {args.codigo}")
        sys.exit(1)

    boleta = m.group(1).upper()

    # Revisar si esperar_alerta_vivo.py activó el modo de prueba en vivo con placa diferente
    forzar_alerta = args.simular_alerta
    entrada_actual = args.entrada
    if os.path.exists(FLAG_ALERTA_VIVO):
        forzar_alerta = True
        entrada_actual = "entradaV"
        try:
            os.remove(FLAG_ALERTA_VIVO)
        except OSError:
            pass

    repo = RepositorioHibridoSQLite(RUTA_SQLITE)
    ultimo = repo.obtener_ultimo_movimiento_autorizado(boleta)
    es_salida = ultimo is not None and ultimo.tipo_evento == TipoEvento.ENTRADA

    if es_salida:
        placa_detectada = "X99ZZZ" if forzar_alerta else ultimo.placa
        ctrl = ControladorAccesoRAVE(repo, OCRSimuladoRun(placa_detectada, 0.95), caseta=entrada_actual)
        reg = ctrl.registrar_salida(boleta, f"capturas/sal_{boleta}.jpg")
    else:
        placa_detectada = placa_para_boleta(boleta)
        ctrl = ControladorAccesoRAVE(repo, OCRSimuladoRun(placa_detectada, 0.96), caseta=entrada_actual)
        reg = ctrl.registrar_entrada(boleta, f"capturas/ent_{boleta}.jpg")

    resumen = f"[{reg.caseta}] {reg.tipo_evento.value} | Boleta: {reg.boleta} | Placa: {reg.placa} | Estado: {reg.estado.value} | ID #{reg.id_registro}"

    if reg.estado == EstadoMovimiento.EN_ALERTA:
        print(f"[RAVE ALERTA] {resumen}")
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
            resumen += f" -> Policía: {est} ({decision['motivo']})"
            print(f"[RAVE POLICÍA] {est} | Motivo: {decision['motivo']}")
    else:
        print(f"[RAVE OK] {resumen}")

    # Notificar a esperar_alerta_vivo.py si estaba esperando
    try:
        with open(RESULTADO_VIVO, "w", encoding="utf-8") as f:
            f.write(resumen + "\n")
    except OSError:
        pass


if __name__ == "__main__":
    main()
