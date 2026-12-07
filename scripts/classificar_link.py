"""Classifica uma fonte de vídeo antes de qualquer acesso.

Uso: python classificar_link.py <url-ou-caminho>

Não acessa a rede: decide apenas pelo endereço. Saída em JSON com
  tipo: publico | educacional | streaming_fora_do_escopo | arquivo_local | desconhecido
  bloqueado: true quando a skill não deve tentar acessar
"""
from __future__ import annotations

import sys
from pathlib import Path
from urllib.parse import urlparse

sys.path.insert(0, str(Path(__file__).resolve().parent))
from comum import configurar_saida_utf8, imprimir_json  # noqa: E402

# Serviços comerciais de streaming: fora do escopo em qualquer modo.
STREAMING = {
    "netflix.com": "Netflix",
    "primevideo.com": "Amazon Prime Video",
    "disneyplus.com": "Disney+",
    "starplus.com": "Star+",
    "max.com": "Max",
    "hbomax.com": "HBO Max",
    "paramountplus.com": "Paramount+",
    "globoplay.globo.com": "Globoplay",
    "telecineplay.com.br": "Telecine",
    "telecine.com.br": "Telecine",
    "tv.apple.com": "Apple TV",
    "crunchyroll.com": "Crunchyroll",
    "mubi.com": "MUBI",
    "looke.com.br": "Looke",
    "clarotvmais.com.br": "Claro TV+",
    "directvgo.com": "DIRECTV GO",
    "hulu.com": "Hulu",
    "peacocktv.com": "Peacock",
}

# Plataformas públicas de compartilhamento de vídeo.
PUBLICAS = {
    "youtube.com": "YouTube",
    "youtu.be": "YouTube",
    "youtube-nocookie.com": "YouTube",
    "vimeo.com": "Vimeo",
    "loom.com": "Loom",
    "instagram.com": "Instagram",
    "tiktok.com": "TikTok",
    "facebook.com": "Facebook",
    "fb.watch": "Facebook",
    "x.com": "X (Twitter)",
    "twitter.com": "X (Twitter)",
    "dailymotion.com": "Dailymotion",
    "twitch.tv": "Twitch",
    "kwai.com": "Kwai",
    "threads.net": "Threads",
    "reddit.com": "Reddit",
    "archive.org": "Internet Archive",
    "ted.com": "TED",
}

# Indícios de ambientes educacionais que costumam exigir login.
EDUCACIONAIS = {
    "moodle": "Moodle",
    "instructure.com": "Canvas",
    "blackboard": "Blackboard",
    "classroom.google.com": "Google Classroom",
    "hotmart.com": "Hotmart",
    "udemy.com": "Udemy",
    "coursera.org": "Coursera",
    "alura.com.br": "Alura",
    "edx.org": "edX",
    "teams.microsoft.com": "Microsoft Teams",
    "sharepoint.com": "SharePoint / Stream",
    "kajabi.com": "Kajabi",
    "memberkit.com.br": "Memberkit",
    "eadbox.com": "EADBOX",
    "dio.me": "DIO",
    "rocketseat.com.br": "Rocketseat",
    "domestika.org": "Domestika",
    "skillshare.com": "Skillshare",
    "linkedin.com/learning": "LinkedIn Learning",
}
INDICIOS_EDU = (".edu", ".edu.br", "ava.", "ead.", "/ead", "portal", "aluno", "academico", "virtual.")


def _dominio_casa(host: str, dominio: str) -> bool:
    return host == dominio or host.endswith("." + dominio)


def classificar(fonte: str) -> dict:
    fonte = fonte.strip()
    caminho = Path(fonte)
    if not fonte.lower().startswith(("http://", "https://")):
        if caminho.exists():
            return {"fonte": fonte, "tipo": "arquivo_local", "plataforma": "Arquivo local",
                    "bloqueado": False, "motivo": "Arquivo no computador do usuário."}
        if "." in fonte.split("/")[0] and " " not in fonte:
            fonte = "https://" + fonte  # endereço sem protocolo
        else:
            return {"fonte": fonte, "tipo": "desconhecido", "plataforma": None, "bloqueado": True,
                    "motivo": "Não é um link nem um arquivo existente. A skill precisa do link direto "
                              "do vídeo ou do caminho de um arquivo; um título não basta."}

    url = urlparse(fonte)
    host = (url.hostname or "").lower().removeprefix("www.").removeprefix("m.")
    caminho_url = (url.path or "").lower()
    endereco = host + caminho_url

    for dominio, nome in STREAMING.items():
        if _dominio_casa(host, dominio):
            return {"fonte": fonte, "tipo": "streaming_fora_do_escopo", "plataforma": nome,
                    "bloqueado": True,
                    "motivo": f"{nome} é um serviço comercial de streaming, fora do escopo da skill. "
                              "A skill não acessa catálogos, sessões, players protegidos ou DRM."}
    # Amazon e Google Play: só a parte de vídeo é streaming.
    if _dominio_casa(host, "amazon.com") or _dominio_casa(host, "amazon.com.br"):
        if "/gp/video" in caminho_url or "/video/" in caminho_url:
            return {"fonte": fonte, "tipo": "streaming_fora_do_escopo", "plataforma": "Amazon Prime Video",
                    "bloqueado": True, "motivo": "Amazon Prime Video está fora do escopo da skill."}
    if host == "play.google.com" and "/movies" in caminho_url:
        return {"fonte": fonte, "tipo": "streaming_fora_do_escopo", "plataforma": "Google Play Filmes",
                "bloqueado": True, "motivo": "Google Play Filmes está fora do escopo da skill."}

    for dominio, nome in EDUCACIONAIS.items():
        if "/" in dominio:
            if dominio in endereco:
                return _edu(fonte, nome)
        elif dominio in host:
            return _edu(fonte, nome)

    for dominio, nome in PUBLICAS.items():
        if _dominio_casa(host, dominio):
            return {"fonte": fonte, "tipo": "publico", "plataforma": nome, "bloqueado": False,
                    "motivo": "Plataforma pública. Será acessada sem login, cookies ou sessão."}

    if any(ind in endereco for ind in INDICIOS_EDU):
        return _edu(fonte, host)

    return {"fonte": fonte, "tipo": "desconhecido", "plataforma": host or None, "bloqueado": False,
            "motivo": "Plataforma não reconhecida. Tente primeiro como vídeo público, sem login. "
                      "Se for um ambiente educacional com login, use o fluxo de navegador."}


def _edu(fonte: str, nome: str) -> dict:
    return {"fonte": fonte, "tipo": "educacional", "plataforma": nome, "bloqueado": False,
            "motivo": "Ambiente educacional que pode exigir login. Use o fluxo de navegador com "
                      "login manual feito pelo usuário (references/NAVEGADOR-AUTENTICADO.md)."}


def main() -> int:
    configurar_saida_utf8()
    if len(sys.argv) != 2:
        print("Uso: python classificar_link.py <url-ou-caminho>", file=sys.stderr)
        return 2
    resultado = classificar(sys.argv[1])
    imprimir_json(resultado)
    return 3 if resultado["bloqueado"] else 0


if __name__ == "__main__":
    sys.exit(main())
