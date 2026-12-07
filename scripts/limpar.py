"""Apaga a pasta de trabalho temporária de um processamento.

Uso: python limpar.py <pasta-de-trabalho>

Por segurança, só apaga pastas cujo nome começa com "videle-" e que estejam
dentro da pasta temporária do sistema. Nunca toca na biblioteca.
"""
from __future__ import annotations

import shutil
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import MARCADOR, PREFIXO_TEMP, configurar_saida_utf8, esta_dentro, imprimir_json  # noqa: E402


def limpar(pasta: Path) -> dict:
    pasta = pasta.resolve()
    if not pasta.name.startswith(PREFIXO_TEMP) or not esta_dentro(pasta, Path(tempfile.gettempdir())):
        return {"apagada": False, "motivo": "A pasta não é uma pasta temporária da skill (videle-* na pasta temporária)."}
    if not pasta.exists():
        return {"apagada": False, "motivo": "A pasta não existe (talvez já tenha sido apagada)."}
    if not (pasta / MARCADOR).exists():
        return {"apagada": False, "motivo": "A pasta não tem o marcador da skill; não foi criada pelo processar.py."}
    shutil.rmtree(pasta)
    return {"apagada": True, "pasta": str(pasta)}


def main() -> int:
    configurar_saida_utf8()
    if len(sys.argv) != 2:
        print("Uso: python limpar.py <pasta-de-trabalho>", file=sys.stderr)
        return 2
    r = limpar(Path(sys.argv[1]))
    imprimir_json(r)
    return 0 if r["apagada"] else 1


if __name__ == "__main__":
    sys.exit(main())
