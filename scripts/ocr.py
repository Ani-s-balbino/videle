"""OCR local dos quadros com Tesseract (opcional).

Uso: python ocr.py <pasta-dos-quadros> [--idiomas por+eng]

Lê quadros.json, roda o Tesseract em cada quadro e grava o texto em
quadros.json (campo "ocr"). Se o Tesseract não existir, sai sem erro e avisa:
o Claude ainda pode ler o texto olhando as imagens.
"""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import configurar_saida_utf8, executar, gravar_json, imprimir_json, ler_json, localizar  # noqa: E402


def pasta_tessdata_extra() -> Path:
    """Pasta do usuário onde idiomas extras podem ser colocados sem permissão de administrador."""
    base = os.environ.get("LOCALAPPDATA") or os.path.expanduser("~/.local/share")
    atual = Path(base) / "videle" / "tessdata"
    antiga = Path(base) / "aprender-com-video" / "tessdata"  # nome usado até a versão 1.0.0
    return antiga if antiga.is_dir() and not atual.is_dir() else atual


def idiomas_disponiveis(tesseract: str) -> tuple[set[str], str | None]:
    extra = pasta_tessdata_extra()
    args = [tesseract, "--list-langs"]
    usar_extra = extra.is_dir() and any(extra.glob("*.traineddata"))
    if usar_extra:
        args = [tesseract, "--tessdata-dir", str(extra), "--list-langs"]
    p = executar(args, timeout=30)
    langs = {l.strip() for l in p.stdout.splitlines()[1:] if l.strip()}
    return langs, (str(extra) if usar_extra else None)


def escolher_idiomas(pedidos: str, disponiveis: set[str]) -> str:
    validos = [l for l in pedidos.split("+") if l in disponiveis]
    return "+".join(validos) if validos else ("eng" if "eng" in disponiveis else "")


def ocr_pasta(pasta: Path, idiomas: str = "por+eng", minimo_caracteres: int = 4) -> dict:
    tesseract = localizar("tesseract")
    indice_arq = pasta / "quadros.json"
    indice = ler_json(indice_arq)
    if not tesseract:
        indice["ocr_status"] = "indisponivel: Tesseract não instalado"
        gravar_json(indice_arq, indice)
        return {"ocr": False, "motivo": indice["ocr_status"]}
    disponiveis, tessdata = idiomas_disponiveis(tesseract)
    langs = escolher_idiomas(idiomas, disponiveis)
    if not langs:
        indice["ocr_status"] = "indisponivel: nenhum idioma do Tesseract instalado"
        gravar_json(indice_arq, indice)
        return {"ocr": False, "motivo": indice["ocr_status"]}

    com_texto = 0
    for q in indice["quadros"]:
        cmd = [tesseract]
        if tessdata:
            cmd += ["--tessdata-dir", tessdata]
        cmd += [str(pasta / q["arquivo"]), "stdout", "-l", langs, "--psm", "3"]
        p = executar(cmd, timeout=120)
        linhas = [l.strip() for l in p.stdout.splitlines() if l.strip()]
        # Descarta ruído típico de OCR em cenas sem texto (linhas de 1-2 símbolos).
        linhas = [l for l in linhas if sum(c.isalnum() for c in l) >= 3]
        texto = "\n".join(linhas)
        if len(texto) >= minimo_caracteres:
            q["ocr"] = texto
            com_texto += 1
    aviso = None
    if "por" not in langs and com_texto:
        aviso = ("OCR rodou sem o idioma português; acentos podem sair errados. "
                 "Confira o texto olhando o quadro.")
    indice["ocr_status"] = f"ok ({langs})" + (f"; {aviso}" if aviso else "")
    gravar_json(indice_arq, indice)
    return {"ocr": True, "idiomas": langs, "quadros_com_texto": com_texto, "aviso": aviso}


def main() -> int:
    configurar_saida_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("pasta")
    ap.add_argument("--idiomas", default="por+eng")
    a = ap.parse_args()
    imprimir_json(ocr_pasta(Path(a.pasta), a.idiomas))
    return 0


if __name__ == "__main__":
    sys.exit(main())
