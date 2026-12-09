"""
Demo interactiva en vivo para la caseta RAVE (ESCOM - IPN).
Compatible con Barcode to PC (escribe el código de barras como teclado + Enter).

Ejecutar desde Implementación/:
    python demo_caseta.py
"""
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "src")))

from rave_core import (
    ControladorAccesoRAVE,
    EstadoMovimiento,
    RepositorioHibridoSQLite,
    ResultadoOCR,
    TipoAlerta,
)

# Habilitar colores ANSI en terminales de Windows
os.system("")

VERDE = "\033[92m"
ROJO = "\033[91m"
AMARILLO = "\033[93m"
AZUL = "\033[96m"
NEGRITA = "\033[1m"
RESET = "\033[0m"

RUTA_BD = os.path.join(os.path.dirname(__file__), "rave_demo.sqlite")


class OCRSimuladoDemo:
    """Simulador de cámara OCR para pruebas en vivo sin cámara física."""
    def __init__(self, placa: str, confianza: float) -> None:
        self.placa = placa
        self.confianza = confianza

    def extraer_placa(self, ruta_imagen: str) -> ResultadoOCR:
        return ResultadoOCR(
            placa=self.placa,
            confianza=self.confianza,
            ruta_imagen=ruta_imagen,
            tiempo_ms=380.0,
        )


def imprimir_encabezado() -> None:
    print(f"\n{AZUL}{NEGRITA}" + "=" * 66)
    print("   SISTEMA RAVE - DEMO EN VIVO DE CASETA (ESCOM - IPN)")
    print("   Lector real: Barcode to PC  |  OCR: Simulado  |  BD: SQLite")
    print("=" * 66 + f"{RESET}")


def mostrar_resultado(reg) -> None:
    print("\n" + "-" * 66)
    if reg.estado in (EstadoMovimiento.AUTORIZADO_AUTO, EstadoMovimiento.AUTORIZADO_MANUAL):
        color = VERDE
        banner = f"✔ {reg.tipo_evento.value} AUTORIZADA ({reg.estado.value})"
    else:
        color = ROJO
        banner = f"⚠ ¡ALERTA ACTIVA! ({reg.tipo_alerta.value})"

    print(f"{color}{NEGRITA}{banner}{RESET}")
    print(f"  ID Registro   : {reg.id_registro}")
    print(f"  Boleta leída  : {reg.boleta}")
    print(f"  Placa (OCR)   : {reg.placa}  (Confianza: {reg.confianza_ocr * 100:.0f}%)")
    print(f"  Fecha / Hora  : {reg.fecha_hora.strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Foto guardada : {reg.ruta_fotografia}")
    print("-" * 66)


def atender_alerta(repo: RepositorioHibridoSQLite, reg) -> None:
    print(f"\n{AMARILLO}{NEGRITA}--- RESOLUCIÓN MANUAL DEL GUARDIA (máximo 3 clics) ---{RESET}")
    print("  1) Error de lectura / Placa sucia")
    print("  2) Mostró tarjeta de circulación")
    print("  3) Intento no autorizado (Detener moto)")
    op_motivo = input("  [Paso 1] Elige motivo (1-3) [Enter = 1]: ").strip() or "1"
    motivos = {
        "1": "Error de lectura / Placa sucia",
        "2": "Mostró tarjeta de circulación",
        "3": "Intento no autorizado (Moto detenida)",
    }
    motivo = motivos.get(op_motivo, "Revisión manual en caseta")

    placa_corr = input(f"  [Paso 2] Corregir placa (Enter para dejar '{reg.placa}'): ").strip().upper()
    decision = input("  [Paso 3] ¿Autorizar paso? (s = AUTORIZAR / n = DENEGAR): ").strip().lower()
    autorizado = decision == "s"

    repo.actualizar_resolucion_manual(
        id_registro=reg.id_registro,
        autorizado=autorizado,
        id_guardia="GUARDIA-TURNO-01",
        motivo=motivo,
        placa_corregida=placa_corr if placa_corr else None,
    )
    color = VERDE if autorizado else ROJO
    estado_txt = "AUTORIZADO_MANUAL" if autorizado else "DENEGADO_MANUAL"
    print(f"\n{color}{NEGRITA}✔ Decisión guardada en SQLite: {estado_txt} | Motivo: {motivo}{RESET}")


def pedir_datos_ocr(tipo: str) -> tuple[str, float]:
    print(f"\n{AZUL}Datos del simulador OCR para {tipo} (presiona Enter para usar el valor por defecto):{RESET}")
    placa = input("  Placa detectada [Enter = M78-KLP]: ").strip() or "M78-KLP"
    conf_txt = input("  Confianza OCR de 0.0 a 1.0 [Enter = 0.96]: ").strip() or "0.96"
    try:
        confianza = float(conf_txt)
    except ValueError:
        confianza = 0.96
    return placa, confianza


def ver_historial(repo: RepositorioHibridoSQLite) -> None:
    cursor = repo.conn.cursor()
    cursor.execute(
        """
        SELECT id_registro, fecha_hora, boleta, placa, tipo_evento, estado, tipo_alerta
        FROM registros_acceso
        ORDER BY id_registro DESC
        LIMIT 15
        """
    )
    filas = cursor.fetchall()
    print(f"\n{AZUL}{NEGRITA}--- HISTORIAL EN SQLITE ({RUTA_BD}) ---{RESET}")
    if not filas:
        print("  (Sin registros todavía)")
        return
    print(f"  {'ID':<4} {'HORA':<10} {'BOLETA':<12} {'PLACA':<9} {'EVENTO':<8} {'ESTADO':<18} {'ALERTA'}")
    print("  " + "-" * 84)
    for f in filas:
        hora = f[1].split("T")[1][:8] if "T" in f[1] else f[1]
        print(f"  {f[0]:<4} {hora:<10} {f[2]:<12} {f[3]:<9} {f[4]:<8} {f[5]:<18} {f[6]}")


def main() -> None:
    repo = RepositorioHibridoSQLite(RUTA_BD)
    imprimir_encabezado()

    while True:
        print(f"\n{NEGRITA}Menú de Caseta:{RESET}")
        print("  1. Registrar ENTRADA (escanear credencial con Barcode to PC)")
        print("  2. Registrar SALIDA  (escanear credencial con Barcode to PC)")
        print("  3. Ver historial guardado en SQLite")
        print("  4. Limpiar registros de prueba (reiniciar demo)")
        print("  0. Salir")

        opcion = input("\nElige una opción: ").strip()

        if opcion in ("1", "2"):
            tipo = "ENTRADA" if opcion == "1" else "SALIDA"
            print(f"\n{AMARILLO}>> Escanea ahora la credencial con Barcode to PC (o escribe la boleta + Enter):{RESET}")
            codigo = input("   Código de barras: ").strip()

            placa, confianza = pedir_datos_ocr(tipo)
            ctrl = ControladorAccesoRAVE(repo, OCRSimuladoDemo(placa, confianza))

            try:
                if tipo == "ENTRADA":
                    reg = ctrl.registrar_entrada(codigo, f"capturas/ent_{codigo}.jpg")
                else:
                    reg = ctrl.registrar_salida(codigo, f"capturas/sal_{codigo}.jpg")

                mostrar_resultado(reg)

                if reg.estado == EstadoMovimiento.EN_ALERTA:
                    resp = input("¿Deseas resolver esta alerta ahora como Guardia? (s/n) [Enter = s]: ").strip().lower()
                    if resp in ("", "s"):
                        atender_alerta(repo, reg)
            except ValueError as err:
                print(f"\n{ROJO}{NEGRITA}✘ Credencial rechazada: {err}{RESET}")

        elif opcion == "3":
            ver_historial(repo)

        elif opcion == "4":
            repo.conn.execute("DELETE FROM registros_acceso")
            repo.conn.commit()
            print(f"\n{AMARILLO}✔ Base de datos de demo limpia (lista para grabar).{RESET}")

        elif opcion == "0":
            print("\nCerrando monitor de caseta RAVE...")
            break
        else:
            print(f"{AMARILLO}Opción no válida. Elige 0, 1, 2, 3 o 4.{RESET}")


if __name__ == "__main__":
    main()
