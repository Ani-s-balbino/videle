"""Funções compartilhadas pelos scripts da skill videle.

Somente biblioteca padrão. Nenhuma função aqui acessa a rede.
"""
from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
from pathlib import Path

PASTA_SCRIPTS = Path(__file__).resolve().parent
PASTA_SKILL = PASTA_SCRIPTS.parent
PREFIXO_TEMP = "videle-"
MARCADOR = ".videle"  # prova de que a pasta foi criada pela skill

# Locais onde o Tesseract costuma ficar quando não está no PATH.
_TESSERACT_CANDIDATOS = [
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
    "/opt/homebrew/bin/tesseract",
    "/usr/local/bin/tesseract",
    "/usr/bin/tesseract",
]


def configurar_saida_utf8() -> None:
    """Evita erros de codificação no console do Windows."""
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass


def localizar(programa: str) -> str | None:
    """Devolve o caminho de um executável ou None."""
    caminho = shutil.which(programa)
    if caminho:
        return caminho
    if programa == "tesseract":
        for candidato in _TESSERACT_CANDIDATOS:
            if Path(candidato).is_file():
                return candidato
    if programa in ("ffmpeg", "ffprobe") and os.name == "nt":
        # winget instala o FFmpeg em uma pasta de pacotes que pode não estar no PATH
        # da sessão atual até reiniciar o terminal.
        base = Path(os.environ.get("LOCALAPPDATA", "")) / "Microsoft" / "WinGet" / "Packages"
        if base.is_dir():
            for achado in base.glob(f"Gyan.FFmpeg*/*/bin/{programa}.exe"):
                return str(achado)
    return None


def executar(cmd: list[str], timeout: int | None = None) -> subprocess.CompletedProcess:
    """Executa um comando sem shell, capturando a saída como texto UTF-8."""
    return subprocess.run(
        cmd,
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=timeout,
        check=False,
    )


def yt_dlp_base() -> list[str]:
    """Comando base do yt-dlp.

    --ignore-config impede que uma configuração global do usuário adicione
    cookies ou credenciais sem que a skill perceba. A skill nunca passa
    --cookies, --cookies-from-browser, --username ou --password.
    """
    base = [sys.executable, "-m", "yt_dlp", "--ignore-config", "--no-playlist", "--no-warnings"]
    # O YouTube exige um ambiente JavaScript. O yt-dlp usa o Deno por padrão; se ele
    # não existir e o Node.js existir, usa o Node. O código que resolve o desafio vem
    # do pacote local yt-dlp-ejs; nada é baixado durante a execução.
    if not shutil.which("deno") and shutil.which("node"):
        base += ["--js-runtimes", "node"]
    return base


def ts(segundos: float | None) -> str:
    """Formata segundos como HH:MM:SS."""
    if segundos is None:
        return "??:??:??"
    segundos = max(0, int(round(segundos)))
    h, resto = divmod(segundos, 3600)
    m, s = divmod(resto, 60)
    return f"{h:02d}:{m:02d}:{s:02d}"


def nome_de_pasta(texto: str, limite: int = 80) -> str:
    """Transforma um título em nome de pasta legível e portátil.

    Remove acentos e caracteres proibidos em Windows/macOS/Linux, mantém
    palavras separadas por hífen. Nunca gera nomes aleatórios.
    """
    texto = unicodedata.normalize("NFKD", texto or "")
    texto = "".join(c for c in texto if not unicodedata.combining(c))
    texto = re.sub(r"[^A-Za-z0-9]+", "-", texto).strip("-")
    texto = re.sub(r"-{2,}", "-", texto)
    if not texto:
        texto = "Sem-titulo"
    texto = texto[:limite].rstrip("-")
    if texto.upper() in _RESERVADOS_WINDOWS:
        texto += "-video"
    return texto


# Nomes que o Windows não aceita como pasta, com ou sem extensão.
_RESERVADOS_WINDOWS = {"CON", "PRN", "AUX", "NUL", *(f"COM{i}" for i in range(1, 10)),
                       *(f"LPT{i}" for i in range(1, 10))}


def gravar_json(caminho: Path, dados) -> None:
    caminho.parent.mkdir(parents=True, exist_ok=True)
    caminho.write_text(json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8")


def ler_json(caminho: Path):
    return json.loads(Path(caminho).read_text(encoding="utf-8"))


def imprimir_json(dados) -> None:
    print(json.dumps(dados, ensure_ascii=False, indent=2))


def esta_dentro(filho: Path, pai: Path) -> bool:
    try:
        Path(filho).resolve().relative_to(Path(pai).resolve())
        return True
    except ValueError:
        return False
