import os, sys, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from confere_link import conferir, main

class T(unittest.TestCase):
    def test_latino_ok(self):
        r = conferir("https://amazon.com/ofertas")
        self.assertFalse(r["suspeito"]); self.assertEqual(r["codigo"], "amazon.com")
    def test_a_cirilico(self):
        r = conferir("https://аmazon.com")
        self.assertTrue(r["suspeito"]); self.assertTrue(r["codigo"].startswith("xn--"))
        self.assertEqual(r["impostoras"][0]["codigo"], "U+0430"); self.assertEqual(r["impostoras"][0]["parece"], "a")
        self.assertEqual(r["parece_com"], "amazon.com")
    def test_todo_cirilico(self):
        r = conferir("аррӏе.com")   # exemplo público de 2017
        self.assertTrue(r["suspeito"]); self.assertEqual(r["parece_com"], "apple.com")
    def test_forma_xn_de_entrada(self):
        r = conferir(conferir("аmazon.com")["codigo"])
        self.assertTrue(r["suspeito"]); self.assertEqual(r["visivel"], "аmazon.com")
    def test_acento_legitimo(self):
        r = conferir("https://açaí.com.br")
        self.assertFalse(r["suspeito"]); self.assertTrue(r["tem_xn"])
    def test_sem_esquema_e_porta(self):
        self.assertFalse(conferir("https://linnoff88-dev.github.io/arckhe-confere-link/arckhe-confere-link:443/x")["suspeito"])
    def test_vazio(self):
        self.assertEqual(main([""]), 2)
    def test_saida(self):
        self.assertEqual(main(["amazon.com"]), 0); self.assertEqual(main(["аmazon.com"]), 1)

if __name__ == "__main__":
    unittest.main()
