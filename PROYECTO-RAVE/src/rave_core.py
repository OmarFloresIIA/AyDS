"""
Sistema RAVE (Registro de Acceso Vehicular Escolar) - ESCOM IPN
Módulo central de dominio, validación de reglas de negocio, OCR y persistencia híbrida.
"""
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
import re
import sqlite3
from typing import List, Optional, Protocol, Tuple


class TipoEvento(str, Enum):
    ENTRADA = "ENTRADA"
    SALIDA = "SALIDA"


class EstadoMovimiento(str, Enum):
    AUTORIZADO_AUTO = "AUTORIZADO_AUTO"
    EN_ALERTA = "EN_ALERTA"
    AUTORIZADO_MANUAL = "AUTORIZADO_MANUAL"
    DENEGADO_MANUAL = "DENEGADO_MANUAL"


class TipoAlerta(str, Enum):
    NINGUNA = "NINGUNA"
    BAJA_CONFIANZA_OCR = "BAJA_CONFIANZA_OCR"
    SALIDA_SIN_ENTRADA = "SALIDA_SIN_ENTRADA"
    DISCREPANCIA_MATRICULA = "DISCREPANCIA_MATRICULA"
    ENTRADA_DUPLICADA = "ENTRADA_DUPLICADA"


@dataclass
class ResultadoOCR:
    matricula: str
    confianza: float
    ruta_imagen: str
    tiempo_ms: float


@dataclass
class RegistroAcceso:
    boleta: str
    matricula: str
    tipo_evento: TipoEvento
    fecha_hora: datetime = field(default_factory=datetime.now)
    confianza_ocr: float = 1.0
    estado: EstadoMovimiento = EstadoMovimiento.AUTORIZADO_AUTO
    tipo_alerta: TipoAlerta = TipoAlerta.NINGUNA
    ruta_fotografia: str = ""
    id_guardia_resolucion: Optional[str] = None
    motivo_resolucion: Optional[str] = None
    sincronizado: bool = True
    id_registro: Optional[int] = None


class IReconocedorOCR(Protocol):
    def extraer_matricula(self, ruta_imagen: str) -> ResultadoOCR:
        ...


class ServicioValidacionCredencial:
    """Implementa RF-01: Decodificación y validación de número de boleta del IPN."""
    PATRON_BOLETA = re.compile(r"^(?:BOLETA:)?(\d{10}|PE\d{8}|PP\d{8})$")

    @classmethod
    def extraer_boleta(cls, cadena_qr: str) -> str:
        limpia = cadena_qr.strip().upper()
        coincidencia = cls.PATRON_BOLETA.match(limpia)
        if not coincidencia:
            raise ValueError(f"Formato de credencial inválido: '{cadena_qr}'")
        return coincidencia.group(1)


class RepositorioHibridoSQLite:
    """
    Implementa RF-03, RF-04 y RNF-06 (Tolerancia a fallos en modo local y sincronización).
    """
    def __init__(self, ruta_bd: str = ":memory:") -> None:
        self.conn = sqlite3.connect(ruta_bd)
        self._crear_esquema()

    def _crear_esquema(self) -> None:
        cursor = self.conn.cursor()
        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS registros_acceso (
                id_registro INTEGER PRIMARY KEY AUTOINCREMENT,
                boleta TEXT NOT NULL,
                matricula TEXT NOT NULL,
                tipo_evento TEXT NOT NULL,
                fecha_hora TEXT NOT NULL,
                confianza_ocr REAL NOT NULL,
                estado TEXT NOT NULL,
                tipo_alerta TEXT NOT NULL,
                ruta_fotografia TEXT,
                id_guardia_resolucion TEXT,
                motivo_resolucion TEXT,
                sincronizado INTEGER NOT NULL DEFAULT 1
            )
            """
        )
        self.conn.commit()

    def guardar(self, reg: RegistroAcceso) -> RegistroAcceso:
        cursor = self.conn.cursor()
        cursor.execute(
            """
            INSERT INTO registros_acceso (
                boleta, matricula, tipo_evento, fecha_hora, confianza_ocr,
                estado, tipo_alerta, ruta_fotografia, id_guardia_resolucion,
                motivo_resolucion, sincronizado
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                reg.boleta,
                reg.matricula,
                reg.tipo_evento.value,
                reg.fecha_hora.isoformat(),
                reg.confianza_ocr,
                reg.estado.value,
                reg.tipo_alerta.value,
                reg.ruta_fotografia,
                reg.id_guardia_resolucion,
                reg.motivo_resolucion,
                1 if reg.sincronizado else 0,
            ),
        )
        self.conn.commit()
        reg.id_registro = cursor.lastrowid
        return reg

    def obtener_ultimo_movimiento_autorizado(self, boleta: str) -> Optional[RegistroAcceso]:
        cursor = self.conn.cursor()
        cursor.execute(
            """
            SELECT id_registro, boleta, matricula, tipo_evento, fecha_hora,
                   confianza_ocr, estado, tipo_alerta, ruta_fotografia,
                   id_guardia_resolucion, motivo_resolucion, sincronizado
            FROM registros_acceso
            WHERE boleta = ?
              AND estado IN ('AUTORIZADO_AUTO', 'AUTORIZADO_MANUAL')
            ORDER BY id_registro DESC
            LIMIT 1
            """,
            (boleta,),
        )
        fila = cursor.fetchone()
        if not fila:
            return None
        return RegistroAcceso(
            id_registro=fila[0],
            boleta=fila[1],
            matricula=fila[2],
            tipo_evento=TipoEvento(fila[3]),
            fecha_hora=datetime.fromisoformat(fila[4]),
            confianza_ocr=fila[5],
            estado=EstadoMovimiento(fila[6]),
            tipo_alerta=TipoAlerta(fila[7]),
            ruta_fotografia=fila[8] or "",
            id_guardia_resolucion=fila[9],
            motivo_resolucion=fila[10],
            sincronizado=bool(fila[11]),
        )

    def actualizar_resolucion_manual(
        self,
        id_registro: int,
        autorizado: bool,
        id_guardia: str,
        motivo: str,
        matricula_corregida: Optional[str] = None,
    ) -> None:
        nuevo_estado = (
            EstadoMovimiento.AUTORIZADO_MANUAL
            if autorizado
            else EstadoMovimiento.DENEGADO_MANUAL
        )
        cursor = self.conn.cursor()
        if matricula_corregida:
            cursor.execute(
                """
                UPDATE registros_acceso
                SET estado = ?, id_guardia_resolucion = ?, motivo_resolucion = ?, matricula = ?
                WHERE id_registro = ?
                """,
                (nuevo_estado.value, id_guardia, motivo, matricula_corregida, id_registro),
            )
        else:
            cursor.execute(
                """
                UPDATE registros_acceso
                SET estado = ?, id_guardia_resolucion = ?, motivo_resolucion = ?
                WHERE id_registro = ?
                """,
                (nuevo_estado.value, id_guardia, motivo, id_registro),
            )
        self.conn.commit()

    def sincronizar_pendientes(self) -> int:
        cursor = self.conn.cursor()
        cursor.execute(
            "UPDATE registros_acceso SET sincronizado = 1 WHERE sincronizado = 0"
        )
        afectados = cursor.rowcount
        self.conn.commit()
        return afectados


class ControladorAccesoRAVE:
    """
    Coordina los casos de uso CU-01 (Entrada), CU-02 (Salida) y CU-03/04 (Resolución de Alertas)
    aplicando las reglas de negocio RN-01 a RN-04 y umbral RNF-02 (90%).
    """
    UMBRAL_CONFIANZA_OCR = 0.90

    def __init__(
        self,
        repositorio: RepositorioHibridoSQLite,
        reconocedor: IReconocedorOCR,
        modo_offline: bool = False,
    ) -> None:
        self.repositorio = repositorio
        self.reconocedor = reconocedor
        self.modo_offline = modo_offline

    @staticmethod
    def normalizar_matricula(placa: str) -> str:
        return re.sub(r"[^A-Z0-9]", "", placa.upper())

    def registrar_entrada(self, codigo_qr: str, ruta_imagen: str) -> RegistroAcceso:
        boleta = ServicioValidacionCredencial.extraer_boleta(codigo_qr)
        res_ocr = self.reconocedor.extraer_matricula(ruta_imagen)
        placa_norm = self.normalizar_matricula(res_ocr.matricula)

        ultimo = self.repositorio.obtener_ultimo_movimiento_autorizado(boleta)
        estado = EstadoMovimiento.AUTORIZADO_AUTO
        alerta = TipoAlerta.NINGUNA

        # RN-04 y RNF-02: Verificar umbral de confianza del OCR
        if res_ocr.confianza < self.UMBRAL_CONFIANZA_OCR or not placa_norm:
            estado = EstadoMovimiento.EN_ALERTA
            alerta = TipoAlerta.BAJA_CONFIANZA_OCR
        elif ultimo and ultimo.tipo_evento == TipoEvento.ENTRADA:
            estado = EstadoMovimiento.EN_ALERTA
            alerta = TipoAlerta.ENTRADA_DUPLICADA

        registro = RegistroAcceso(
            boleta=boleta,
            matricula=placa_norm,
            tipo_evento=TipoEvento.ENTRADA,
            confianza_ocr=res_ocr.confianza,
            estado=estado,
            tipo_alerta=alerta,
            ruta_fotografia=res_ocr.ruta_imagen,
            sincronizado=not self.modo_offline,
        )
        return self.repositorio.guardar(registro)

    def registrar_salida(self, codigo_qr: str, ruta_imagen: str) -> RegistroAcceso:
        boleta = ServicioValidacionCredencial.extraer_boleta(codigo_qr)
        res_ocr = self.reconocedor.extraer_matricula(ruta_imagen)
        placa_norm = self.normalizar_matricula(res_ocr.matricula)

        ultimo = self.repositorio.obtener_ultimo_movimiento_autorizado(boleta)
        estado = EstadoMovimiento.AUTORIZADO_AUTO
        alerta = TipoAlerta.NINGUNA

        # RN-01: Debe existir una entrada previa activa asociada a la boleta
        if ultimo is None or ultimo.tipo_evento != TipoEvento.ENTRADA:
            estado = EstadoMovimiento.EN_ALERTA
            alerta = TipoAlerta.SALIDA_SIN_ENTRADA
        elif res_ocr.confianza < self.UMBRAL_CONFIANZA_OCR or not placa_norm:
            estado = EstadoMovimiento.EN_ALERTA
            alerta = TipoAlerta.BAJA_CONFIANZA_OCR
        elif ultimo.matricula != placa_norm:
            # RN-01 y RF-04: La matrícula de salida no coincide con la de entrada
            estado = EstadoMovimiento.EN_ALERTA
            alerta = TipoAlerta.DISCREPANCIA_MATRICULA

        registro = RegistroAcceso(
            boleta=boleta,
            matricula=placa_norm,
            tipo_evento=TipoEvento.SALIDA,
            confianza_ocr=res_ocr.confianza,
            estado=estado,
            tipo_alerta=alerta,
            ruta_fotografia=res_ocr.ruta_imagen,
            sincronizado=not self.modo_offline,
        )
        return self.repositorio.guardar(registro)
