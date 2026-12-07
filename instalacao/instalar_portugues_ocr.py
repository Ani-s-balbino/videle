"""Instala o português (e o inglês) para o OCR do Tesseract, sem administrador.

Uso:
  python instalacao/instalar_portugues_ocr.py            instala por e eng
  python instalacao/instalar_portugues_ocr.py --verificar  só mostra o que está instalado

O que faz:
- Baixa por.traineddata e eng.traineddata do repositório oficial do Tesseract
  (tesseract-ocr/tessdata_fast, versão 4.1.0), por HTTPS.
- Confere o SHA-256 de cada arquivo antes de gravar. Se não bater, nada é gravado.
- Grava na pasta do usuário que a skill já usa:
    Windows: %LOCALAPPDATA%\\videle\\tessdata
    macOS e Linux: ~/.local/share/videle/tessdata
- Não mexe na instalação do Tesseract nem no sistema.

Este script fica fora de scripts/ de propósito: os scripts de uso diário da skill
não acessam a rede. Ele só roda quando a pessoa decide instalar o idioma.
Requer o Tesseract instalado (veja docs/INSTALACAO.md).
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import tempfile
import urllib.request
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RAIZ / "scripts"))
from comum import configurar_saida_utf8, executar, localizar  # noqa: E402
from ocr import pasta_tessdata_extra  # noqa: E402

VERSAO = "4.1.0"
BASE = f"https://raw.githubusercontent.com/tesseract-ocr/tessdata_fast/{VERSAO}/"
ARQUIVOS = {
    # SHA-256 dos arquivos da versão 4.1.0 do tessdata_fast.
    "por.traineddata": "c4932b937207a9514b7514d518b931a99938c02a28a5a5a553f8599ed58b7deb",
    "eng.traineddata": "7d4322bd2a7749724879683fc3912cb542f19906c83bcc1a52132556427170b2",
}
TAMANHO_MAXIMO = 50 * 1024 * 1024


def baixar(nome: str) -> bytes:
    req = urllib.request.Request(BASE + nome, headers={"User-Agent": "videle"})
    with urllib.request.urlopen(req, timeout=120) as r:  # noqa: S310 - endereço fixo, HTTPS
        dados = r.read(TAMANHO_MAXIMO + 1)
    if len(dados) > TAMANHO_MAXIMO:
        raise SystemExit(f"{nome}: arquivo maior que o esperado; instalação cancelada.")
    return dados


def idiomas(pasta: Path | None) -> list[str]:
    tesseract = localizar("tesseract")
    if not tesseract:
        return []
    cmd = [tesseract] + (["--tessdata-dir", str(pasta)] if pasta else []) + ["--list-langs"]
    p = executar(cmd, timeout=60)
    return [l.strip() for l in (p.stdout + p.stderr).splitlines()[1:] if l.strip() and " " not in l.strip()]


def main() -> int:
    configurar_saida_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--verificar", action="store_true")
    a = ap.parse_args()

    if not localizar("tesseract"):
        print("O Tesseract não está instalado. Instale-o primeiro (docs/INSTALACAO.md).")
        return 5
    destino = pasta_tessdata_extra()
    print(f"Pasta de idiomas da skill: {destino}")
    print(f"Idiomas do Tesseract (sistema): {', '.join(idiomas(None)) or 'nenhum'}")
    if destino.is_dir():
        print(f"Idiomas na pasta da skill: {', '.join(idiomas(destino)) or 'nenhum'}")
    if a.verificar:
        return 0

    destino.mkdir(parents=True, exist_ok=True)
    for nome, esperado in ARQUIVOS.items():
        alvo = destino / nome
        if alvo.exists() and hashlib.sha256(alvo.read_bytes()).hexdigest() == esperado:
            print(f"{nome}: já instalado.")
            continue
        print(f"{nome}: baixando de github.com/tesseract-ocr/tessdata_fast ({VERSAO})...")
        dados = baixar(nome)
        obtido = hashlib.sha256(dados).hexdigest()
        if obtido != esperado:
            print(f"{nome}: o SHA-256 não confere (esperado {esperado}, obtido {obtido}). Nada foi gravado.")
            return 5
        with tempfile.NamedTemporaryFile(dir=destino, delete=False) as tmp:
            tmp.write(dados)
        Path(tmp.name).replace(alvo)
        print(f"{nome}: instalado ({len(dados) // 1024} KB, SHA-256 conferido).")

    final = idiomas(destino)
    print(f"Idiomas disponíveis para a skill agora: {', '.join(final)}")
    return 0 if "por" in final else 5


if __name__ == "__main__":
    sys.exit(main())
