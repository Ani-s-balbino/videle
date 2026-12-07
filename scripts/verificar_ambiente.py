"""Verifica as dependências locais da skill. Não instala nada e não acessa a rede.

Uso: python verificar_ambiente.py
"""
from __future__ import annotations

import importlib.util
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import configurar_saida_utf8, executar, imprimir_json, localizar  # noqa: E402


def versao(cmd: list[str]) -> str | None:
    try:
        p = executar(cmd, timeout=30)
    except (OSError, Exception):  # noqa: BLE001
        return None
    saida = (p.stdout or p.stderr).strip().splitlines()
    return saida[0][:120] if saida else None


def main() -> int:
    configurar_saida_utf8()
    r: dict = {"python": sys.version.split()[0], "ferramentas": {}, "modulos": {}, "faltando": []}
    for prog, args in (("ffmpeg", ["-version"]), ("ffprobe", ["-version"]), ("tesseract", ["--version"])):
        caminho = localizar(prog)
        r["ferramentas"][prog] = {"caminho": caminho, "versao": versao([caminho, *args]) if caminho else None}
    for mod in ("yt_dlp", "faster_whisper", "PIL"):
        r["modulos"][mod] = importlib.util.find_spec(mod) is not None
    if r["modulos"]["yt_dlp"]:
        r["modulos"]["yt_dlp_versao"] = versao([sys.executable, "-m", "yt_dlp", "--version"])

    if not r["ferramentas"]["ffmpeg"]["caminho"] or not r["ferramentas"]["ffprobe"]["caminho"]:
        r["faltando"].append("FFmpeg/FFprobe (obrigatório para quadros e áudio)")
    if not r["modulos"]["yt_dlp"]:
        r["faltando"].append("yt-dlp (obrigatório para links)")
    if not r["modulos"]["faster_whisper"]:
        r["faltando"].append("faster-whisper (obrigatório quando não há legenda)")
    if not r["modulos"]["PIL"]:
        r["faltando"].append("Pillow (obrigatório para deduplicar quadros)")
    if not r["ferramentas"]["tesseract"]["caminho"]:
        r["opcional_ausente"] = ["Tesseract OCR (opcional; sem ele o texto dos slides é lido só pelas imagens)"]
    else:
        import ocr
        langs, _ = ocr.idiomas_disponiveis(r["ferramentas"]["tesseract"]["caminho"])
        r["tesseract_idiomas"] = sorted(langs)
        if "por" not in langs:
            r["opcional_ausente"] = ["Idioma português do Tesseract (por.traineddata); veja docs/INSTALACAO.md"]
    r["pronto"] = not r["faltando"]
    imprimir_json(r)
    return 0 if r["pronto"] else 1


if __name__ == "__main__":
    sys.exit(main())
