"""Transcrição local com faster-whisper.

Uso: python transcrever.py <audio-ou-video> <saida.json> [--modelo small] [--idioma pt]

O áudio é processado no computador. Na primeira execução, o faster-whisper
baixa o modelo escolhido do Hugging Face (comunicação de rede única; depois
fica em cache local). Segmentos com baixa confiança recebem "incerto": true.
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import time
from pathlib import Path

# Silencia avisos irrelevantes do cache do Hugging Face no Windows.
os.environ.setdefault("HF_HUB_DISABLE_SYMLINKS_WARNING", "1")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import configurar_saida_utf8, gravar_json, imprimir_json, localizar  # noqa: E402

# Limiares inspirados nos usados pelo próprio Whisper para detectar falhas.
LOGPROB_INCERTO = -1.0
COMPRESSAO_SUSPEITA = 2.4
SEM_FALA = 0.6


def carregar_audio(entrada: Path):
    """Decodifica o áudio com o FFmpeg (16 kHz, mono, float32).

    Evita depender do PyAV, cujas versões novas quebram o decodificador
    interno do faster-whisper.
    """
    import numpy as np

    ffmpeg = localizar("ffmpeg")
    if not ffmpeg:
        raise SystemExit("FFmpeg não encontrado. Veja docs/INSTALACAO.md.")
    proc = subprocess.run(
        [ffmpeg, "-nostdin", "-hide_banner", "-loglevel", "error", "-i", str(entrada),
         "-vn", "-ac", "1", "-ar", "16000", "-f", "s16le", "-"],
        capture_output=True, check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError("FFmpeg não conseguiu ler o áudio: "
                           + proc.stderr.decode("utf-8", "replace")[-500:])
    return np.frombuffer(proc.stdout, np.int16).astype(np.float32) / 32768.0


PAUSA_MAXIMA = 2.0  # segundos entre palavras acima dos quais o trecho é dividido
PROB_PALAVRA_FRACA = 0.5


def dividir_em_pausas(palavras: list) -> list[list]:
    """Divide as palavras de um segmento onde houver pausa longa.

    O Whisper às vezes junta uma palavra solta, reconhecida no ruído, à frase
    seguinte, e o segmento passa a cobrir um silêncio longo. Dividir na pausa
    devolve horários fiéis à fala.
    """
    grupos = [[palavras[0]]]
    for w in palavras[1:]:
        if w.start - grupos[-1][-1].end > PAUSA_MAXIMA:
            grupos.append([w])
        else:
            grupos[-1].append(w)
    return grupos


def transcrever(entrada: Path, modelo: str = "small", idioma: str | None = None) -> dict:
    try:
        from faster_whisper import WhisperModel
    except ImportError as e:  # pragma: no cover
        raise SystemExit("faster-whisper não está instalado. Veja docs/INSTALACAO.md.") from e

    inicio_relogio = time.time()
    audio = carregar_audio(entrada)
    if audio.size == 0:
        raise RuntimeError("O arquivo não tem faixa de áudio.")
    m = WhisperModel(modelo, device="cpu", compute_type="int8")
    segmentos_iter, info = m.transcribe(
        audio,
        language=idioma,
        beam_size=5,
        vad_filter=True,
        vad_parameters={"min_silence_duration_ms": 700},
        condition_on_previous_text=False,  # reduz repetições em laço (alucinação)
        word_timestamps=True,  # o fim do trecho passa a ser o fim da última palavra, não do silêncio
    )
    segmentos = []
    for s in segmentos_iter:
        texto = s.text.strip()
        if not texto:
            continue
        incerto = (
            s.avg_logprob < LOGPROB_INCERTO
            or s.compression_ratio > COMPRESSAO_SUSPEITA
            or s.no_speech_prob > SEM_FALA
        )
        palavras = [w for w in (s.words or []) if w.word.strip()]
        for grupo in dividir_em_pausas(palavras) if palavras else [None]:
            if grupo is None:
                ini, fim_, txt, fraco = s.start, s.end, texto, False
            else:
                ini, fim_ = grupo[0].start, grupo[-1].end
                txt = "".join(w.word for w in grupo).strip()
                # Fragmento solto com palavras de baixa probabilidade: típico de ruído.
                fraco = sum(w.probability for w in grupo) / len(grupo) < PROB_PALAVRA_FRACA
            segmentos.append({
                "inicio": round(ini, 2),
                "fim": round(fim_, 2),
                "texto": txt,
                "incerto": bool(incerto or fraco),
                "confianca": round(s.avg_logprob, 3),
            })
    return {
        "metodo": f"faster-whisper ({modelo}, local, CPU int8)",
        "idioma_detectado": info.language,
        "probabilidade_idioma": round(info.language_probability, 3),
        "duracao_audio": round(info.duration, 2),
        "duracao_com_fala": round(getattr(info, "duration_after_vad", info.duration) or 0, 2),
        "segundos_de_processamento": round(time.time() - inicio_relogio, 1),
        "segmentos": segmentos,
    }


def main() -> int:
    configurar_saida_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("entrada")
    ap.add_argument("saida")
    ap.add_argument("--modelo", default="small", choices=["tiny", "base", "small", "medium", "large-v3"])
    ap.add_argument("--idioma")
    args = ap.parse_args()
    resultado = transcrever(Path(args.entrada), args.modelo, args.idioma)
    gravar_json(Path(args.saida), resultado)
    imprimir_json({k: v for k, v in resultado.items() if k != "segmentos"} | {"segmentos": len(resultado["segmentos"])})
    return 0


if __name__ == "__main__":
    sys.exit(main())
