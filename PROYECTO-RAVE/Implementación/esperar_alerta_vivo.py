"""
Comando en vivo para el cierre del video demostración de RAVE.
Deja al sistema esperando que escanees una boleta con Barcode to PC y fuerza
que esa salida (por entradaV) tenga una placa diferente (X99ZZZ) para disparar
la alerta y desplegar en vivo la ventana oscura del Policía.

Uso desde Implementación/:
    python esperar_alerta_vivo.py
"""
import os
import time

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FLAG_ALERTA_VIVO = os.path.join(BASE_DIR, ".modo_alerta_vivo.flag")
RESULTADO_VIVO = os.path.join(BASE_DIR, ".ultimo_vivo.txt")

os.system("")
VERDE = "\033[92m"
AMARILLO = "\033[93m"
AZUL = "\033[96m"
NEGRITA = "\033[1m"
RESET = "\033[0m"


def main() -> None:
    if os.path.exists(RESULTADO_VIVO):
        try:
            os.remove(RESULTADO_VIVO)
        except OSError:
            pass

    with open(FLAG_ALERTA_VIVO, "w", encoding="utf-8") as f:
        f.write("1")

    print(f"\n{AZUL}{NEGRITA}" + "=" * 72)
    print("   MODO DEMO EN VIVO — ESPERANDO ESCANEO CON PLACA DIFERENTE (entradaV)")
    print("=" * 72 + f"{RESET}")
    print(f"{AMARILLO}>> Escanea ahora la credencial con Barcode to PC... (Ctrl + C para cancelar){RESET}\n")

    try:
        while not os.path.exists(RESULTADO_VIVO):
            time.sleep(0.3)

        with open(RESULTADO_VIVO, "r", encoding="utf-8") as f:
            linea = f.read().strip()

        print(f"{VERDE}{NEGRITA}✔ Escaneo en vivo procesado:{RESET} {linea}")
        print(f"{AZUL}Verifica el registro final en la BD con -> python consultar_bd.py{RESET}\n")
    except KeyboardInterrupt:
        print("\nEspera cancelada.")
    finally:
        if os.path.exists(FLAG_ALERTA_VIVO):
            try:
                os.remove(FLAG_ALERTA_VIVO)
            except OSError:
                pass


if __name__ == "__main__":
    main()
