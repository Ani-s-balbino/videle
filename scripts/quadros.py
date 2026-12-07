"""Extração de quadros-chave com detecção de cena, intervalo máximo e deduplicação.

Uso: python quadros.py <video> <pasta-saida> [--limiar-cena 0.25] [--intervalo N]
                       [--max-quadros 200] [--sem-mosaico]

Estratégia (processamento 100% local, FFmpeg + Pillow):
1. Um único passe do FFmpeg seleciona o primeiro quadro, todo quadro com mudança
   de cena acima do limiar e, se nada mudar, um quadro a cada N segundos
   (assim mudanças lentas, como tópicos que surgem num slide, não se perdem).
2. Quadros quase idênticos ao último mantido são descartados (dHash 16x16).
3. Opcionalmente gera mosaicos 2x2 com o horário de cada quadro, para que o
   Claude tenha uma visão geral gastando menos contexto.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import configurar_saida_utf8, executar, gravar_json, imprimir_json, localizar, ts  # noqa: E402

_PTS = re.compile(r"pts_time:\s*([0-9.]+)")


def duracao(video: Path) -> float | None:
    ffprobe = localizar("ffprobe")
    if not ffprobe:
        return None
    p = executar([ffprobe, "-v", "error", "-show_entries", "format=duration",
                  "-of", "default=nw=1:nk=1", str(video)], timeout=60)
    try:
        return float(p.stdout.strip())
    except ValueError:
        return None


def tem_video(arquivo: Path) -> bool:
    ffprobe = localizar("ffprobe")
    if not ffprobe:
        return True
    p = executar([ffprobe, "-v", "error", "-select_streams", "v", "-show_entries",
                  "stream=codec_type", "-of", "csv=p=0", str(arquivo)], timeout=60)
    return "video" in p.stdout


def intervalo_padrao(segundos: float | None) -> float:
    """Vídeos curtos recebem amostragem mais densa."""
    if not segundos:
        return 5
    if segundos <= 60:
        return 1
    if segundos <= 120:
        return 2
    if segundos <= 600:
        return 4
    if segundos <= 1800:
        return 8
    return 15


def dhash(caminho: Path, lado: int = 16) -> int:
    from PIL import Image
    with Image.open(caminho) as im:
        im = im.convert("L").resize((lado + 1, lado), Image.Resampling.LANCZOS)
        px = im.tobytes()  # modo "L": um byte por pixel
    bits = 0
    for linha in range(lado):
        for col in range(lado):
            esq = px[linha * (lado + 1) + col]
            dir_ = px[linha * (lado + 1) + col + 1]
            bits = (bits << 1) | (1 if esq > dir_ else 0)
    return bits


def miniatura(caminho: Path) -> bytes:
    """Miniatura em tons de cinza para medir quanto da imagem mudou."""
    from PIL import Image
    with Image.open(caminho) as im:
        return im.convert("L").resize((96, 54), Image.Resampling.BILINEAR).tobytes()


def fracao_alterada(a: bytes, b: bytes, limiar: int = 24) -> float:
    """Fração dos pixels da miniatura que mudaram de forma visível."""
    return sum(1 for x, y in zip(a, b) if abs(x - y) > limiar) / max(1, len(a))


def extrair(video: Path, pasta: Path, limiar_cena: float = 0.25, intervalo: float | None = None,
            max_quadros: int = 200, distancia_minima: int = 8, mosaico: bool = True,
            movimento_minimo: float = 0.02) -> dict:
    """movimento_minimo: fração de pixels alterados abaixo da qual um quadro parecido
    é descartado. Valores menores preservam objetos pequenos em movimento."""
    ffmpeg = localizar("ffmpeg")
    if not ffmpeg:
        raise SystemExit("FFmpeg não encontrado. Veja docs/INSTALACAO.md.")
    pasta.mkdir(parents=True, exist_ok=True)
    dur = duracao(video)
    intervalo = intervalo or intervalo_padrao(dur)

    filtro = (
        f"select='isnan(prev_selected_t)+gt(scene\\,{limiar_cena})"
        f"+gte(t-prev_selected_t\\,{intervalo})',"
        "scale='min(1280\\,iw)':-2,showinfo"
    )
    padrao = pasta / "bruto_%05d.jpg"
    proc = executar([ffmpeg, "-hide_banner", "-nostdin", "-i", str(video), "-an", "-vf", filtro,
                     "-fps_mode", "vfr", "-q:v", "3", str(padrao)], timeout=None)
    tempos = [float(t) for t in _PTS.findall(proc.stderr)]
    brutos = sorted(pasta.glob("bruto_*.jpg"))
    if not brutos:
        raise SystemExit("O FFmpeg não extraiu quadros:\n" + proc.stderr[-1500:])
    if len(tempos) < len(brutos):
        tempos += [None] * (len(brutos) - len(tempos))

    candidatos = []
    anterior_t = None
    for arq, t in zip(brutos, tempos):
        motivo = "inicio" if anterior_t is None else (
            "intervalo" if t is not None and t - anterior_t >= intervalo - 0.05 else "mudanca_de_cena")
        candidatos.append({"arquivo": arq, "tempo": t, "motivo": motivo, "hash": dhash(arq),
                           "mini": miniatura(arq)})
        anterior_t = t if t is not None else anterior_t

    mantidos, descartados = [], 0
    for c in candidatos:
        if mantidos:
            dist = bin(c["hash"] ^ mantidos[-1]["hash"]).count("1")
            if dist < distancia_minima and fracao_alterada(c["mini"], mantidos[-1]["mini"]) < movimento_minimo:
                c["arquivo"].unlink(missing_ok=True)
                descartados += 1
                mantidos[-1]["sem_mudanca_ate"] = c["tempo"]
                continue
            c["distancia"] = dist
        else:
            c["distancia"] = None
        mantidos.append(c)

    # Teto de quadros: remove primeiro os mais parecidos com o anterior,
    # preservando mudanças de cena fortes.
    if len(mantidos) > max_quadros:
        ordem = sorted(range(1, len(mantidos)), key=lambda i: mantidos[i]["distancia"] or 0)
        remover = set(ordem[: len(mantidos) - max_quadros])
        for i in remover:
            mantidos[i]["arquivo"].unlink(missing_ok=True)
        descartados += len(remover)
        mantidos = [m for i, m in enumerate(mantidos) if i not in remover]

    indice = []
    for n, c in enumerate(mantidos, 1):
        novo = pasta / f"q{n:04d}_{ts(c['tempo']).replace(':', '-')}.jpg"
        c["arquivo"].replace(novo)
        indice.append({"n": n, "arquivo": novo.name, "tempo": c["tempo"], "horario": ts(c["tempo"]),
                       "motivo": c["motivo"],
                       **({"sem_mudanca_ate": ts(c["sem_mudanca_ate"])} if c.get("sem_mudanca_ate") else {})})

    mosaicos = gerar_mosaicos(pasta, indice) if mosaico and len(indice) > 4 else []
    resultado = {
        "video": str(video), "duracao": dur, "intervalo_maximo_s": intervalo,
        "limiar_cena": limiar_cena, "movimento_minimo": movimento_minimo, "quadros_extraidos": len(brutos),
        "quadros_descartados_por_semelhanca": descartados, "quadros": indice, "mosaicos": mosaicos,
    }
    gravar_json(pasta / "quadros.json", resultado)
    return resultado


def gerar_mosaicos(pasta: Path, indice: list[dict], por_mosaico: int = 4) -> list[dict]:
    """Junta 4 quadros consecutivos numa imagem 2x2 com o horário de cada um."""
    from PIL import Image, ImageDraw, ImageOps
    largura, altura = 640, 360
    saida = []
    for g in range(0, len(indice), por_mosaico):
        grupo = indice[g:g + por_mosaico]
        tela = Image.new("RGB", (largura * 2, altura * 2), "black")
        desenho = ImageDraw.Draw(tela)
        for k, q in enumerate(grupo):
            with Image.open(pasta / q["arquivo"]) as im:
                im = ImageOps.contain(im.convert("RGB"), (largura, altura))  # amplia ou reduz
                x, y = (k % 2) * largura, (k // 2) * altura
                tela.paste(im, (x + (largura - im.width) // 2, y + (altura - im.height) // 2))
                rotulo = f" {q['horario']} (q{q['n']}) "
                desenho.rectangle([x, y, x + 9 * len(rotulo), y + 18], fill="black")
                desenho.text((x + 2, y + 3), rotulo, fill="yellow")
        nome = f"mosaico_{g // por_mosaico + 1:03d}.jpg"
        tela.save(pasta / nome, quality=80)
        saida.append({"arquivo": nome, "quadros": [q["n"] for q in grupo],
                      "de": grupo[0]["horario"], "ate": grupo[-1]["horario"]})
    return saida


def main() -> int:
    configurar_saida_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("video")
    ap.add_argument("pasta")
    ap.add_argument("--limiar-cena", type=float, default=0.25)
    ap.add_argument("--intervalo", type=float)
    ap.add_argument("--max-quadros", type=int, default=200)
    ap.add_argument("--distancia-minima", type=int, default=8)
    ap.add_argument("--sem-mosaico", action="store_true")
    a = ap.parse_args()
    r = extrair(Path(a.video), Path(a.pasta), a.limiar_cena, a.intervalo, a.max_quadros,
                a.distancia_minima, not a.sem_mosaico)
    imprimir_json({k: v for k, v in r.items() if k not in ("quadros", "mosaicos")}
                  | {"quadros": len(r["quadros"]), "mosaicos": len(r["mosaicos"])})
    return 0


if __name__ == "__main__":
    sys.exit(main())
