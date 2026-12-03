import unittest

from hola import saludo


class HelloWorldTests(unittest.TestCase):
    def test_saludo(self):
        self.assertEqual(saludo(), "Hello, World!")
