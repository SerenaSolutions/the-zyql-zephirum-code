# SPDX-License-Identifier: Apache-2.0
"""Portao de sanidade do livro: o repositorio nao pode afirmar o que o artefato nega.

Motivo medido em 01/12/2026: o README declarava 305 paginas e o PDF tinha 315.
O CI passava porque o workflow, ao detectar HTML estatico, nao executava teste algum.
"""
import os
import re
import unittest

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PDF = os.path.join(RAIZ, "THE-ZYQL-ZEPHIRUM-CODE.pdf")
HTML = os.path.join(RAIZ, "THE-ZYQL-ZEPHIRUM-CODE.html")
README = os.path.join(RAIZ, "README.md")
CITATION = os.path.join(RAIZ, "CITATION.cff")


def ler(caminho):
    with open(caminho, encoding="utf-8", errors="ignore") as f:
        return f.read()


def paginas_do_pdf():
    from pypdf import PdfReader
    return len(PdfReader(PDF).pages)


class ArtefatosExistem(unittest.TestCase):
    def test_pdf_html_readme_citation_presentes(self):
        minimos = {PDF: 100_000, HTML: 10_000, README: 1_000, CITATION: 200}
        for caminho, minimo in minimos.items():
            with self.subTest(arquivo=os.path.basename(caminho)):
                self.assertTrue(os.path.isfile(caminho), f"ausente: {caminho}")
                self.assertGreater(os.path.getsize(caminho), minimo, "arquivo suspeito de vazio")

    def test_html_tem_titulo(self):
        self.assertRegex(ler(HTML), r"<title>[^<]{5,}</title>", "HTML sem titulo legivel")


class ContagemDePaginas(unittest.TestCase):
    def test_readme_nao_contradiz_o_pdf(self):
        try:
            real = paginas_do_pdf()
        except ImportError:
            self.skipTest("pypdf ausente: contagem nao medida")
        texto = ler(README)
        declaradas = [int(n) for n in re.findall(r"\*?\*?(\d{2,4})\*?\*?\s*(?:pages|pp\.)", texto)]
        self.assertTrue(declaradas, "README nao declara contagem de paginas")
        for n in set(declaradas):
            with self.subTest(declarado=n, medido=real):
                self.assertEqual(n, real, f"README declara {n} paginas, PDF tem {real}")


class CitationValida(unittest.TestCase):
    CAMPOS = ("cff-version", "message", "title", "authors", "license")

    def test_campos_obrigatorios(self):
        texto = ler(CITATION)
        for campo in self.CAMPOS:
            with self.subTest(campo=campo):
                self.assertRegex(texto, rf"(?m)^{re.escape(campo)}\s*:", f"CITATION sem {campo}")

    def test_titulo_bate_com_o_readme(self):
        citacao = ler(CITATION)
        m = re.search(r'(?m)^title:\s*"?([^"\n]+)"?', citacao)
        self.assertIsNotNone(m, "CITATION sem titulo")
        titulo = m.group(1).strip().strip('"')
        self.assertIn(titulo.upper(), ler(README).upper(), "titulo do CITATION ausente no README")


class LinksRelativos(unittest.TestCase):
    def test_arquivos_linkados_existem(self):
        for alvo in re.findall(r"\]\(([^)]+)\)", ler(README)):
            if alvo.startswith(("http://", "https://", "#", "mailto:")):
                continue
            with self.subTest(alvo=alvo):
                self.assertTrue(os.path.exists(os.path.join(RAIZ, alvo)), f"link quebrado: {alvo}")


if __name__ == "__main__":
    unittest.main()
