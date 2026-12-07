"""Metadados e legendas de vídeos públicos via yt-dlp (sem baixar o vídeo).

Uso direto:
  python legendas.py metadados <url>
  python legendas.py legenda <url> <pasta-saida> [--idioma pt]
  python legendas.py vtt <arquivo.vtt>          (converte VTT em segmentos JSON)

Nunca usa cookies, login ou sessão do navegador.
"""
from __future__ import annotations

import argparse
import html
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import configurar_saida_utf8, executar, imprimir_json, yt_dlp_base  # noqa: E402

CAMPOS_METADADOS = (
    "title", "fulltitle", "duration", "uploader", "channel", "creator", "upload_date",
    "language", "webpage_url", "extractor_key", "description", "chapters", "categories",
    "tags", "availability", "age_limit", "is_live",
)

SINAIS_LOGIN = (
    "sign in", "login", "log in", "private video", "members-only", "join this channel",
    "requires authentication", "use --cookies", "cookies", "confirm your age", "401",
)
SINAIS_INDISPONIVEL = (
    "unavailable", "not available", "removed", "does not exist", "404", "no video",
    "unsupported url", "not found",
)


class FonteInacessivel(RuntimeError):
    """O vídeo não pôde ser acessado publicamente."""


def metadados(url: str, timeout: int = 120) -> dict:
    proc = executar(yt_dlp_base() + ["-J", "--skip-download", "--", url], timeout=timeout)
    if proc.returncode != 0 or not proc.stdout.strip():
        erro = (proc.stderr or "").strip().splitlines()
        ultimo = erro[-1] if erro else "erro desconhecido"
        baixo = ultimo.lower()
        if any(s in baixo for s in SINAIS_LOGIN):
            causa = "exige_login_ou_restricao"
        elif any(s in baixo for s in SINAIS_INDISPONIVEL):
            causa = "indisponivel_ou_inexistente"
        else:
            causa = "desconhecida"
        raise FonteInacessivel(json.dumps({"erro": ultimo[:400], "causa_provavel": causa},
                                          ensure_ascii=False))
    bruto = json.loads(proc.stdout)
    dados = {k: bruto.get(k) for k in CAMPOS_METADADOS if bruto.get(k) not in (None, [], "")}
    if dados.get("description"):
        dados["description"] = dados["description"][:3000]
    # Guarda só a lista de idiomas, nunca as URLs das legendas (podem ter tokens).
    dados["legendas_manuais"] = sorted((bruto.get("subtitles") or {}).keys())
    dados["legendas_automaticas"] = sorted((bruto.get("automatic_captions") or {}).keys())
    return dados


def escolher_legenda(meta: dict, idioma: str | None) -> tuple[str, bool] | None:
    """Escolhe (idioma, automatica). Ordem: manual no idioma do vídeo/pedido,
    manual em pt/en, automática original (-orig), automática no idioma pedido."""
    manuais = [l for l in meta.get("legendas_manuais", []) if l != "live_chat"]
    automaticas = meta.get("legendas_automaticas", [])
    preferidos = [p for p in (idioma, meta.get("language"), "pt-BR", "pt", "en") if p]

    def achar(lista, alvo):
        for cod in lista:
            if cod == alvo:
                return cod
        for cod in lista:
            if cod.split("-")[0] == alvo.split("-")[0] and "-orig" not in cod:
                return cod
        return None

    for alvo in preferidos:
        cod = achar(manuais, alvo)
        if cod:
            return cod, False
    if manuais:
        return manuais[0], False
    originais = [c for c in automaticas if c.endswith("-orig")]
    if originais:
        return originais[0], True
    for alvo in preferidos:
        cod = achar(automaticas, alvo)
        if cod:
            return cod, True
    return None


def baixar_legenda(url: str, pasta: Path, codigo: str, automatica: bool) -> Path | None:
    pasta.mkdir(parents=True, exist_ok=True)
    flag = "--write-auto-subs" if automatica else "--write-subs"
    cmd = yt_dlp_base() + [
        "--skip-download", flag, "--sub-langs", codigo, "--sub-format", "vtt/best",
        "--convert-subs", "vtt", "-o", str(pasta / "legenda.%(ext)s"), "--", url,
    ]
    executar(cmd, timeout=180)
    achados = sorted(pasta.glob("legenda*.vtt"))
    if not achados:
        return None
    destino = pasta / "legenda-original.vtt"
    achados[0].replace(destino)
    for extra in achados[1:]:
        extra.unlink(missing_ok=True)
    return destino


_TEMPO = re.compile(r"(?:(\d+):)?(\d{1,2}):(\d{2})[.,](\d{3})")
_TAGS = re.compile(r"<[^>]+>")


def _seg(t: str) -> float:
    m = _TEMPO.match(t.strip())
    if not m:
        return 0.0
    h, mi, s, ms = m.groups()
    return int(h or 0) * 3600 + int(mi) * 60 + int(s) + int(ms) / 1000


def vtt_para_segmentos(caminho: Path) -> list[dict]:
    """Lê VTT/SRT e devolve segmentos sem as repetições das legendas "rolantes"
    do YouTube (cada bloco repete a linha anterior)."""
    texto = Path(caminho).read_text(encoding="utf-8", errors="replace")
    blocos = re.split(r"\n\s*\n", texto.replace("\r\n", "\n"))
    segmentos: list[dict] = []
    ultima_linha = ""
    for bloco in blocos:
        linhas = [l for l in bloco.strip().split("\n") if l.strip()]
        idx = next((i for i, l in enumerate(linhas) if "-->" in l), None)
        if idx is None:
            continue
        ini_txt, fim_txt = [p.strip().split(" ")[0] for p in linhas[idx].split("-->")]
        inicio, fim = _seg(ini_txt), _seg(fim_txt)
        novas = []
        for linha in linhas[idx + 1:]:
            limpa = html.unescape(_TAGS.sub("", linha)).strip()
            if not limpa or limpa == ultima_linha or (novas and limpa == novas[-1]):
                continue
            novas.append(limpa)
            ultima_linha = limpa
        if not novas:
            continue
        texto_cue = " ".join(novas)
        if segmentos and segmentos[-1]["texto"] == texto_cue:
            segmentos[-1]["fim"] = fim
            continue
        segmentos.append({"inicio": round(inicio, 2), "fim": round(fim, 2), "texto": texto_cue})
    return segmentos


def main() -> int:
    configurar_saida_utf8()
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("metadados"); a.add_argument("url")
    b = sub.add_parser("legenda"); b.add_argument("url"); b.add_argument("pasta"); b.add_argument("--idioma")
    c = sub.add_parser("vtt"); c.add_argument("arquivo")
    args = ap.parse_args()
    try:
        if args.cmd == "metadados":
            imprimir_json(metadados(args.url))
        elif args.cmd == "legenda":
            meta = metadados(args.url)
            escolha = escolher_legenda(meta, args.idioma)
            if not escolha:
                imprimir_json({"legenda": None, "motivo": "O vídeo não tem legendas disponíveis."})
                return 1
            arq = baixar_legenda(args.url, Path(args.pasta), *escolha)
            imprimir_json({"legenda": str(arq) if arq else None, "idioma": escolha[0], "automatica": escolha[1]})
        else:
            imprimir_json(vtt_para_segmentos(Path(args.arquivo)))
    except FonteInacessivel as e:
        print(str(e), file=sys.stderr)
        return 4
    return 0


if __name__ == "__main__":
    sys.exit(main())
