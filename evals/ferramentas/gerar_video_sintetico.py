"""Gera vídeos SINTÉTICOS para testar a skill sem usar conteúdo real ou privado.

Uso: python gerar_video_sintetico.py <pasta-saida> [--tipo aula|falhas|software|longa|sem-fala|todos]

aula:      3 slides (título, gráfico de barras, tabela) + narração em pt-BR (~45 s).
falhas:    a mesma aula com 6 s de chiado e 25 s de silêncio no meio.
software:  demonstração de um editor de texto fictício (menu, opção, resultado).
longa:     12 partes com slide e narração (~10 min), para testar segmentação.
sem-fala:  animação de 12 s sem fala: ações simultâneas, texto sobreposto e humor visual.

A narração usa a voz pt-BR do Windows (System.Speech). Fora do Windows, ou sem
voz instalada, as cenas saem em silêncio e os testes de transcrição precisam
de outro arquivo.

Os arquivos gerados ficam fora do controle de versão (.gitignore).
"""
from __future__ import annotations

import argparse
import os
import subprocess
import sys
import tempfile
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(RAIZ / "scripts"))
from comum import localizar  # noqa: E402

NARRACAO = [
    ("Bem-vindos à aula sobre fotossíntese. Hoje vamos entender como as plantas produzem energia.", "titulo"),
    ("Este gráfico mostra a taxa de fotossíntese em três intensidades de luz. Com luz baixa a taxa é dez, "
     "com luz média é vinte e cinco, e com luz alta chega a quarenta.", "grafico"),
    ("Na tabela, comparamos a fase clara e a fase escura. A fase clara acontece nos tilacoides e produz "
     "oxigênio. A fase escura acontece no estroma e produz glicose.", "tabela"),
]


def fonte(tamanho: int):
    from PIL import ImageFont
    for nome in ("arial.ttf", "DejaVuSans.ttf", "/System/Library/Fonts/Supplemental/Arial.ttf"):
        try:
            return ImageFont.truetype(nome, tamanho)
        except OSError:
            continue
    return ImageFont.load_default()


def slide(tipo: str, caminho: Path) -> None:
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1280, 720), "white")
    d = ImageDraw.Draw(im)
    if tipo == "titulo":
        d.rectangle([0, 0, 1280, 140], fill=(20, 70, 140))
        d.text((60, 40), "Biologia - Aula 3", font=fonte(56), fill="white")
        d.text((60, 260), "Fotossíntese", font=fonte(96), fill=(20, 70, 140))
        d.text((60, 400), "Como as plantas produzem energia", font=fonte(44), fill="black")
    elif tipo == "grafico":
        d.text((60, 30), "Taxa de fotossíntese x intensidade de luz", font=fonte(44), fill="black")
        d.line([150, 620, 1150, 620], fill="black", width=4)
        d.line([150, 620, 150, 150], fill="black", width=4)
        d.text((560, 650), "Intensidade de luz", font=fonte(30), fill="black")
        d.text((20, 120), "Taxa (u.a.)", font=fonte(28), fill="black")
        for i, (rot, val, cor) in enumerate([("Baixa", 10, (200, 80, 80)), ("Média", 25, (220, 170, 40)),
                                              ("Alta", 40, (60, 150, 70))]):
            x = 260 + i * 300
            topo = 620 - val * 11
            d.rectangle([x, topo, x + 160, 620], fill=cor)
            d.text((x + 50, topo - 45), str(val), font=fonte(36), fill="black")
            d.text((x + 35, 625), rot, font=fonte(30), fill="black")
    else:
        d.text((60, 30), "Fases da fotossíntese", font=fonte(52), fill="black")
        linhas = [("Fase", "Local", "Produto"), ("Clara", "Tilacoides", "Oxigênio (O2)"),
                  ("Escura", "Estroma", "Glicose")]
        for r, linha in enumerate(linhas):
            for c, cel in enumerate(linha):
                x0, y0 = 100 + c * 360, 180 + r * 120
                d.rectangle([x0, y0, x0 + 360, y0 + 120], outline="black", width=3,
                            fill=(220, 230, 245) if r == 0 else "white")
                d.text((x0 + 20, y0 + 38), cel, font=fonte(40), fill="black")
    im.save(caminho)


def tts_windows(texto: str, wav: Path) -> bool:
    if os.name != "nt":
        return False
    ps = (
        "Add-Type -AssemblyName System.Speech;"
        "$s = New-Object System.Speech.Synthesis.SpeechSynthesizer;"
        "$v = $s.GetInstalledVoices() | Where-Object { $_.VoiceInfo.Culture.Name -eq 'pt-BR' } | Select-Object -First 1;"
        "if ($v) { $s.SelectVoice($v.VoiceInfo.Name) } else { exit 3 };"
        f"$s.SetOutputToWaveFile('{wav}');"
        "$s.Speak([Console]::In.ReadToEnd()); $s.Dispose()"
    )
    p = subprocess.run(["powershell", "-NoProfile", "-Command", ps], input=texto, text=True,
                       encoding="utf-8", capture_output=True)
    return p.returncode == 0 and wav.exists() and wav.stat().st_size > 1000


def tela_software(passo: int, caminho: Path) -> None:
    """Telas de um editor de texto fictício para simular uma demonstração."""
    from PIL import Image, ImageDraw
    im = Image.new("RGB", (1280, 720), (235, 235, 235))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, 1280, 50], fill=(50, 50, 60))
    d.text((20, 12), "Editor Exemplo - documento.txt", font=fonte(26), fill="white")
    menus = ["Arquivo", "Editar", "Formatar", "Ajuda"]
    for i, m in enumerate(menus):
        d.text((20 + i * 150, 62), m, font=fonte(26), fill="black")
    d.rectangle([20, 110, 1260, 700], fill="white", outline=(150, 150, 150))
    d.text((40, 130), "Relatório de laboratório", font=fonte(32), fill="black")
    if passo >= 1:
        d.rectangle([170, 55, 300, 95], fill=(200, 220, 255))
        d.text((170, 62), "Formatar", font=fonte(26), fill="black")
        d.rectangle([170, 95, 470, 255], fill="white", outline="black")
        for j, op in enumerate(["Negrito", "Itálico", "Tamanho da fonte...", "Alinhar ao centro"]):
            d.text((185, 105 + j * 37), op, font=fonte(24), fill="black")
    if passo == 1:
        d.rectangle([172, 215, 468, 252], outline=(220, 0, 0), width=3)
    if passo >= 2:
        im2 = Image.new("RGB", (1280, 720), (235, 235, 235))
        im = im2
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 1280, 50], fill=(50, 50, 60))
        d.text((20, 12), "Editor Exemplo - documento.txt", font=fonte(26), fill="white")
        for i, m in enumerate(menus):
            d.text((20 + i * 150, 62), m, font=fonte(26), fill="black")
        d.rectangle([20, 110, 1260, 700], fill="white", outline=(150, 150, 150))
        d.text((470, 130), "Relatório de laboratório", font=fonte(32), fill="black")
        d.text((40, 650), "Título centralizado", font=fonte(22), fill=(0, 120, 0))
    im.save(caminho)


NARRACAO_SOFTWARE = [
    ("Vamos centralizar o título do relatório. Esta é a tela inicial do editor, com o título alinhado à esquerda.", 0),
    ("Clique no menu Formatar. Abre uma lista com quatro opções. Escolha a última, alinhar ao centro.", 1),
    ("Pronto. O título agora está no centro da página e a barra inferior confirma a alteração.", 2),
]

TOPICOS_LONGA = [
    "a luz como fonte de energia", "a clorofila e a cor das folhas", "a entrada de gás carbônico pelos estômatos",
    "a absorção de água pelas raízes", "a fase clara nos tilacoides", "a produção de oxigênio",
    "o ciclo de Calvin no estroma", "a formação da glicose", "os fatores que limitam a fotossíntese",
    "a relação com a respiração celular", "a importância para as cadeias alimentares", "revisão geral da aula",
]


def _clipe(ffmpeg: str, png: Path, wav: Path | None, segundos: float, mp4: Path, ruido: bool = False) -> None:
    if wav is not None:
        audio = ["-i", str(wav)]
    elif ruido:
        audio = ["-f", "lavfi", "-i", f"anoisesrc=d={segundos}:c=pink:a=0.5:r=22050"]
    else:
        audio = ["-f", "lavfi", "-i", "anullsrc=r=22050:cl=mono"]
    # Duração explícita: "-shortest" com imagem em laço deixa o vídeo mais
    # longo que o áudio e dessincroniza a concatenação.
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-loop", "1", "-i", str(png), *audio,
                    "-t", f"{segundos:.3f}", "-c:v", "libx264", "-tune", "stillimage", "-pix_fmt", "yuv420p",
                    "-r", "10", "-c:a", "aac", "-ar", "22050", "-ac", "1", str(mp4)], check=True)


def _cena_falada(ffmpeg: str, tmp: Path, nome: str, png: Path, texto: str) -> Path:
    import wave
    wav, mp4 = tmp / f"{nome}.wav", tmp / f"{nome}.mp4"
    if tts_windows(texto, wav):
        with wave.open(str(wav)) as w:
            segundos = w.getnframes() / w.getframerate()
        _clipe(ffmpeg, png, wav, segundos, mp4)
    else:
        _clipe(ffmpeg, png, None, 8, mp4)
    return mp4


def _concatenar(ffmpeg: str, tmp: Path, partes: list[Path], destino: Path) -> Path:
    lista = tmp / "lista.txt"
    lista.write_text("".join(f"file '{p.as_posix()}'\n" for p in partes), encoding="utf-8")
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-f", "concat", "-safe", "0", "-i", str(lista),
                    "-c", "copy", str(destino)], check=True)
    return destino


def gerar_aula(saida: Path, ffmpeg: str, falhas: bool = False) -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="sint-"))
    partes = []
    for i, (texto, tipo) in enumerate(NARRACAO):
        png = tmp / f"s{i}.png"
        slide(tipo, png)
        partes.append(_cena_falada(ffmpeg, tmp, f"s{i}", png, texto))
        if falhas and i == 1:
            # 6 s de chiado forte seguidos de 25 s de silêncio com o gráfico na tela.
            r, s = tmp / "ruido.mp4", tmp / "silencio.mp4"
            _clipe(ffmpeg, png, None, 6, r, ruido=True)
            _clipe(ffmpeg, png, None, 25, s)
            partes += [r, s]
    nome = "aula-sintetica-com-falhas.mp4" if falhas else "aula-sintetica-fotossintese.mp4"
    return _concatenar(ffmpeg, tmp, partes, saida / nome)


def gerar_software(saida: Path, ffmpeg: str) -> Path:
    tmp = Path(tempfile.mkdtemp(prefix="sint-"))
    partes = []
    for i, (texto, passo) in enumerate(NARRACAO_SOFTWARE):
        png = tmp / f"t{i}.png"
        tela_software(passo, png)
        partes.append(_cena_falada(ffmpeg, tmp, f"t{i}", png, texto))
    return _concatenar(ffmpeg, tmp, partes, saida / "demonstracao-sintetica-software.mp4")


def gerar_longa(saida: Path, ffmpeg: str) -> Path:
    """Aula de cerca de 10 a 12 minutos: 12 blocos com slide próprio."""
    from PIL import Image, ImageDraw
    tmp = Path(tempfile.mkdtemp(prefix="sint-"))
    partes = []
    for n, topico in enumerate(TOPICOS_LONGA, 1):
        png = tmp / f"p{n}.png"
        im = Image.new("RGB", (1280, 720), "white")
        d = ImageDraw.Draw(im)
        d.rectangle([0, 0, 1280, 120], fill=(20, 70, 140))
        d.text((50, 35), f"Parte {n} de {len(TOPICOS_LONGA)}", font=fonte(48), fill="white")
        d.text((50, 280), topico.capitalize(), font=fonte(54), fill="black")
        im.save(png)
        texto = (f"Parte {n}. Agora vamos estudar {topico}. "
                 f"Este é um ponto importante da fotossíntese e costuma aparecer nas provas. "
                 f"Repare que {topico} se conecta com o que vimos na parte anterior. "
                 f"Vou repetir para fixar: o tema desta parte é {topico}. "
                 f"Anote este tópico no seu caderno, porque na revisão final vamos voltar a ele. "
                 f"Pense em um exemplo do dia a dia que envolva {topico} antes de seguir para a próxima parte.")
        partes.append(_cena_falada(ffmpeg, tmp, f"p{n}", png, texto))
    return _concatenar(ffmpeg, tmp, partes, saida / "aula-sintetica-longa.mp4")


def gerar_sem_fala(saida: Path, ffmpeg: str) -> Path:
    """Animação de 12 s, sem fala: bola vermelha tenta passar por uma caixa
    (bate e cai para trás, depois pula), um pássaro amarelo cruza o céu ao
    mesmo tempo e textos aparecem sobrepostos."""
    from PIL import Image, ImageDraw
    tmp = Path(tempfile.mkdtemp(prefix="sint-"))
    fps, total = 10, 120
    for f in range(total):
        t = f / fps
        im = Image.new("RGB", (1280, 720), (150, 205, 240))
        d = ImageDraw.Draw(im)
        d.rectangle([0, 600, 1280, 720], fill=(60, 160, 70))
        d.rectangle([700, 440, 860, 600], fill=(120, 120, 120))  # caixa cinza
        if t < 4:
            x, y = 100 + t * 130, 520
        elif t < 5.5:
            x, y = 620 - (t - 4) * 120, 520 - 60 * (1 - abs((t - 4.75) / 0.75))  # bate e volta
        elif t < 8:
            x, y = 440, 520
        else:
            p = min(1, (t - 8) / 2.5)
            x, y = 440 + p * 600, 520 - 320 * (4 * p * (1 - p))  # pulo em arco
        d.ellipse([x - 80, y - 80, x + 80, y + 80], fill=(220, 30, 30))
        if 5 <= t < 8:
            d.ellipse([x - 40, y - 30, x - 10, y], fill="white")  # olhos arregalados
            d.ellipse([x + 10, y - 30, x + 40, y], fill="white")
        bx = 1300 - t * 140  # pássaro cruzando o céu
        d.polygon([(bx, 120), (bx + 60, 100), (bx + 60, 140)], fill=(240, 210, 0))
        if t < 3:
            d.text((420, 40), "Era uma vez uma bola", font=fonte(48), fill="black")
        if 8 <= t < 10.5:
            d.text((480, 40), "Tentativa 2", font=fonte(48), fill="black")
        if t >= 11:
            d.text((580, 300), "FIM", font=fonte(96), fill="black")
        im.save(tmp / f"f{f:04d}.png")
    destino = saida / "animacao-sintetica-sem-fala.mp4"
    subprocess.run([ffmpeg, "-y", "-loglevel", "error", "-framerate", str(fps), "-i", str(tmp / "f%04d.png"),
                    "-f", "lavfi", "-i", "sine=frequency=220:duration=12",
                    "-t", "12", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-c:a", "aac", str(destino)], check=True)
    return destino


GERADORES = {
    "aula": lambda s, f: gerar_aula(s, f),
    "falhas": lambda s, f: gerar_aula(s, f, falhas=True),
    "software": gerar_software,
    "longa": gerar_longa,
    "sem-fala": gerar_sem_fala,
}


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("saida")
    ap.add_argument("--tipo", choices=[*GERADORES, "todos"], default="aula")
    a = ap.parse_args()
    ffmpeg = localizar("ffmpeg")
    if not ffmpeg:
        print("FFmpeg não encontrado.", file=sys.stderr)
        return 1
    saida = Path(a.saida)
    saida.mkdir(parents=True, exist_ok=True)
    tipos = list(GERADORES) if a.tipo == "todos" else [a.tipo]
    for t in tipos:
        print(GERADORES[t](saida, ffmpeg))
    return 0


if __name__ == "__main__":
    sys.exit(main())
