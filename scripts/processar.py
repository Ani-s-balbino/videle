"""Orquestrador: prepara todo o material bruto de um vídeo para análise.

Uso:
  python processar.py <url-ou-arquivo> --modo educacao|entretenimento [opções]

Opções principais:
  --idioma pt            idioma esperado da fala (ajuda legendas e Whisper)
  --modelo small         modelo do faster-whisper (tiny, base, small, medium, large-v3)
  --forcar-whisper       ignora legendas e transcreve localmente
  --sem-quadros          não extrai imagens (só fala)
  --manter-midia         não apaga o vídeo/áudio baixado ao final
  --trabalho <pasta>     pasta de trabalho (padrão: pasta temporária videle-*)

Saída: imprime o JSON de estado e grava <trabalho>/estado.json.
Códigos de saída: 0 ok | 3 fonte bloqueada (fora do escopo) | 4 inacessível sem login | 5 falha.

Rede: apenas para a plataforma de origem (yt-dlp, sem cookies) e, na primeira
vez, para baixar o modelo do Whisper. Nada é enviado a APIs de terceiros.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
import tempfile
import time
import traceback
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import (MARCADOR, PREFIXO_TEMP, configurar_saida_utf8, executar, gravar_json,  # noqa: E402
                   imprimir_json, localizar, yt_dlp_base)
import classificar_link  # noqa: E402
import legendas  # noqa: E402
import linha_do_tempo  # noqa: E402
import ocr  # noqa: E402
import quadros  # noqa: E402
import som  # noqa: E402

MODELOS = ["tiny", "base", "small", "medium", "large-v3"]
SAIDA_OK, SAIDA_BLOQUEADA, SAIDA_INACESSIVEL, SAIDA_FALHA = 0, 3, 4, 5


def _motivo_erro(stderr: str) -> str:
    """Últimas linhas de erro do yt-dlp, sem endereços (que podem ser assinados)."""
    linhas = [l for l in stderr.splitlines() if "ERROR" in l or "error" in l.lower()][-3:]
    return re.sub(r"https?://\S+", "<endereço omitido>", " | ".join(linhas))[:500] or "sem detalhes"


def baixar_midia(url: str, pasta: Path, com_video: bool, estado: dict | None = None) -> Path | None:
    formato = "bv*[height<=720]+ba/b[height<=720]/bv*+ba/b" if com_video else "ba/b"
    cmd = yt_dlp_base() + ["-f", formato, "-o", str(pasta / "midia.%(ext)s")]
    ffmpeg = localizar("ffmpeg")
    if ffmpeg:
        cmd += ["--ffmpeg-location", str(Path(ffmpeg).parent)]
    if com_video:
        cmd += ["--merge-output-format", "mp4"]
    for tentativa in (1, 2):
        proc = executar(cmd + ["--", url], timeout=3600)
        achados = [p for p in pasta.glob("midia.*") if p.suffix not in (".part", ".ytdl")]
        if proc.returncode == 0 and achados:
            return achados[0]
        if estado is not None:
            estado.setdefault("erro_download", []).append(f"tentativa {tentativa}: {_motivo_erro(proc.stderr)}")
        if tentativa == 1:
            time.sleep(10)  # falhas passageiras (limite de requisições) costumam passar
    return None


def processar(a: argparse.Namespace) -> tuple[int, dict]:
    trabalho = Path(a.trabalho) if a.trabalho else Path(tempfile.mkdtemp(prefix=PREFIXO_TEMP))
    trabalho.mkdir(parents=True, exist_ok=True)
    (trabalho / MARCADOR).write_text("pasta de trabalho temporária da skill videle\n",
                                     encoding="utf-8")
    estado: dict = {"fonte": a.fonte, "modo": a.modo, "pasta_trabalho": str(trabalho),
                    "etapas": {}, "avisos": []}

    def salvar(codigo: int) -> tuple[int, dict]:
        estado["codigo_saida"] = codigo
        gravar_json(trabalho / "estado.json", estado)
        return codigo, estado

    cls = classificar_link.classificar(a.fonte)
    estado["classificacao"] = cls
    if cls["bloqueado"]:
        estado["mensagem"] = cls["motivo"]
        return salvar(SAIDA_BLOQUEADA)
    if a.modo == "entretenimento" and cls["tipo"] == "educacional":
        estado["avisos"].append("Link de ambiente educacional usado no modo entretenimento: "
                                "o acesso será tentado apenas sem login.")

    eh_url = cls["tipo"] != "arquivo_local"
    midia: Path | None = None
    meta: dict = {}

    # 1. Metadados
    if eh_url:
        try:
            meta = legendas.metadados(cls["fonte"])
            estado["etapas"]["metadados"] = "ok"
        except legendas.FonteInacessivel as e:
            detalhe = json.loads(str(e))
            estado["etapas"]["metadados"] = "falhou"
            estado["erro_acesso"] = detalhe
            if cls["tipo"] == "educacional" and a.modo == "educacao":
                estado["mensagem"] = ("O vídeo não abre sem login. Use o fluxo de navegador com login "
                                      "manual (references/NAVEGADOR-AUTENTICADO.md).")
            else:
                estado["mensagem"] = ("O vídeo não está acessível publicamente (pode ser privado, "
                                      "removido, restrito por idade/região ou exigir login). "
                                      "A skill não usa login, cookies ou sessões para contornar isso.")
            return salvar(SAIDA_INACESSIVEL)
        if meta.get("is_live"):
            estado["mensagem"] = "Transmissões ao vivo em andamento não são processadas. Use a gravação."
            return salvar(SAIDA_FALHA)
    else:
        caminho = Path(cls["fonte"]).resolve()
        midia = caminho
        meta = {"title": caminho.stem, "arquivo": caminho.name, "duration": quadros.duracao(caminho)}
        estado["etapas"]["metadados"] = "ok (arquivo local)"
    gravar_json(trabalho / "metadados.json", meta)

    # 2. Legendas existentes (prioridade sobre transcrição automática)
    transc = None
    if eh_url and not a.forcar_whisper:
        escolha = legendas.escolher_legenda(meta, a.idioma)
        if escolha:
            vtt = legendas.baixar_legenda(cls["fonte"], trabalho / "fontes", *escolha)
            if vtt:
                segs = legendas.vtt_para_segmentos(vtt)
                if segs:
                    tipo = "legenda automática da plataforma" if escolha[1] else "legenda oficial (enviada pelo autor)"
                    transc = {"metodo": f"{tipo}, idioma {escolha[0]}", "segmentos": segs,
                              "legenda_automatica": escolha[1]}
                    estado["etapas"]["legenda"] = f"ok ({escolha[0]}, {'automática' if escolha[1] else 'oficial'})"
        if transc is None:
            estado["etapas"]["legenda"] = "sem legenda disponível"

    # 3. Mídia (só o necessário)
    precisa_video = not a.sem_quadros
    precisa_audio = transc is None
    if eh_url and (precisa_video or precisa_audio):
        midia = baixar_midia(cls["fonte"], trabalho, com_video=precisa_video, estado=estado)
        estado["etapas"]["download"] = "ok" if midia else "falhou"
        if not midia:
            estado["avisos"].append("Não foi possível baixar a mídia, mesmo após uma nova tentativa; quadros, "
                                    "mapa de som e transcrição local ficaram indisponíveis. Veja erro_download.")

    # 4. Transcrição local quando não há legenda
    if transc is None and midia is not None:
        try:
            import transcrever
            transc = transcrever.transcrever(midia, a.modelo, a.idioma)
            estado["etapas"]["transcricao_local"] = f"ok ({len(transc['segmentos'])} segmentos)"
            if not transc["segmentos"]:
                estado["avisos"].append("Nenhuma fala detectada no áudio (vídeo sem fala, só música ou áudio muito ruim).")
        except Exception as e:  # noqa: BLE001
            estado["etapas"]["transcricao_local"] = f"falhou: {e}"
    if transc is not None:
        gravar_json(trabalho / "transcricao.json", transc)
    else:
        estado["avisos"].append("Não há transcrição: os documentos não podem afirmar o que foi dito.")

    # 5. Quadros + OCR
    if precisa_video and midia is not None:
        if quadros.tem_video(midia):
            limiar = a.limiar_cena or (0.20 if a.modo == "entretenimento" else 0.25)
            dur = meta.get("duration")
            intervalo = a.intervalo or (min(quadros.intervalo_padrao(dur), 6) if a.modo == "entretenimento"
                                        else quadros.intervalo_padrao(dur))
            try:
                # Entretenimento preserva objetos pequenos em movimento (0,4% da imagem);
                # em aulas, um rosto falando não deve gerar dezenas de quadros quase iguais.
                movimento = 0.004 if a.modo == "entretenimento" else 0.02
                r = quadros.extrair(midia, trabalho / "quadros", limiar, intervalo, a.max_quadros,
                                    movimento_minimo=movimento)
                estado["etapas"]["quadros"] = f"ok ({len(r['quadros'])} quadros-chave, {len(r['mosaicos'])} mosaicos)"
                o = ocr.ocr_pasta(trabalho / "quadros", a.idiomas_ocr)
                estado["etapas"]["ocr"] = (f"ok ({o['quadros_com_texto']} quadros com texto, {o['idiomas']})"
                                           if o["ocr"] else o["motivo"])
                if o.get("aviso"):
                    estado["avisos"].append(o["aviso"])
            except SystemExit as e:
                estado["etapas"]["quadros"] = f"falhou: {e}"
        else:
            estado["etapas"]["quadros"] = "arquivo só de áudio"

    # 6. Mapa de som e silêncio (distingue "sem fala" de "silêncio")
    if midia is not None:
        mapa = som.mapear(midia, meta.get("duration"))
        gravar_json(trabalho / "som.json", mapa)
        estado["etapas"]["mapa_de_som"] = (f"ok ({len(mapa['silencios'])} trecho(s) de silêncio)"
                                           if mapa["ok"] else mapa["motivo"])

    # 7. Linha do tempo e segmentos de análise
    estado["resumo"] = linha_do_tempo.montar(trabalho, a.minutos_por_segmento, midia)
    if transc and transc.get("segmentos"):
        incertos = sum(1 for s in transc["segmentos"] if s.get("incerto"))
        if incertos:
            estado["avisos"].append(f"{incertos} trecho(s) de fala com baixa confiança marcados como [incerto].")
    if estado["resumo"]["trechos_sem_fala"]:
        estado["avisos"].append("Há trechos sem fala detectada; o mapa de som nos segmentos diz onde há "
                                "algum som e onde há silêncio.")

    # 8. Remove a mídia baixada (a pedido pode ser mantida). Arquivo local do usuário nunca é apagado.
    if eh_url and midia is not None and midia.exists() and not a.manter_midia:
        midia.unlink()
        estado["midia_apagada"] = True

    estado["metodo_transcricao"] = transc.get("metodo") if transc else None
    estado["titulo"] = meta.get("title")
    if not (transc and transc.get("segmentos")) and not estado["resumo"].get("quadros"):
        if transc is None or midia is None:
            estado["mensagem"] = ("Nada pôde ser analisado: não há legenda nem mídia baixada. "
                                  "Veja erro_download e tente de novo mais tarde.")
            return salvar(SAIDA_FALHA)
    estado["mensagem"] = "Material pronto para análise."
    return salvar(SAIDA_OK)


def main() -> int:
    configurar_saida_utf8()
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("fonte")
    ap.add_argument("--modo", choices=["educacao", "entretenimento"], required=True)
    ap.add_argument("--idioma")
    ap.add_argument("--modelo", default="small", choices=MODELOS)
    ap.add_argument("--forcar-whisper", action="store_true")
    ap.add_argument("--sem-quadros", action="store_true")
    ap.add_argument("--manter-midia", action="store_true")
    ap.add_argument("--limiar-cena", type=float)
    ap.add_argument("--intervalo", type=float)
    ap.add_argument("--max-quadros", type=int, default=200)
    ap.add_argument("--idiomas-ocr", default="por+eng")
    ap.add_argument("--minutos-por-segmento", type=float, default=10)
    ap.add_argument("--trabalho")
    a = ap.parse_args()
    try:
        codigo, estado = processar(a)
    except Exception:  # noqa: BLE001
        print(traceback.format_exc(), file=sys.stderr)
        return SAIDA_FALHA
    imprimir_json(estado)
    return codigo


if __name__ == "__main__":
    sys.exit(main())
