"""Organiza a Biblioteca Audiovisual (fora do repositório e da pasta da skill).

Uso:
  python biblioteca.py raiz
  python biblioteca.py preparar --modo educacao --aula "Aula 3" [--instituicao ...] [--curso ...]
                       [--disciplina ...] [--modulo ...] [--trabalho <pasta-acv>]
  python biblioteca.py preparar --modo entretenimento --categoria Animacoes --titulo "..."
                       [--trabalho <pasta-acv>]

Raiz padrão: <Documentos>/Biblioteca-Audiovisual. Para mudar (ou isolar testes),
defina a variável de ambiente VIDELE_BIBLIOTECA.

"preparar" cria a pasta de destino e copia só as fontes textuais
(transcricao-bruta.md e legenda-original.vtt). Nunca copia vídeo, áudio ou quadros.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import shutil
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import PASTA_SKILL, configurar_saida_utf8, esta_dentro, imprimir_json, nome_de_pasta  # noqa: E402

CATEGORIAS = ["Animacoes", "Desenhos", "Filmes-e-Curtas", "Series", "Criadores-de-Conteudo",
              "Documentarios", "Musica-e-Videoclipes", "Videos-de-Redes-Sociais", "Outros"]
SINCRONIZADAS = ("onedrive", "dropbox", "google drive", "googledrive", "icloud", "mega", "pcloud", "box sync")


def pasta_documentos() -> Path:
    if os.name == "nt":
        try:
            import ctypes
            from ctypes import wintypes
            from uuid import UUID

            class GUID(ctypes.Structure):
                _fields_ = [("d1", wintypes.DWORD), ("d2", wintypes.WORD), ("d3", wintypes.WORD),
                            ("d4", ctypes.c_ubyte * 8)]

            u = UUID("{FDD39AD0-238F-46AF-ADB4-6C85480369C7}")  # FOLDERID_Documents
            guid = GUID(u.fields[0], u.fields[1], u.fields[2],
                        (ctypes.c_ubyte * 8).from_buffer_copy(u.bytes[8:]))
            ptr = ctypes.c_wchar_p()
            if ctypes.windll.shell32.SHGetKnownFolderPath(ctypes.byref(guid), 0, None, ctypes.byref(ptr)) == 0:
                caminho = Path(ptr.value)
                ctypes.windll.ole32.CoTaskMemFree(ptr)
                return caminho
        except Exception:  # noqa: BLE001
            pass
    xdg = os.environ.get("XDG_DOCUMENTS_DIR")
    if xdg:
        return Path(xdg)
    for nome in ("Documents", "Documentos"):
        if (Path.home() / nome).is_dir():
            return Path.home() / nome
    return Path.home() / "Documents"


def raiz() -> dict:
    # APRENDER_COM_VIDEO_BIBLIOTECA é o nome antigo da variável (até a versão 1.0.0).
    personalizada = os.environ.get("VIDELE_BIBLIOTECA") or os.environ.get("APRENDER_COM_VIDEO_BIBLIOTECA")
    caminho = Path(personalizada) if personalizada else pasta_documentos() / "Biblioteca-Audiovisual"
    caminho = caminho.expanduser().resolve()
    avisos = []
    if any(s in str(caminho).lower() for s in SINCRONIZADAS):
        avisos.append("A biblioteca fica numa pasta sincronizada com a nuvem (por exemplo, OneDrive). "
                      "Transcrições de aulas privadas serão copiadas para esse serviço. Para evitar, "
                      "defina VIDELE_BIBLIOTECA para uma pasta não sincronizada.")
    if esta_dentro(caminho, PASTA_SKILL):
        raise SystemExit("A biblioteca não pode ficar dentro da pasta da skill.")
    for pai in [caminho, *caminho.parents]:
        if (pai / ".git").exists():
            raise SystemExit(f"A biblioteca não pode ficar dentro de um repositório git ({pai}).")
    return {"raiz": str(caminho), "personalizada": bool(personalizada), "avisos": avisos}


def preparar(a: argparse.Namespace) -> dict:
    info = raiz()
    base = Path(info["raiz"])
    if a.modo == "educacao":
        if not a.aula:
            raise SystemExit("Informe --aula.")
        niveis = [a.instituicao, a.curso, a.disciplina, a.modulo, a.aula]
        destino = base / "Educacao"
        for n in niveis:
            if n and n.strip():
                destino /= nome_de_pasta(n)
    else:
        if a.categoria not in CATEGORIAS:
            raise SystemExit(f"Categoria inválida. Use uma de: {', '.join(CATEGORIAS)}")
        if not a.titulo:
            raise SystemExit("Informe --titulo.")
        destino = base / "Entretenimento" / a.categoria / nome_de_pasta(a.titulo)

    ja_existia = destino.exists() and any(destino.iterdir())
    if ja_existia and not a.substituir:
        nome_base = destino.name + "-" + dt.date.today().isoformat()
        destino = destino.with_name(nome_base)
        n = 2
        while destino.exists():
            destino = destino.with_name(f"{nome_base}-v{n}")
            n += 1
    (destino / "fontes").mkdir(parents=True, exist_ok=True)

    copiados = []
    if a.trabalho:
        trabalho = Path(a.trabalho)
        for origem, nome in ((trabalho / "transcricao-bruta.md", "transcricao-bruta.md"),
                             (trabalho / "fontes" / "legenda-original.vtt", "legenda-original.vtt")):
            if origem.exists():
                shutil.copy2(origem, destino / "fontes" / nome)
                copiados.append(f"fontes/{nome}")
        if a.copiar_midia:  # só quando a pessoa pede para preservar o original
            for midia in trabalho.glob("midia.*"):
                shutil.copy2(midia, destino / "fontes" / ("video-original" + midia.suffix))
                copiados.append(f"fontes/video-original{midia.suffix}")
    return {"destino": str(destino), "ja_existia_versao_anterior": ja_existia,
            "copiados": copiados, "avisos": info["avisos"]}


def main() -> int:
    configurar_saida_utf8()
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("raiz")
    p = sub.add_parser("preparar")
    p.add_argument("--modo", choices=["educacao", "entretenimento"], required=True)
    for campo in ("instituicao", "curso", "disciplina", "modulo", "aula", "categoria", "titulo", "trabalho"):
        p.add_argument(f"--{campo}")
    p.add_argument("--substituir", action="store_true")
    p.add_argument("--copiar-midia", action="store_true",
                   help="copia o vídeo baixado (exige processar.py --manter-midia)")
    a = ap.parse_args()
    imprimir_json(raiz() if a.cmd == "raiz" else preparar(a))
    return 0


if __name__ == "__main__":
    sys.exit(main())
