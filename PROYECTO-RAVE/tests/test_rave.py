"""
Suite de Pruebas Unitarias y de Aceptación para el Sistema RAVE (ESCOM - IPN).
Ejecutar con: python -m unittest discover -s tests -v
"""
import unittest
import sys
import os

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from rave_core import (
    ControladorAccesoRAVE,
    EstadoMovimiento,
    RepositorioHibridoSQLite,
    ResultadoOCR,
    ServicioValidacionCredencial,
    TipoAlerta,
    TipoEvento,
)


class SimuladorOCRFijo:
    def __init__(self, matricula: str, confianza: float, tiempo_ms: float = 420.0) -> None:
        self.matricula = matricula
        self.confianza = confianza
        self.tiempo_ms = tiempo_ms

    def extraer_matricula(self, ruta_imagen: str) -> ResultadoOCR:
        return ResultadoOCR(
            matricula=self.matricula,
            confianza=self.confianza,
            ruta_imagen=ruta_imagen,
            tiempo_ms=self.tiempo_ms,
        )


class PruebasAceptacionRAVE(unittest.TestCase):
    def setUp(self) -> None:
        self.repo = RepositorioHibridoSQLite(":memory:")

    def test_PA01_entrada_exitosa_y_salida_coincidente(self) -> None:
        """PA-01 (RF-01, RF-02, RF-03, RF-04): Entrada y salida legítima con matrícula coincidente."""
        ocr = SimuladorOCRFijo(matricula="M78-KLP", confianza=0.96)
        ctrl = ControladorAccesoRAVE(self.repo, ocr)

        reg_entrada = ctrl.registrar_entrada("BOLETA:2023630145", "capturas/ent_01.jpg")
        self.assertEqual(reg_entrada.estado, EstadoMovimiento.AUTORIZADO_AUTO)
        self.assertEqual(reg_entrada.tipo_alerta, TipoAlerta.NINGUNA)
        self.assertEqual(reg_entrada.matricula, "M78KLP")

        reg_salida = ctrl.registrar_salida("2023630145", "capturas/sal_01.jpg")
        self.assertEqual(reg_salida.estado, EstadoMovimiento.AUTORIZADO_AUTO)
        self.assertEqual(reg_salida.tipo_alerta, TipoAlerta.NINGUNA)

    def test_PA02_alerta_por_discrepancia_de_matricula_en_salida(self) -> None:
        """PA-02 (RN-01, RF-04, RF-05): Alerta crítica cuando la matrícula de salida no coincide."""
        ctrl_ent = ControladorAccesoRAVE(self.repo, SimuladorOCRFijo("M78-KLP", 0.95))
        ctrl_ent.registrar_entrada("2023630145", "capturas/ent_02.jpg")

        ctrl_sal = ControladorAccesoRAVE(self.repo, SimuladorOCRFijo("X99-ZZZ", 0.94))
        reg_salida = ctrl_sal.registrar_salida("2023630145", "capturas/sal_02.jpg")

        self.assertEqual(reg_salida.estado, EstadoMovimiento.EN_ALERTA)
        self.assertEqual(reg_salida.tipo_alerta, TipoAlerta.DISCREPANCIA_MATRICULA)

    def test_PA03_alerta_por_salida_sin_entrada_previa(self) -> None:
        """PA-03 (RN-01, RF-05): Alerta cuando una boleta intenta salir sin registro de entrada activo."""
        ctrl = ControladorAccesoRAVE(self.repo, SimuladorOCRFijo("G12-ABC", 0.93))
        reg_salida = ctrl.registrar_salida("2022630999", "capturas/sal_03.jpg")

        self.assertEqual(reg_salida.estado, EstadoMovimiento.EN_ALERTA)
        self.assertEqual(reg_salida.tipo_alerta, TipoAlerta.SALIDA_SIN_ENTRADA)

    def test_PA04_alerta_baja_confianza_ocr_y_resolucion_manual_guardia(self) -> None:
        """PA-04 (RN-04, RF-06, RNF-02): OCR con confianza < 90% dispara revisión manual del guardia."""
        ctrl = ControladorAccesoRAVE(self.repo, SimuladorOCRFijo("M7?-KLP", 0.72))
        reg = ctrl.registrar_entrada("2023630145", "capturas/ent_borrosa.jpg")

        self.assertEqual(reg.estado, EstadoMovimiento.EN_ALERTA)
        self.assertEqual(reg.tipo_alerta, TipoAlerta.BAJA_CONFIANZA_OCR)

        # El guardia revisa la fotografía y autoriza corrigiendo la matrícula en <= 3 clics
        self.repo.actualizar_resolucion_manual(
            id_registro=reg.id_registro,
            autorizado=True,
            id_guardia="GUARDIA-TURNO-01",
            motivo="Placa salpicada de lodo, verificada visualmente contra tarjeta de circulación",
            matricula_corregida="M78KLP",
        )
        actualizado = self.repo.obtener_ultimo_movimiento_autorizado("2023630145")
        self.assertIsNotNone(actualizado)
        self.assertEqual(actualizado.estado, EstadoMovimiento.AUTORIZADO_MANUAL)
        self.assertEqual(actualizado.matricula, "M78KLP")

    def test_PA05_operacion_offline_y_sincronizacion_diferida(self) -> None:
        """PA-05 (RNF-06): Operación local sin red y sincronización posterior."""
        ctrl_offline = ControladorAccesoRAVE(
            self.repo, SimuladorOCRFijo("K45-RTY", 0.97), modo_offline=True
        )
        reg = ctrl_offline.registrar_entrada("2021630555", "capturas/offline_01.jpg")
        self.assertFalse(reg.sincronizado)

        sincronizados = self.repo.sincronizar_pendientes()
        self.assertEqual(sincronizados, 1)

    def test_PA06_rechazo_credencial_formato_invalido(self) -> None:
        """PA-06 (RF-01): Rechazo de código QR corrupto o ajeno al formato institucional."""
        with self.assertRaises(ValueError):
            ServicioValidacionCredencial.extraer_boleta("QR_INVALIDO_123")


if __name__ == "__main__":
    unittest.main(verbosity=2)
