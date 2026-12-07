"""Mapa simples de som e silêncio, para distinguir "sem fala" de "silêncio".

Usa o filtro silencedetect do ffmpeg, localmente. Não reconhece música nem
efeitos: só diz onde há silêncio e onde há algum som. Quem analisa o vídeo
decide o que é o som (música, ruído, tom, aplausos) ouvindo a descrição dos
quadros e o contexto, e marca como incerto quando não souber.

Uso: python som.py <arquivo-de-midia> [--saida som.json]
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import configurar_saida_utf8, executar, gravar_json, imprimir_json, localizar  # noqa: E402

LIMIAR_DB = -45
DURACAO_MINIMA = 1.0

_INICIO = re.compile(r"silence_start:\s*(-?[\d.]+)")
_FIM = re.compile(r"silence_end:\s*([\d.]+)")


def mapear(midia: Path, duracao: float | None) -> dict:
    ffmpeg = localizar("ffmpeg")
    if not ffmpeg:
        return {"ok": False, "motivo": "ffmpeg não encontrado"}
    p = executar([ffmpeg, "-hide_banner", "-nostats", "-i", str(midia), "-vn",
                  "-af", f"silencedetect=n={LIMIAR_DB}dB:d={DURACAO_MINIMA}", "-f", "null", "-"],
                 timeout=3600)
    silencios: list[dict] = []
    aberto: float | None = None
    for linha in p.stderr.splitlines():
        m = _INICIO.search(linha)
        if m:
            aberto = max(0.0, float(m.group(1)))
            continue
        m = _FIM.search(linha)
        if m and aberto is not None:
            silencios.append({"de": round(aberto, 1), "ate": round(float(m.group(1)), 1)})
            aberto = None
    if aberto is not None:
        silencios.append({"de": round(aberto, 1), "ate": round(duracao, 1) if duracao else None})
    return {"ok": True, "limiar_db": LIMIAR_DB, "silencios": silencios}


def som_sem_fala(lacunas: list[dict], silencios: list[dict]) -> list[dict]:
    """Partes das lacunas de fala que NÃO são silêncio (há algum som)."""
    resultado = []
    for lac in lacunas:
        ini, fim = lac["de"], lac["ate"] or lac["de"]
        cursor = ini
        for s in sorted(silencios, key=lambda x: x["de"]):
            s_ini, s_fim = s["de"], s["ate"] if s["ate"] is not None else fim
            if s_fim <= cursor or s_ini >= fim:
                continue
            if s_ini - cursor >= DURACAO_MINIMA:
                resultado.append({"de": round(cursor, 1), "ate": round(s_ini, 1)})
            cursor = max(cursor, s_fim)
        if fim - cursor >= DURACAO_MINIMA:
            resultado.append({"de": round(cursor, 1), "ate": round(fim, 1)})
    return resultado


def caracterizar(midia: Path, trechos: list[dict], maximo_trechos: int = 30,
                 maximo_segundos: float = 120) -> list[dict]:
    """Descreve, de forma aproximada, o som de cada trecho sem fala.

    É um indício para quem escreve a audiodescrição, não um reconhecimento:
    diz se o som é um tom estável (com a frequência), se tem notas que mudam
    (provável música, canto ou voz) ou se parece ruído.
    """
    import numpy as np
    from transcrever import carregar_audio

    taxa = 16000
    audio = carregar_audio(midia)
    janela = taxa // 2
    resultado = []
    for t in trechos[:maximo_trechos]:
        ini = int(t["de"] * taxa)
        fim = int(min(t["ate"], t["de"] + maximo_segundos) * taxa)
        bloco = audio[ini:fim]
        if bloco.size < janela:
            continue
        freqs, planos, niveis = [], [], []
        eixo = np.fft.rfftfreq(janela, 1 / taxa)
        faixa = (eixo >= 50) & (eixo <= 8000)
        for k in range(0, bloco.size - janela + 1, janela):
            j = bloco[k:k + janela] * np.hanning(janela)
            rms = float(np.sqrt(np.mean(j ** 2))) + 1e-12
            niveis.append(20 * np.log10(rms))
            pot = np.abs(np.fft.rfft(j))[faixa] ** 2 + 1e-20
            freqs.append(float(eixo[faixa][int(np.argmax(pot))]))
            planos.append(float(np.exp(np.mean(np.log(pot))) / np.mean(pot)))
        mediana = float(np.median(freqs))
        estavel = float(np.mean([abs(f - mediana) <= max(5, 0.03 * mediana) for f in freqs]))
        plano = float(np.median(planos))
        if plano < 0.1 and estavel >= 0.8:
            indicio = f"tom contínuo e estável, perto de {round(mediana)} Hz (como um apito ou bipe longo)"
        elif plano < 0.3:
            indicio = "som com notas ou alturas que mudam (provavelmente música, canto ou voz)"
        else:
            indicio = "som parecido com ruído (chiado, vento, aplausos, chuva, estática ou efeito)"
        variacao = float(np.std(niveis))
        resultado.append({
            "de": t["de"], "ate": t["ate"], "indicio": indicio,
            "volume": "estável" if variacao < 3 else "variável",
            "nivel_medio_db": round(float(np.mean(niveis)), 1),
            "frequencia_dominante_hz": round(mediana), "planicidade_espectral": round(plano, 3),
        })
    return resultado


def main() -> int:
    configurar_saida_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("midia")
    ap.add_argument("--saida")
    a = ap.parse_args()
    r = mapear(Path(a.midia), None)
    if a.saida:
        gravar_json(Path(a.saida), r)
    imprimir_json(r)
    return 0 if r["ok"] else 5


if __name__ == "__main__":
    sys.exit(main())
