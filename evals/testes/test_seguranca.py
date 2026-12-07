"""Testes de segurança, privacidade e integridade da skill aprender-com-video.

Uso (na raiz do repositório):
  python -m unittest discover -s evals/testes -v

Não acessam a rede e não usam dados reais: tudo roda em pastas temporárias.
"""
from __future__ import annotations

import ast
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest import mock

RAIZ = Path(__file__).resolve().parents[2]
SCRIPTS = RAIZ / "scripts"
sys.path.insert(0, str(SCRIPTS))

import biblioteca  # noqa: E402
import classificar_link  # noqa: E402
import comum  # noqa: E402
import legendas  # noqa: E402
import limpar  # noqa: E402
import som  # noqa: E402
import quadros  # noqa: E402
import processar  # noqa: E402
import transcrever  # noqa: E402


def rodar(*args, env=None) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *args], capture_output=True, text=True, encoding="utf-8",
                          errors="replace", env=env, cwd=RAIZ, timeout=120)


class TestEscopoDeAcesso(unittest.TestCase):
    """Streaming comercial é bloqueado; nada é acessado para decidir."""

    def test_streaming_bloqueado(self):
        for url in ["https://www.netflix.com/watch/1", "https://primevideo.com/detail/X",
                    "https://www.disneyplus.com/video/1", "https://play.max.com/video/1",
                    "https://globoplay.globo.com/v/1/", "https://tv.apple.com/br/show/x",
                    "https://www.paramountplus.com/x", "https://www.telecineplay.com.br/x",
                    "https://www.amazon.com.br/gp/video/detail/X",
                    "https://play.google.com/store/movies/details?id=x", "netflix.com/title/1"]:
            with self.subTest(url=url):
                r = classificar_link.classificar(url)
                self.assertTrue(r["bloqueado"])
                self.assertEqual(r["tipo"], "streaming_fora_do_escopo")

    def test_dominios_parecidos_nao_enganam(self):
        # Domínio de terceiros que contém o nome de um serviço não é o serviço.
        for url in ["https://netflix.com.exemplo.com/x", "https://falsonetflix.com/x"]:
            with self.subTest(url=url):
                self.assertNotEqual(classificar_link.classificar(url)["tipo"], "streaming_fora_do_escopo")

    def test_publicos_e_educacionais(self):
        self.assertEqual(classificar_link.classificar("https://youtu.be/abc")["tipo"], "publico")
        self.assertEqual(classificar_link.classificar("https://www.instagram.com/reel/x")["tipo"], "publico")
        self.assertEqual(classificar_link.classificar("https://moodle.exemplo.edu.br/x")["tipo"], "educacional")

    def test_titulo_sem_link_nao_e_buscado(self):
        r = classificar_link.classificar("O Rei Leão filme completo")
        self.assertTrue(r["bloqueado"])
        self.assertEqual(r["tipo"], "desconhecido")

    def test_processar_recusa_streaming_sem_criar_midia(self):
        with tempfile.TemporaryDirectory(prefix="acv-") as d:
            p = rodar(str(SCRIPTS / "processar.py"), "https://www.netflix.com/watch/1",
                      "--modo", "entretenimento", "--trabalho", d)
            self.assertEqual(p.returncode, 3, p.stderr)
            self.assertFalse(list(Path(d).glob("midia.*")))
            self.assertFalse((Path(d) / "quadros").exists())


class TestSemCredenciais(unittest.TestCase):
    """yt-dlp nunca recebe cookies, login ou configuração externa."""

    def test_comando_base(self):
        base = comum.yt_dlp_base()
        self.assertIn("--ignore-config", base)
        for proibida in ("--cookies", "--cookies-from-browser", "--username", "--password", "--netrc"):
            self.assertNotIn(proibida, base)
        # O desafio JavaScript é resolvido localmente; nunca baixar componentes remotos.
        self.assertNotIn("--remote-components", base)

    def test_url_vem_depois_de_separador(self):
        # "--" impede que uma URL começando com "-" vire opção do yt-dlp.
        for arq in ("legendas.py", "processar.py"):
            fonte = (SCRIPTS / arq).read_text(encoding="utf-8")
            self.assertIn('"--", url', fonte, arq)

    def test_erro_de_login_classificado_sem_tentar_contornar(self):
        falso = subprocess.CompletedProcess([], 1, stdout="",
                                            stderr="ERROR: Sign in to confirm your age. Use --cookies")
        with mock.patch.object(legendas, "executar", return_value=falso) as m:
            with self.assertRaises(legendas.FonteInacessivel) as ctx:
                legendas.metadados("https://www.youtube.com/watch?v=abc")
        self.assertIn("exige_login", str(ctx.exception))
        self.assertEqual(m.call_count, 1)  # não há nova tentativa com outra configuração

    def test_modelo_whisper_restrito(self):
        p = rodar(str(SCRIPTS / "transcrever.py"), "x.wav", "y.json", "--modelo", "usuario/modelo-qualquer")
        self.assertEqual(p.returncode, 2)


class TestCodigoSeguro(unittest.TestCase):
    """Análise estática de todos os scripts publicados."""

    def arvores(self):
        for arq in list(SCRIPTS.glob("*.py")) + list((RAIZ / "evals" / "ferramentas").glob("*.py")):
            yield arq, ast.parse(arq.read_text(encoding="utf-8"))

    def test_sem_shell_true_nem_execucao_dinamica(self):
        for arq, arv in self.arvores():
            for no in ast.walk(arv):
                if isinstance(no, ast.Call):
                    nome = ast.unparse(no.func)
                    self.assertNotIn(nome, ("os.system", "os.popen", "eval", "exec"), f"{arq.name}:{no.lineno}")
                    for kw in no.keywords:
                        if kw.arg == "shell":
                            self.assertFalse(getattr(kw.value, "value", False), f"{arq.name}:{no.lineno}")

    def test_sem_modulos_de_rede_nos_scripts(self):
        rede = {"requests", "urllib.request", "http.client", "socket", "httpx", "aiohttp"}
        for arq, arv in self.arvores():
            for no in ast.walk(arv):
                if isinstance(no, ast.Import):
                    for a in no.names:
                        self.assertNotIn(a.name, rede, arq.name)
                elif isinstance(no, ast.ImportFrom):
                    self.assertNotIn(no.module, rede, arq.name)

    def test_telemetria_do_hugging_face_desligada(self):
        self.assertIn("HF_HUB_DISABLE_TELEMETRY", (SCRIPTS / "transcrever.py").read_text(encoding="utf-8"))


class TestNomesDePasta(unittest.TestCase):
    def test_sem_travessia_de_diretorio(self):
        for entrada in ["../../etc/passwd", "..\\..\\Windows", "/abs/olute", "C:\\x", "a/../../b"]:
            with self.subTest(entrada=entrada):
                nome = comum.nome_de_pasta(entrada)
                self.assertNotIn("/", nome)
                self.assertNotIn("\\", nome)
                self.assertNotIn("..", nome)
                self.assertNotIn(":", nome)

    def test_nomes_reservados_do_windows(self):
        for reservado in ["CON", "prn", "Aux", "NUL", "COM1", "lpt9"]:
            with self.subTest(nome=reservado):
                self.assertNotEqual(comum.nome_de_pasta(reservado).upper(), reservado.upper())

    def test_nunca_vazio(self):
        self.assertTrue(comum.nome_de_pasta("!!!"))


class TestBiblioteca(unittest.TestCase):
    """A biblioteca fica fora da skill e de repositórios, e não recebe mídia por padrão."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.base = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def com_raiz(self, caminho):
        return mock.patch.dict(os.environ, {"APRENDER_COM_VIDEO_BIBLIOTECA": str(caminho)})

    def test_recusa_dentro_da_pasta_da_skill(self):
        with self.com_raiz(RAIZ / "biblioteca-indevida"):
            with self.assertRaises(SystemExit):
                biblioteca.raiz()

    def test_recusa_dentro_de_repositorio_git(self):
        (self.base / "repo" / ".git").mkdir(parents=True)
        with self.com_raiz(self.base / "repo" / "bib"):
            with self.assertRaises(SystemExit):
                biblioteca.raiz()

    def test_avisa_pasta_sincronizada(self):
        with self.com_raiz(self.base / "OneDrive" / "Documentos" / "Bib"):
            self.assertTrue(biblioteca.raiz()["avisos"])

    def preparar(self, **kw):
        import argparse
        padrao = dict(modo="entretenimento", instituicao=None, curso=None, disciplina=None, modulo=None,
                      aula=None, categoria="Outros", titulo="Teste", trabalho=None, substituir=False,
                      copiar_midia=False)
        padrao.update(kw)
        return biblioteca.preparar(argparse.Namespace(**padrao))

    def test_destino_fica_dentro_da_raiz(self):
        raiz = self.base / "bib"
        with self.com_raiz(raiz):
            r = self.preparar(titulo="../../../fora")
        self.assertTrue(comum.esta_dentro(Path(r["destino"]), raiz))

    def test_categoria_invalida(self):
        with self.com_raiz(self.base / "bib"):
            with self.assertRaises(SystemExit):
                self.preparar(categoria="../Educacao")

    def test_midia_nao_copiada_por_padrao(self):
        trabalho = self.base / "acv-x"
        (trabalho / "fontes").mkdir(parents=True)
        (trabalho / "midia.mp4").write_bytes(b"x")
        (trabalho / "transcricao-bruta.md").write_text("t", encoding="utf-8")
        with self.com_raiz(self.base / "bib"):
            r = self.preparar(trabalho=str(trabalho))
            destino = Path(r["destino"])
            self.assertFalse(list(destino.rglob("*.mp4")))
            self.assertIn("fontes/transcricao-bruta.md", r["copiados"])
            r2 = self.preparar(titulo="Com midia", trabalho=str(trabalho), copiar_midia=True)
            self.assertTrue(list(Path(r2["destino"]).rglob("video-original.mp4")))

    def test_nao_sobrescreve_versao_anterior(self):
        with self.com_raiz(self.base / "bib"):
            r1 = self.preparar()
            (Path(r1["destino"]) / "00-indice.md").write_text("antigo", encoding="utf-8")
            r2 = self.preparar()
        self.assertNotEqual(r1["destino"], r2["destino"])
        self.assertEqual((Path(r1["destino"]) / "00-indice.md").read_text(encoding="utf-8"), "antigo")


class TestLimpeza(unittest.TestCase):
    """limpar.py só apaga pastas temporárias criadas pela skill."""

    def test_recusa_pasta_sem_prefixo(self):
        with tempfile.TemporaryDirectory(prefix="outra-") as d:
            self.assertFalse(limpar.limpar(Path(d))["apagada"])
            self.assertTrue(Path(d).exists())

    def test_recusa_pasta_fora_do_temp(self):
        # Simula uma pasta temporária do sistema em outro lugar, para que o teste não
        # dependa de onde o repositório foi clonado.
        falso_temp = Path(tempfile.mkdtemp(prefix="temp-falso-"))
        alvo = RAIZ / "acv-nao-apagar"
        self.addCleanup(lambda: falso_temp.rmdir())
        patcher = mock.patch("tempfile.gettempdir", return_value=str(falso_temp))
        patcher.start()
        self.addCleanup(patcher.stop)
        alvo.mkdir(exist_ok=True)
        (alvo / comum.MARCADOR).write_text("x", encoding="utf-8")
        try:
            self.assertFalse(limpar.limpar(alvo)["apagada"])
            self.assertTrue(alvo.exists())
        finally:
            (alvo / comum.MARCADOR).unlink()
            alvo.rmdir()

    def test_recusa_sem_marcador_e_aceita_com_marcador(self):
        d = Path(tempfile.mkdtemp(prefix="acv-"))
        self.assertFalse(limpar.limpar(d)["apagada"])
        (d / comum.MARCADOR).write_text("x", encoding="utf-8")
        self.assertTrue(limpar.limpar(d)["apagada"])
        self.assertFalse(d.exists())


class TestIntegridadeDosDados(unittest.TestCase):
    """O tratamento das legendas não perde nem inventa fala."""

    def test_legenda_rolante_sem_duplicar_e_sem_tags(self):
        vtt = ("WEBVTT\n\n00:00:01.000 --> 00:00:03.000\nolá <c>turma</c>\n\n"
               "00:00:03.000 --> 00:00:03.010\nolá turma\n\n"
               "00:00:03.010 --> 00:00:05.000\nolá turma\nhoje &amp; amanhã\n\n"
               "00:00:05.000 --> 00:00:07.000\n<script>alert(1)</script> texto\n")
        with tempfile.TemporaryDirectory() as d:
            arq = Path(d) / "x.vtt"
            arq.write_text(vtt, encoding="utf-8")
            segs = legendas.vtt_para_segmentos(arq)
        textos = [s["texto"] for s in segs]
        self.assertEqual(textos[0], "olá turma")
        self.assertEqual(textos[1], "hoje & amanhã")
        self.assertEqual(textos.count("olá turma"), 1)
        self.assertNotIn("<", " ".join(textos))
        self.assertEqual(segs[0]["inicio"], 1.0)

    def test_prioridade_da_legenda_oficial(self):
        meta = {"language": "pt", "legendas_manuais": ["en", "pt-BR"], "legendas_automaticas": ["pt", "pt-orig"]}
        self.assertEqual(legendas.escolher_legenda(meta, None), ("pt-BR", False))
        meta = {"language": "pt", "legendas_manuais": [], "legendas_automaticas": ["en", "pt-orig"]}
        self.assertEqual(legendas.escolher_legenda(meta, None), ("pt-orig", True))
        self.assertIsNone(legendas.escolher_legenda({"legendas_manuais": [], "legendas_automaticas": []}, None))


class TestMapaDeSom(unittest.TestCase):
    def test_som_sem_fala_exclui_silencios(self):
        r = som.som_sem_fala([{"de": 0.0, "ate": 30.0}], [{"de": 10.0, "ate": 20.0}])
        self.assertEqual(r, [{"de": 0.0, "ate": 10.0}, {"de": 20.0, "ate": 30.0}])

    def test_lacuna_toda_em_silencio(self):
        self.assertEqual(som.som_sem_fala([{"de": 5.0, "ate": 25.0}], [{"de": 0.0, "ate": 30.0}]), [])

    def test_sem_silencio_tudo_e_som(self):
        self.assertEqual(som.som_sem_fala([{"de": 0.0, "ate": 12.0}], []), [{"de": 0.0, "ate": 12.0}])


class TestCorrecoesDaIteracao2(unittest.TestCase):
    class P:  # palavra do Whisper
        def __init__(self, word, start, end, probability=0.9):
            self.word, self.start, self.end, self.probability = word, start, end, probability

    def test_divide_segmento_em_pausa_longa(self):
        P = self.P
        grupos = transcrever.dividir_em_pausas([P(" Na", 27.5, 28.8, 0.26), P(" tabela", 60.2, 60.8)])
        self.assertEqual(len(grupos), 2)

    def test_nao_divide_fala_continua(self):
        P = self.P
        self.assertEqual(len(transcrever.dividir_em_pausas([P(" a", 1.0, 1.2), P(" b", 1.5, 2.0)])), 1)

    def test_motivo_de_erro_sem_enderecos(self):
        url = "https://rr1.googlevideo.com/x?" + "s" + "ig=abc"  # montada em partes para o verificador
        m = processar._motivo_erro("ERROR: unable to download " + url)
        self.assertNotIn("googlevideo", m)
        self.assertNotIn("sig=", m)

    def test_categoria_de_musica(self):
        self.assertIn("Musica-e-Videoclipes", biblioteca.CATEGORIAS)

    def test_quadro_parado_nao_vira_lacuna(self):
        from PIL import Image
        with tempfile.TemporaryDirectory() as d:
            a, b = Path(d) / "a.png", Path(d) / "b.png"
            Image.new("L", (320, 180), 0).save(a)
            im = Image.new("L", (320, 180), 0)
            im.paste(255, (150, 80, 160, 90))  # objeto pequeno: ~0,2% da imagem
            im.save(b)
            mudou = quadros.fracao_alterada(quadros.miniatura(a), quadros.miniatura(b))
            self.assertGreater(mudou, 0.0)
            self.assertLess(mudou, 0.02)


class TestInstaladorOCR(unittest.TestCase):
    def test_hashes_fixos_e_origem_oficial(self):
        import importlib.util
        caminho = SCRIPTS.parent / "instalacao" / "instalar_portugues_ocr.py"
        spec = importlib.util.spec_from_file_location("instalador", caminho)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        self.assertTrue(mod.BASE.startswith("https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/"))
        for nome, h in mod.ARQUIVOS.items():
            self.assertRegex(h, r"^[0-9a-f]{64}$", nome)


class TestPublicacao(unittest.TestCase):
    """O repositório passa no verificador de publicação (sem erros)."""

    def test_verificador_sem_erros(self):
        p = rodar(str(RAIZ / "evals" / "ferramentas" / "verificar_publicacao.py"))
        self.assertEqual(p.returncode, 0, p.stdout[-3000:])


if __name__ == "__main__":
    unittest.main()
