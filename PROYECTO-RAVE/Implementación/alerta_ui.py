"""
Ventana emergente local (Tkinter, tema oscuro) para el monitor de caseta RAVE.
Replica el diseño de dos vistas:
  1) Caseta ESCOM-IPN (Alerta activa + resolución en <= 3 clics + últimos movimientos)
  2) Detalles del movimiento (Alumno, Alerta, Entrada vs Salida, Historial hoy y Ampliar fotos)

Se despliega automáticamente SOLO cuando ocurre una alerta (EN_ALERTA).
No requiere librerías externas (usa tkinter y winsound de Python estándar).
"""
import os
import tkinter as tk
from typing import Optional

try:
    import winsound
except ImportError:
    winsound = None

BG_MAIN = "#161C26"
BG_CARD = "#263142"
BG_INNER = "#1C2432"
BG_ALERT = "#3B2024"
BORDER_ALERT = "#8C3B3E"
BORDER_CARD = "#334155"

TEXT_PRIMARY = "#F1F5F9"
TEXT_MUTED = "#94A3B8"
TEXT_RED = "#F87171"
TEXT_GREEN = "#4ADE80"
BG_PILL_OK = "#163A2A"

BTN_BLUE = "#1E5F9E"
BTN_BLUE_HOVER = "#184E82"
BTN_GREEN = "#2E7D32"
BTN_GREEN_HOVER = "#256628"
BTN_RED = "#A93226"
BTN_RED_HOVER = "#8E2920"
BTN_GRAY = "#525D6B"
BTN_GRAY_HOVER = "#434D59"


def reproducir_sonido_alerta() -> None:
    if winsound is None:
        return
    try:
        winsound.Beep(1100, 170)
        winsound.Beep(820, 250)
    except RuntimeError:
        pass


def _obtener_datos_historial(repo, boleta: str) -> tuple[list[str], list[str]]:
    """Consulta en SQLite los últimos 3 movimientos de caseta y el historial de hoy de la boleta."""
    ultimos_caseta: list[str] = []
    historial_boleta: list[str] = []
    if repo is None:
        return ultimos_caseta, historial_boleta
    try:
        cur = repo.conn.cursor()
        cur.execute(
            """
            SELECT fecha_hora, tipo_evento, placa
            FROM registros_acceso
            ORDER BY id_registro DESC
            LIMIT 3
            """
        )
        for fh, ev, pl in cur.fetchall():
            hora = fh.split("T")[1][:8] if "T" in fh else fh[-8:]
            ultimos_caseta.append(f"{hora}  ·  {ev}  ({pl})")

        cur.execute(
            """
            SELECT fecha_hora, tipo_evento, placa, estado
            FROM registros_acceso
            WHERE boleta = ?
            ORDER BY id_registro ASC
            LIMIT 6
            """,
            (boleta,),
        )
        for fh, ev, pl, est in cur.fetchall():
            hora = fh.split("T")[1][:8] if "T" in fh else fh[-8:]
            historial_boleta.append(f"{hora}  {ev}  {pl}  {est}")
    except Exception:
        pass
    return ultimos_caseta, historial_boleta


def mostrar_ventana_alerta(
    reg,
    placa_entrada: Optional[str] = None,
    hora_entrada: Optional[str] = None,
    conf_entrada: Optional[float] = None,
    foto_entrada: Optional[str] = None,
    caseta_entrada: Optional[str] = None,
    nombre_alumno: str = "Alumno ESCOM",
    modo_conexion: str = "CONECTADO",
    repo=None,
) -> Optional[dict]:
    """
    Despliega la ventana emergente de alerta en tema oscuro con vistas intercambiables:
    'Caseta ESCOM-IPN' y 'Detalles del movimiento'.
    """
    reproducir_sonido_alerta()
    resultado: dict = {}

    ultimos_caseta, historial_boleta = _obtener_datos_historial(repo, reg.boleta)
    if not ultimos_caseta:
        ultimos_caseta = [
            "14:34:10  ·  SALIDA",
            "14:32:55  ·  ENTRADA",
            "14:30:12  ·  ENTRADA",
        ]
    if not historial_boleta:
        if placa_entrada:
            historial_boleta.append(f"{hora_entrada or '07:12:04'}  ENTRADA  {placa_entrada}  AUTORIZADO_AUTO")
        historial_boleta.append(
            f"{reg.fecha_hora.strftime('%H:%M:%S')}  {reg.tipo_evento.value}  {reg.placa}  EN_ALERTA"
        )

    foto_ent_nombre = os.path.basename(foto_entrada) if foto_entrada else "ent_02.jpg"
    foto_sal_nombre = os.path.basename(reg.ruta_fotografia) if getattr(reg, "ruta_fotografia", "") else "sal_02.jpg"
    hora_actual = reg.fecha_hora.strftime("%H:%M:%S")
    conf_ent_txt = f"{conf_entrada * 100:.0f} %" if conf_entrada is not None else "96 %"
    conf_sal_txt = f"{reg.confianza_ocr * 100:.1f} %"

    root = tk.Tk()
    root.title("RAVE v1.0 — Caseta ESCOM-IPN")
    ancho, alto = 470, 740
    root.geometry(f"{ancho}x{alto}")
    root.resizable(False, False)
    root.configure(bg=BG_MAIN)
    root.attributes("-topmost", True)

    # Centrar en pantalla
    root.update_idletasks()
    x = (root.winfo_screenwidth() - ancho) // 2
    y = max(20, (root.winfo_screenheight() - alto) // 2)
    root.geometry(f"+{x}+{y}")

    # Contenedor principal donde alternan las dos vistas
    contenedor = tk.Frame(root, bg=BG_MAIN)
    contenedor.pack(fill="both", expand=True)

    vista_alerta = tk.Frame(contenedor, bg=BG_MAIN, padx=16, pady=14)
    vista_detalles = tk.Frame(contenedor, bg=BG_MAIN, padx=16, pady=14)

    def mostrar_vista(frame_objetivo: tk.Frame) -> None:
        vista_alerta.pack_forget()
        vista_detalles.pack_forget()
        frame_objetivo.pack(fill="both", expand=True)

    def abrir_ampliar_fotos() -> None:
        win = tk.Toplevel(root)
        win.title("RAVE — Evidencia fotográfica ampliada")
        win.geometry("620x320")
        win.configure(bg=BG_MAIN)
        win.attributes("-topmost", True)

        tk.Label(
            win,
            text="Comparación de evidencia fotográfica (OCR simulado)",
            bg=BG_MAIN,
            fg=TEXT_PRIMARY,
            font=("Segoe UI", 11, "bold"),
        ).pack(pady=(14, 10))

        row = tk.Frame(win, bg=BG_MAIN, padx=16)
        row.pack(fill="both", expand=True, pady=(0, 14))

        for titulo, placa_lbl, foto_lbl, color_pl in [
            ("FOTO ENTRADA", placa_entrada or "SIN REGISTRO", foto_ent_nombre, TEXT_GREEN),
            ("FOTO SALIDA ACTUAL", reg.placa or "(vacía)", foto_sal_nombre, TEXT_RED),
        ]:
            card = tk.Frame(row, bg=BG_CARD, highlightbackground=BORDER_CARD, highlightthickness=1, padx=12, pady=12)
            card.pack(side="left", fill="both", expand=True, padx=6)
            tk.Label(card, text=titulo, bg=BG_CARD, fg=TEXT_PRIMARY, font=("Segoe UI", 9, "bold")).pack(anchor="w")
            box = tk.Frame(card, bg=BG_INNER, height=140)
            box.pack(fill="x", pady=10)
            box.pack_propagate(False)
            tk.Label(box, text="🖼\n" + foto_lbl, bg=BG_INNER, fg=TEXT_MUTED, font=("Segoe UI", 11)).pack(expand=True)
            tk.Label(card, text=f"Placa: {placa_lbl}", bg=BG_CARD, fg=color_pl, font=("Consolas", 11, "bold")).pack(anchor="w")

    # =========================================================================
    # VISTA 1: CASETA ESCOM-IPN (ALERTA ACTIVA)
    # =========================================================================
    caseta_actual = getattr(reg, "caseta", "entradaJDB")
    top1 = tk.Frame(vista_alerta, bg=BG_MAIN)
    top1.pack(fill="x")
    tk.Label(top1, text=f"Entrada ESCOM-IPN ({caseta_actual})", bg=BG_MAIN, fg=TEXT_PRIMARY, font=("Segoe UI", 12, "bold")).pack(side="left")

    pill = tk.Label(
        top1,
        text=f"  {modo_conexion}  ",
        bg=BG_PILL_OK,
        fg=TEXT_GREEN,
        font=("Segoe UI", 8, "bold"),
        pady=3,
    )
    pill.pack(side="right")

    tk.Label(
        vista_alerta,
        text="Policía: Turno Matutino",
        bg=BG_MAIN,
        fg=TEXT_MUTED,
        font=("Segoe UI", 9),
    ).pack(anchor="w", pady=(2, 10))

    # Dos tarjetas de fotos lado a lado
    fotos_row = tk.Frame(vista_alerta, bg=BG_MAIN)
    fotos_row.pack(fill="x", pady=(0, 10))

    # Card izquierda: FOTO ENTRADA
    c_ent = tk.Frame(fotos_row, bg=BG_CARD, padx=10, pady=8, highlightbackground=BORDER_CARD, highlightthickness=1)
    c_ent.pack(side="left", fill="both", expand=True, padx=(0, 5))
    tk.Label(c_ent, text="FOTO ENTRADA", bg=BG_CARD, fg=TEXT_PRIMARY, font=("Segoe UI", 8, "bold")).pack(anchor="w")
    ph_ent = tk.Frame(c_ent, bg=BG_INNER, height=58)
    ph_ent.pack(fill="x", pady=6)
    ph_ent.pack_propagate(False)
    tk.Label(ph_ent, text="🖼", bg=BG_INNER, fg=TEXT_MUTED, font=("Segoe UI", 16)).pack(expand=True)
    tk.Label(c_ent, text=f"Boleta: {reg.boleta}", bg=BG_CARD, fg=TEXT_PRIMARY, font=("Segoe UI", 8)).pack(anchor="w")
    tk.Label(c_ent, text=f"Placa entrada: {placa_entrada or 'N/A'}", bg=BG_CARD, fg=TEXT_PRIMARY, font=("Segoe UI", 8)).pack(anchor="w")

    # Card derecha: FOTO SALIDA ACTUAL
    c_sal = tk.Frame(fotos_row, bg=BG_CARD, padx=10, pady=8, highlightbackground=BORDER_CARD, highlightthickness=1)
    c_sal.pack(side="right", fill="both", expand=True, padx=(5, 0))
    tk.Label(c_sal, text="FOTO SALIDA ACTUAL", bg=BG_CARD, fg=TEXT_PRIMARY, font=("Segoe UI", 8, "bold")).pack(anchor="w")
    ph_sal = tk.Frame(c_sal, bg=BG_INNER, height=58)
    ph_sal.pack(fill="x", pady=6)
    ph_sal.pack_propagate(False)
    tk.Label(ph_sal, text="🖼", bg=BG_INNER, fg=TEXT_MUTED, font=("Segoe UI", 16)).pack(expand=True)
    tk.Label(c_sal, text=f"Confianza OCR: {conf_sal_txt}", bg=BG_CARD, fg=TEXT_PRIMARY, font=("Segoe UI", 8)).pack(anchor="w")
    tk.Label(c_sal, text=f"Placa leída: {reg.placa or '(vacía)'}", bg=BG_CARD, fg=TEXT_RED, font=("Segoe UI", 8, "bold")).pack(anchor="w")

    # Caja roja: ¡ALERTA ACTIVA!
    alerta_box = tk.Frame(
        vista_alerta,
        bg=BG_ALERT,
        padx=12,
        pady=10,
        highlightbackground=BORDER_ALERT,
        highlightthickness=1,
    )
    alerta_box.pack(fill="x", pady=(0, 12))

    tk.Label(alerta_box, text="¡ALERTA ACTIVA!", bg=BG_ALERT, fg=TEXT_RED, font=("Segoe UI", 12, "bold")).pack(anchor="w")
    tk.Label(alerta_box, text=f"Tipo: {reg.tipo_alerta.value}", bg=BG_ALERT, fg=TEXT_PRIMARY, font=("Segoe UI", 9)).pack(anchor="w", pady=(2, 2))

    if placa_entrada:
        desc_alerta = f"La placa de salida ({reg.placa}) NO coincide con la de entrada ({placa_entrada})."
    else:
        desc_alerta = f"Incidencia detectada en {reg.tipo_evento.value} para la boleta {reg.boleta}."

    tk.Label(
        alerta_box,
        text=desc_alerta,
        bg=BG_ALERT,
        fg=TEXT_PRIMARY,
        font=("Segoe UI", 9),
        wraplength=400,
        justify="left",
    ).pack(anchor="w", pady=(0, 8))

    tk.Button(
        alerta_box,
        text="Detalles ›",
        command=lambda: mostrar_vista(vista_detalles),
        bg=BTN_BLUE,
        fg="white",
        activebackground=BTN_BLUE_HOVER,
        activeforeground="white",
        relief="flat",
        font=("Segoe UI", 10, "bold"),
        pady=6,
        cursor="hand2",
    ).pack(fill="x")

    # Clic 1 — Motivo
    tk.Label(vista_alerta, text="Clic 1 — Motivo:", bg=BG_MAIN, fg=TEXT_PRIMARY, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 4))
    motivo_var = tk.StringVar(value="Error lectura / Placa sucia")
    for m in [
        "Error lectura / Placa sucia",
        "Mostró tarjeta de circulación",
        "Intento no autorizado (Detener)",
    ]:
        tk.Radiobutton(
            vista_alerta,
            text=m,
            variable=motivo_var,
            value=m,
            bg=BG_MAIN,
            fg=TEXT_PRIMARY,
            selectcolor=BG_MAIN,
            activebackground=BG_MAIN,
            activeforeground=TEXT_PRIMARY,
            font=("Segoe UI", 9),
        ).pack(anchor="w", pady=1)

    # Clic 2 (Opcional) — Corregir placa
    tk.Label(
        vista_alerta,
        text="Clic 2 (Opcional) — Corregir placa:",
        bg=BG_MAIN,
        fg=TEXT_PRIMARY,
        font=("Segoe UI", 10, "bold"),
    ).pack(anchor="w", pady=(10, 4))

    placa_entry = tk.Entry(
        vista_alerta,
        bg=BG_CARD,
        fg=TEXT_PRIMARY,
        insertbackground=TEXT_PRIMARY,
        relief="flat",
        font=("Consolas", 11),
        highlightbackground=BORDER_CARD,
        highlightthickness=1,
    )
    placa_entry.insert(0, placa_entrada or reg.placa)
    placa_entry.pack(fill="x", ipady=6, pady=(0, 10))

    # Clic 3 — Decisión del Policía
    tk.Label(
        vista_alerta,
        text="Clic 3 — Decisión del Policía:",
        bg=BG_MAIN,
        fg=TEXT_PRIMARY,
        font=("Segoe UI", 10, "bold"),
    ).pack(anchor="w", pady=(0, 6))

    btns_row = tk.Frame(vista_alerta, bg=BG_MAIN)
    btns_row.pack(fill="x", pady=(0, 12))

    def decidir(autorizado: bool) -> None:
        placa_txt = placa_entry.get().strip().upper()
        resultado["autorizado"] = autorizado
        resultado["motivo"] = motivo_var.get()
        resultado["placa_corregida"] = placa_txt if placa_txt and placa_txt != reg.placa else None
        root.destroy()

    tk.Button(
        btns_row,
        text="AUTORIZAR",
        command=lambda: decidir(True),
        bg=BTN_GREEN,
        fg="white",
        activebackground=BTN_GREEN_HOVER,
        activeforeground="white",
        relief="flat",
        font=("Segoe UI", 10, "bold"),
        pady=8,
        cursor="hand2",
    ).pack(side="left", fill="x", expand=True, padx=(0, 5))

    tk.Button(
        btns_row,
        text="DENEGAR",
        command=lambda: decidir(False),
        bg=BTN_RED,
        fg="white",
        activebackground=BTN_RED_HOVER,
        activeforeground="white",
        relief="flat",
        font=("Segoe UI", 10, "bold"),
        pady=8,
        cursor="hand2",
    ).pack(side="right", fill="x", expand=True, padx=(5, 0))

    # Últimos movimientos registrados
    tk.Label(
        vista_alerta,
        text="Últimos movimientos en entrada:",
        bg=BG_MAIN,
        fg=TEXT_MUTED,
        font=("Segoe UI", 8, "bold"),
    ).pack(anchor="w", pady=(0, 4))
    for linea in ultimos_caseta:
        tk.Label(vista_alerta, text=linea, bg=BG_MAIN, fg=TEXT_MUTED, font=("Consolas", 8)).pack(anchor="w", pady=1)

    # =========================================================================
    # VISTA 2: DETALLES DEL MOVIMIENTO
    # =========================================================================
    tk.Label(
        vista_detalles,
        text="Detalles del movimiento",
        bg=BG_MAIN,
        fg=TEXT_PRIMARY,
        font=("Segoe UI", 13, "bold"),
    ).pack(anchor="w", pady=(0, 10))

    # Card ALUMNO
    c_alum = tk.Frame(vista_detalles, bg=BG_CARD, padx=12, pady=10, highlightbackground=BORDER_CARD, highlightthickness=1)
    c_alum.pack(fill="x", pady=(0, 10))
    tk.Label(c_alum, text="ALUMNO", bg=BG_CARD, fg=TEXT_MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w")
    tk.Label(c_alum, text=f"Boleta: {reg.boleta}", bg=BG_CARD, fg=TEXT_PRIMARY, font=("Segoe UI", 11, "bold")).pack(anchor="w", pady=(3, 1))
    tk.Label(c_alum, text=f"Nombre: {nombre_alumno}", bg=BG_CARD, fg=TEXT_PRIMARY, font=("Segoe UI", 10)).pack(anchor="w")

    # Card ALERTA
    c_ale = tk.Frame(vista_detalles, bg=BG_ALERT, padx=12, pady=10, highlightbackground=BORDER_ALERT, highlightthickness=1)
    c_ale.pack(fill="x", pady=(0, 10))
    tk.Label(c_ale, text="ALERTA", bg=BG_ALERT, fg=TEXT_RED, font=("Segoe UI", 8, "bold")).pack(anchor="w")
    tk.Label(c_ale, text=f"Tipo: {reg.tipo_alerta.value}", bg=BG_ALERT, fg=TEXT_PRIMARY, font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 1))
    tk.Label(c_ale, text="Estado: EN_ALERTA", bg=BG_ALERT, fg=TEXT_PRIMARY, font=("Segoe UI", 9)).pack(anchor="w", pady=1)
    tk.Label(c_ale, text=f"Generada: {hora_actual}", bg=BG_ALERT, fg=TEXT_PRIMARY, font=("Segoe UI", 9)).pack(anchor="w", pady=1)

    # Card ENTRADA vs SALIDA
    c_comp = tk.Frame(vista_detalles, bg=BG_CARD, padx=12, pady=10, highlightbackground=BORDER_CARD, highlightthickness=1)
    c_comp.pack(fill="x", pady=(0, 10))
    tk.Label(c_comp, text="ENTRADA vs SALIDA", bg=BG_CARD, fg=TEXT_PRIMARY, font=("Segoe UI", 10, "bold")).pack(anchor="w", pady=(0, 6))

    grid = tk.Frame(c_comp, bg=BG_CARD)
    grid.pack(fill="x")
    grid.columnconfigure(0, weight=2)
    grid.columnconfigure(1, weight=1)
    grid.columnconfigure(2, weight=1)

    filas_comp = [
        ("", "Entrada", "Salida", TEXT_MUTED, TEXT_PRIMARY),
        ("Acceso", caseta_entrada or "entradaJDB", caseta_actual, TEXT_PRIMARY, TEXT_PRIMARY),
        ("Fecha y hora", hora_entrada or "N/A", hora_actual, TEXT_PRIMARY, TEXT_PRIMARY),
        ("Placa", placa_entrada or "N/A", reg.placa or "(vacía)", TEXT_PRIMARY, TEXT_RED),
        ("Confianza OCR", conf_ent_txt, f"{reg.confianza_ocr * 100:.0f} %", TEXT_PRIMARY, TEXT_PRIMARY),
        ("Foto", foto_ent_nombre, foto_sal_nombre, TEXT_PRIMARY, TEXT_PRIMARY),
    ]
    for r_idx, (campo, v_ent, v_sal, c1, c2) in enumerate(filas_comp):
        font_row = ("Segoe UI", 9, "bold") if r_idx == 0 else ("Segoe UI", 9)
        tk.Label(grid, text=campo, bg=BG_CARD, fg=TEXT_MUTED if r_idx > 0 else TEXT_PRIMARY, font=font_row, anchor="w").grid(row=r_idx, column=0, sticky="w", pady=4)
        tk.Label(grid, text=v_ent, bg=BG_CARD, fg=c1, font=font_row, anchor="w").grid(row=r_idx, column=1, sticky="w", pady=4)
        tk.Label(grid, text=v_sal, bg=BG_CARD, fg=c2, font=font_row, anchor="w").grid(row=r_idx, column=2, sticky="w", pady=4)

    if placa_entrada and placa_entrada != reg.placa:
        tk.Label(c_comp, text="≠ Placas diferentes", bg=BG_CARD, fg=TEXT_RED, font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(6, 0))

    # Card HISTORIAL DE LA BOLETA (HOY)
    c_hist = tk.Frame(vista_detalles, bg=BG_CARD, padx=12, pady=10, highlightbackground=BORDER_CARD, highlightthickness=1)
    c_hist.pack(fill="x", pady=(0, 8))
    tk.Label(c_hist, text="HISTORIAL DE LA BOLETA (HOY)", bg=BG_CARD, fg=TEXT_PRIMARY, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 4))
    for h in historial_boleta:
        tk.Label(c_hist, text=h, bg=BG_CARD, fg=TEXT_MUTED, font=("Consolas", 8)).pack(anchor="w", pady=2)

    tk.Label(
        vista_detalles,
        text="La decisión se toma en la pantalla de alerta.",
        bg=BG_MAIN,
        fg=TEXT_MUTED,
        font=("Segoe UI", 8, "italic"),
    ).pack(anchor="w", pady=(2, 8))

    tk.Button(
        vista_detalles,
        text="‹ Volver a la alerta",
        command=lambda: mostrar_vista(vista_alerta),
        bg=BTN_BLUE,
        fg="white",
        activebackground=BTN_BLUE_HOVER,
        activeforeground="white",
        relief="flat",
        font=("Segoe UI", 10, "bold"),
        pady=7,
        cursor="hand2",
    ).pack(fill="x", pady=(0, 8))

    tk.Button(
        vista_detalles,
        text="Ampliar fotos",
        command=abrir_ampliar_fotos,
        bg=BTN_GRAY,
        fg="white",
        activebackground=BTN_GRAY_HOVER,
        activeforeground="white",
        relief="flat",
        font=("Segoe UI", 10, "bold"),
        pady=7,
        cursor="hand2",
    ).pack(fill="x")

    # Iniciar mostrando la pantalla de alerta
    mostrar_vista(vista_alerta)
    root.mainloop()
    return resultado if resultado else None


if __name__ == "__main__":
    # Prueba visual rápida: python alerta_ui.py
    from datetime import datetime
    from types import SimpleNamespace

    demo_reg = SimpleNamespace(
        id_registro=21,
        boleta="2023630145",
        placa="X99ZZZ",
        tipo_evento=SimpleNamespace(value="SALIDA"),
        tipo_alerta=SimpleNamespace(value="DISCREPANCIA_PLACA"),
        confianza_ocr=0.94,
        ruta_fotografia="capturas/sal_02.jpg",
        fecha_hora=datetime.now(),
    )
    res = mostrar_ventana_alerta(
        demo_reg,
        placa_entrada="M78KLP",
        hora_entrada="07:12:04",
        conf_entrada=0.96,
        foto_entrada="capturas/ent_02.jpg",
        nombre_alumno="Ana López",
        modo_conexion="CONECTADO",
    )
    print("Resultado de prueba:", res)
