import unittest

from envio import coste_envio


class Envio(unittest.TestCase):
    def test_gratis_desde_60(self):
        self.assertEqual(coste_envio(60.0, "peninsula"), 0.0)

    def test_pedido_pequeno(self):
        self.assertEqual(coste_envio(30.0, "peninsula"), 4.95)

    def test_canarias(self):
        self.assertEqual(coste_envio(100.0, "canarias"), 12.95)


if __name__ == "__main__":
    unittest.main()
