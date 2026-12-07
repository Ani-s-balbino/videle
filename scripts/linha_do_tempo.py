"""Junta fala, quadros e OCR numa linha do tempo única, dividida em segmentos.

Uso: python linha_do_tempo.py <pasta-de-trabalho> [--minutos-por-segmento 10]

Lê da pasta de trabalho:
  transcricao.json  ({"metodo": ..., "segmentos": [...]})   opcional
  quadros/quadros.json                                        opcional
  som.json     (silêncios detectados pelo som.py)             opcional
Escreve:
  transcricao-bruta.md         fala com horários, sem revisão
  linha_do_tempo.json
  analise/segmento-NN.md       material que o Claude lê para escrever os documentos
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import configurar_saida_utf8, gravar_json, imprimir_json, ler_json, ts  # noqa: E402
import som as mod_som  # noqa: E402

LACUNA_MINIMA = 20  # segundos sem fala que merecem registro


def carregar(pasta: Path) -> tuple[dict | None, dict | None, dict]:
    transc = ler_json(pasta / "transcricao.json") if (pasta / "transcricao.json").exists() else None
    quadros = ler_json(pasta / "quadros" / "quadros.json") if (pasta / "quadros" / "quadros.json").exists() else None
    meta = ler_json(pasta / "metadados.json") if (pasta / "metadados.json").exists() else {}
    return transc, quadros, meta


def transcricao_bruta_md(transc: dict, meta: dict) -> str:
    titulo = meta.get("title") or meta.get("arquivo") or "Vídeo"
    linhas = [f"# Transcrição bruta: {titulo}", "",
              f"Método: {transc.get('metodo', 'não informado')}.", "",
              "Texto sem revisão, exatamente como saiu da fonte. Trechos marcados com "
              "[incerto] tiveram baixa confiança no reconhecimento de fala.", ""]
    for s in transc["segmentos"]:
        marca = " [incerto]" if s.get("incerto") else ""
        linhas.append(f"- [{ts(s['inicio'])}] {s['texto']}{marca}")
    return "\n".join(linhas) + "\n"


def montar(pasta: Path, minutos_por_segmento: float = 10, midia: Path | None = None) -> dict:
    transc, quadros, meta = carregar(pasta)
    falas = transc["segmentos"] if transc else []
    imgs = quadros["quadros"] if quadros else []
    duracao = meta.get("duration") or (quadros or {}).get("duracao") or (falas[-1]["fim"] if falas else 0)

    eventos = [{"tipo": "fala", "t": f["inicio"], **f} for f in falas]
    eventos += [{"tipo": "quadro", "t": q["tempo"] or 0, **q} for q in imgs]
    eventos.sort(key=lambda e: (e["t"], 0 if e["tipo"] == "quadro" else 1))

    lacunas = []
    cursor = 0.0
    for f in falas:
        if f["inicio"] - cursor >= LACUNA_MINIMA:
            lacunas.append({"de": round(cursor, 1), "ate": f["inicio"]})
        cursor = max(cursor, f["fim"])
    if duracao and duracao - cursor >= (LACUNA_MINIMA if falas else 1):
        lacunas.append({"de": round(cursor, 1), "ate": duracao})

    mapa_som = ler_json(pasta / "som.json") if (pasta / "som.json").exists() else {}
    silencios = mapa_som.get("silencios", []) if mapa_som.get("ok") else []
    com_som = mod_som.som_sem_fala(lacunas, silencios) if mapa_som.get("ok") else []
    if com_som and midia is not None and Path(midia).exists():
        try:
            com_som = mod_som.caracterizar(Path(midia), com_som) or com_som
        except Exception as e:  # noqa: BLE001 - a caracterização é opcional
            for c in com_som:
                c["indicio"] = f"não caracterizado ({e.__class__.__name__})"

    tamanho = max(60.0, minutos_por_segmento * 60)
    n_seg = max(1, int((duracao or 1) // tamanho) + (1 if (duracao or 0) % tamanho else 0))
    analise = pasta / "analise"
    analise.mkdir(exist_ok=True)
    for antigo in analise.glob("segmento-*.md"):
        antigo.unlink()

    arquivos = []
    for i in range(n_seg):
        ini, fim = i * tamanho, (i + 1) * tamanho
        dentro = [e for e in eventos if ini <= e["t"] < fim or (i == n_seg - 1 and e["t"] >= fim)]
        md = [f"# Segmento {i + 1} de {n_seg}: {ts(ini)} a {ts(min(fim, duracao or fim))}", "",
              "Material bruto para análise. Leia os quadros indicados (arquivos de imagem) "
              "antes de descrevê-los. Fala e quadros estão em ordem temporal.", ""]
        for e in dentro:
            if e["tipo"] == "quadro":
                md.append(f"## [{e['horario']}] Quadro q{e['n']} ({e['motivo'].replace('_', ' ')})")
                md.append(f"Imagem: quadros/{e['arquivo']}")
                if e.get("sem_mudanca_ate"):
                    md.append(f"A imagem fica praticamente igual até {e['sem_mudanca_ate']} "
                              "(quadros repetidos foram descartados; não é uma lacuna).")
                if e.get("ocr"):
                    md.append("Texto lido por OCR (pode conter erros):")
                    md.append("```text")
                    md.append(e["ocr"])
                    md.append("```")
                md.append("")
            else:
                marca = " [incerto]" if e.get("incerto") else ""
                md.append(f"- Fala [{ts(e['inicio'])}–{ts(e['fim'])}]: {e['texto']}{marca}")
        lac = [l for l in lacunas if ini <= l["de"] < fim]
        if lac:
            md += ["", "## Trechos sem fala detectada"]
            md += [f"- {ts(l['de'])} a {ts(l['ate'])}" for l in lac]
            sons = [c for c in com_som if ini <= c["de"] < fim]
            if mapa_som.get("ok"):
                md += ["", "Dentro desses trechos, há algum som em (o indício vem de uma análise simples "
                       "do áudio; confirme com os quadros e o contexto):"]
                md += [f"- {ts(c['de'])} a {ts(c['ate'])}"
                       + (f": {c['indicio']}; volume {c.get('volume', '?')}" if c.get("indicio") else "")
                       for c in sons] or ["- nenhum: só silêncio"]
        sil = [x for x in silencios if ini <= x["de"] < fim]
        if sil:
            md += ["", "## Silêncios detectados no áudio",
                   "Use para localizar falhas de áudio: um trecho [inaudível] deve coincidir com "
                   "silêncio ou com fala marcada [incerto], não com fala reconhecida."]
            md += [f"- {ts(x['de'])} a {ts(x['ate'])}" for x in sil]
        arq = analise / f"segmento-{i + 1:02d}.md"
        arq.write_text("\n".join(md) + "\n", encoding="utf-8")
        arquivos.append(str(arq.relative_to(pasta)).replace("\\", "/"))

    if transc:
        (pasta / "transcricao-bruta.md").write_text(transcricao_bruta_md(transc, meta), encoding="utf-8")

    resumo = {
        "duracao": duracao, "duracao_hms": ts(duracao), "falas": len(falas), "quadros": len(imgs),
        "quadros_com_ocr": sum(1 for q in imgs if q.get("ocr")),
        "trechos_sem_fala": lacunas, "som_sem_fala": com_som,
        "mapa_de_som": "ok" if mapa_som.get("ok") else "não disponível",
        "segmentos_de_analise": arquivos,
        "mosaicos": [f"quadros/{m['arquivo']}" for m in (quadros or {}).get("mosaicos", [])],
    }
    gravar_json(pasta / "linha_do_tempo.json", {"resumo": resumo, "eventos": [
        {k: v for k, v in e.items() if k not in ("hash",)} for e in eventos]})
    return resumo


def main() -> int:
    configurar_saida_utf8()
    ap = argparse.ArgumentParser()
    ap.add_argument("pasta")
    ap.add_argument("--minutos-por-segmento", type=float, default=10)
    a = ap.parse_args()
    imprimir_json(montar(Path(a.pasta), a.minutos_por_segmento))
    return 0


if __name__ == "__main__":
    sys.exit(main())
