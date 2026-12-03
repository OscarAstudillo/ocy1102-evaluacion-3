import unittest

from app import app


class FlaskTests(unittest.TestCase):
    def setUp(self):
        self.client = app.test_client()

    def test_saludo(self):
        result = self.client.get("/hello", query_string={"name": "TEST"})
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.get_data(as_text=True), "Hello, TEST!")

    def test_marcado_inocuo_se_entrega_como_texto(self):
        result = self.client.get("/hello", query_string={"name": "<b>TEST</b>"})
        self.assertEqual(result.status_code, 200)
        self.assertEqual(result.mimetype, "text/plain")
        self.assertEqual(result.get_data(as_text=True), "Hello, <b>TEST</b>!")
        self.assertEqual(result.headers["X-Content-Type-Options"], "nosniff")
        self.assertIn("default-src 'none'", result.headers["Content-Security-Policy"])

    def test_salud(self):
        self.assertEqual(self.client.get("/health").json, {"status": "ok"})

    def test_metricas_registran_solicitudes(self):
        self.client.get("/hello")
        result = self.client.get("/metrics")
        self.assertIn(b'lab_http_requests_total{route="hello",status="200"}', result.data)
