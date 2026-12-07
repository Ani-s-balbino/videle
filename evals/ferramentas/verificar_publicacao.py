"""Verificação de segurança e integridade antes de publicar o repositório.

Uso:
  python evals/ferramentas/verificar_publicacao.py                  verifica o repositório
  python evals/ferramentas/verificar_publicacao.py --manifesto      também grava SHA256SUMS
  python evals/ferramentas/verificar_publicacao.py --comparar <pasta>
        confere se uma cópia instalada (ex.: ~/.claude/skills/videle)
        é idêntica aos arquivos publicáveis do repositório

Regra do projeto: o repositório público contém só código, instruções,
documentação, referências, scripts genéricos e exemplos sintéticos. Tudo o que
é privado (biblioteca, transcrições, audiodescrições, materiais acadêmicos,
temporários, credenciais) fica no computador de cada pessoa.

Sai com código 1 se houver qualquer ERRO. AVISOS não bloqueiam, mas devem ser lidos.
Somente biblioteca padrão; não acessa a rede.
"""
from __future__ import annotations

import argparse
import ast
import fnmatch
import hashlib
import re
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[2]
OBRIGATORIOS = ["SKILL.md", "README.md", "SECURITY.md", "PRIVACY.md", "LICENSE", ".gitignore", "CHANGELOG.md"]
TAMANHO_MAXIMO = 1_000_000

EXT_PROIBIDAS = {
    ".mp4", ".mkv", ".webm", ".mov", ".avi", ".m4v", ".flv", ".m2ts", ".wav", ".mp3", ".m4a",
    ".aac", ".ogg", ".opus", ".flac", ".jpg", ".jpeg", ".png", ".gif", ".webp", ".vtt", ".srt",
    ".har", ".cookies", ".sqlite", ".db", ".pem", ".key", ".p12", ".pfx", ".zip", ".7z", ".rar",
}
NOMES_PROIBIDOS = re.compile(r"(^\.env($|\.)|cookies?\.txt$|storage_state|credentials?\.json$|^id_rsa|\.log$)", re.I)
# Documentos que só existem como resultado de processamento real.
NOMES_DE_RESULTADO = re.compile(r"^0[0-4]-(indice|transcricao-revisada|audiodescricao|guia-de-estudo|"
                                r"compreensao-do-conteudo|linha-do-tempo)\.md$|^transcricao-bruta\.md$")
PASTAS_PERMITIDAS_PARA_MODELOS = ("assets/modelos/",)

SEGREDOS = [
    ("chave AWS", re.compile(r"AKIA[0-9A-Z]{16}")),
    ("chave Anthropic/OpenAI", re.compile(r"\bsk-(ant-)?[A-Za-z0-9_\-]{20,}")),
    ("token GitHub", re.compile(r"\b(ghp|gho|ghu|ghs|ghr)_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,}")),
    ("token Slack", re.compile(r"\bxox[abprs]-[A-Za-z0-9-]{10,}")),
    ("chave Google", re.compile(r"\bAIza[0-9A-Za-z_\-]{35}")),
    ("token Hugging Face", re.compile(r"\bhf_[A-Za-z0-9]{30,}")),
    ("chave privada", re.compile(r"-----BEGIN (RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----")),
    ("JWT", re.compile(r"\beyJ[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}\.[A-Za-z0-9_\-]{10,}")),
    ("URL assinada ou com token", re.compile(r"https?://\S+[?&](token|access_token|sig|signature|X-Amz-Signature|"
                                             r"Policy|Key-Pair-Id|session|auth)=", re.I)),
]
EMAIL = re.compile(r"\b[A-Za-z0-9._%+\-]+@[A-Za-z0-9.\-]+\.[A-Za-z]{2,}\b")
EMAILS_PERMITIDOS = re.compile(r"@(example\.(com|org)|exemplo\.(com|com\.br|edu\.br))$|^noreply@", re.I)
CAMINHO_PESSOAL = re.compile(r"[A-Za-z]:\\+Users\\+(?!SeuNome\b|SEU|<|Public\b|\.\.\.)[A-Za-z0-9._\-]+|"
                             r"/(?:Users|home)/(?!SeuNome\b|seu-usuario\b|<|\$|\.\.\.)[a-z][A-Za-z0-9._\-]+")
TERMO_PROIBIDO = re.compile(r"portador(a|es|as)? de deficiência", re.I)
TEXTO = {".md", ".py", ".json", ".txt", ".yaml", ".yml", ".toml", ".sh", ".ps1", ""}

MODULOS_DE_REDE = {"requests", "urllib.request", "http.client", "socket", "httpx", "aiohttp", "ftplib", "smtplib"}
FLAGS_PROIBIDAS = {"--cookies", "--cookies-from-browser", "--username", "--password", "--netrc", "--add-header",
                   "--remote-components"}  # este último baixaria código do GitHub em tempo de execução


def padroes_gitignore() -> list[str]:
    arq = RAIZ / ".gitignore"
    if not arq.exists():
        return []
    return [l.strip() for l in arq.read_text(encoding="utf-8").splitlines() if l.strip() and not l.startswith("#")]


def ignorado(rel: str, padroes: list[str]) -> bool:
    partes = rel.split("/")
    for p in padroes:
        if p.startswith("!"):
            continue
        if p.endswith("/"):
            nome = p.rstrip("/")
            if "/" in nome or "*" in nome and "/" in nome:
                if fnmatch.fnmatch(rel, nome + "/*") or fnmatch.fnmatch(rel, nome.replace("**/", "") + "/*"):
                    return True
            elif any(fnmatch.fnmatch(d, nome) for d in partes[:-1]):
                return True
        elif "/" in p:
            alvo = p.lstrip("/")
            if fnmatch.fnmatch(rel, alvo) or fnmatch.fnmatch(rel, alvo.replace("**/", "")):
                return True
        elif fnmatch.fnmatch(partes[-1], p):
            return True
    return False


def arquivos_publicaveis() -> list[Path]:
    padroes = padroes_gitignore()
    saida = []
    for p in sorted(RAIZ.rglob("*")):
        if not p.is_file() or ".git" in p.relative_to(RAIZ).parts:
            continue
        rel = p.relative_to(RAIZ).as_posix()
        if not ignorado(rel, padroes):
            saida.append(p)
    return saida


def eh_docstring(no, pai) -> bool:
    return isinstance(pai, ast.Expr)


# Únicos arquivos autorizados a acessar a rede: instaladores que a pessoa roda por decisão própria,
# com endereço fixo e SHA-256 conferido. Os scripts de uso diário (scripts/) continuam sem rede.
REDE_PERMITIDA = {"instalacao/instalar_portugues_ocr.py"}


def verificar_python(caminho: Path, rel: str, erros: list, avisos: list) -> None:
    try:
        arvore = ast.parse(caminho.read_text(encoding="utf-8"))
    except SyntaxError as e:
        erros.append(f"{rel}: erro de sintaxe ({e})")
        return
    pais = {}
    for pai in ast.walk(arvore):
        for filho in ast.iter_child_nodes(pai):
            pais[filho] = pai
    for no in ast.walk(arvore):
        if isinstance(no, (ast.Import, ast.ImportFrom)):
            nomes = [a.name for a in no.names] if isinstance(no, ast.Import) else [no.module or ""]
            for n in nomes:
                if rel in REDE_PERMITIDA:
                    continue
                if n in MODULOS_DE_REDE or any(n.startswith(m + ".") for m in MODULOS_DE_REDE):
                    erros.append(f"{rel}:{no.lineno}: importa módulo de rede '{n}'")
        if isinstance(no, ast.Call):
            nome = ast.unparse(no.func)
            if nome in ("os.system", "os.popen", "eval", "exec", "pickle.loads", "marshal.loads"):
                erros.append(f"{rel}:{no.lineno}: chamada perigosa '{nome}'")
            for kw in no.keywords:
                if kw.arg == "shell" and isinstance(kw.value, ast.Constant) and kw.value.value is True:
                    erros.append(f"{rel}:{no.lineno}: subprocess com shell=True")
        # As opções proibidas só importam no código que roda na skill; testes e
        # este verificador precisam citá-las para procurá-las.
        if (rel.startswith("scripts/") and isinstance(no, ast.Constant) and isinstance(no.value, str)
                and not eh_docstring(no, pais.get(no))):
            if no.value.strip() in FLAGS_PROIBIDAS:
                erros.append(f"{rel}:{no.lineno}: usa a opção proibida '{no.value.strip()}'")


def verificar() -> tuple[list[str], list[str], list[Path]]:
    erros: list[str] = []
    avisos: list[str] = []
    arquivos = arquivos_publicaveis()
    nomes_rel = {p.relative_to(RAIZ).as_posix() for p in arquivos}
    for obrig in OBRIGATORIOS:
        if obrig not in nomes_rel:
            erros.append(f"arquivo obrigatório ausente: {obrig}")

    for p in arquivos:
        rel = p.relative_to(RAIZ).as_posix()
        if p.suffix.lower() in EXT_PROIBIDAS:
            erros.append(f"{rel}: tipo de arquivo que não pode ser publicado ({p.suffix})")
            continue
        if NOMES_PROIBIDOS.search(p.name):
            erros.append(f"{rel}: nome de arquivo sensível")
        if NOMES_DE_RESULTADO.match(p.name) and not rel.startswith(PASTAS_PERMITIDAS_PARA_MODELOS):
            erros.append(f"{rel}: parece um resultado real de processamento (transcrição/audiodescrição)")
        if any(seg in rel for seg in ("Biblioteca-Audiovisual/", "/videle-", "user-data", "-workspace/")):
            erros.append(f"{rel}: caminho de dados privados dentro do repositório")
        if p.stat().st_size > TAMANHO_MAXIMO:
            avisos.append(f"{rel}: arquivo grande ({p.stat().st_size // 1024} KB)")
        if p.suffix.lower() not in TEXTO:
            avisos.append(f"{rel}: tipo de arquivo não verificado ({p.suffix})")
            continue
        texto = p.read_text(encoding="utf-8", errors="replace")
        for n, linha in enumerate(texto.splitlines(), 1):
            for nome, rx in SEGREDOS:
                if rx.search(linha):
                    erros.append(f"{rel}:{n}: possível {nome}")
            for m in EMAIL.finditer(linha):
                if not EMAILS_PERMITIDOS.search(m.group()):
                    erros.append(f"{rel}:{n}: endereço de e-mail ({m.group()})")
            if CAMINHO_PESSOAL.search(linha):
                erros.append(f"{rel}:{n}: caminho com nome de usuário ({CAMINHO_PESSOAL.search(linha).group()})")
            if TERMO_PROIBIDO.search(linha):
                erros.append(f"{rel}:{n}: termo capacitista proibido no projeto")
        if p.resolve() == Path(__file__).resolve():
            pass  # o próprio verificador cita os marcadores que procura
        elif "SEU-USUARIO" in texto:
            avisos.append(f"{rel}: contém o marcador SEU-USUARIO (trocar pelo endereço real ao publicar)")
        if "[NOME DO(A) MANTENEDOR(A)]" in texto and p.resolve() != Path(__file__).resolve():
            avisos.append(f"{rel}: titular dos direitos autorais ainda não preenchido")
        if p.suffix == ".py":
            verificar_python(p, rel, erros, avisos)
    return erros, avisos, arquivos


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for bloco in iter(lambda: f.read(65536), b""):
            h.update(bloco)
    return h.hexdigest()


def main() -> int:
    for fluxo in (sys.stdout, sys.stderr):
        try:
            fluxo.reconfigure(encoding="utf-8", errors="replace")
        except (AttributeError, ValueError):
            pass
    ap = argparse.ArgumentParser()
    ap.add_argument("--manifesto", action="store_true", help="grava SHA256SUMS na raiz")
    ap.add_argument("--comparar", help="pasta de uma cópia instalada para conferir integridade")
    a = ap.parse_args()

    erros, avisos, arquivos = verificar()
    print(f"Arquivos publicáveis: {len(arquivos)}")
    ignorados = [p.relative_to(RAIZ).as_posix() for p in RAIZ.rglob("*")
                 if p.is_file() and p not in arquivos and ".git" not in p.parts]
    print(f"Arquivos ignorados pelo .gitignore: {len(ignorados)}")
    for i in ignorados:
        print(f"  (ignorado) {i}")

    if a.manifesto or a.comparar:
        somas = {p.relative_to(RAIZ).as_posix(): sha256(p) for p in arquivos
                 if p.name != "SHA256SUMS"}
        if a.manifesto:
            (RAIZ / "SHA256SUMS").write_text("".join(f"{h}  {r}\n" for r, h in sorted(somas.items())),
                                             encoding="utf-8", newline="\n")
            print("SHA256SUMS gravado.")
        if a.comparar:
            alvo = Path(a.comparar).expanduser()
            for rel, h in sorted(somas.items()):
                if rel.startswith("evals/"):
                    continue  # a instalação pessoal não precisa dos testes
                destino = alvo / rel
                if not destino.exists():
                    erros.append(f"instalação: falta {rel}")
                elif sha256(destino) != h:
                    erros.append(f"instalação: {rel} difere do repositório")
            extras = [q.relative_to(alvo).as_posix() for q in alvo.rglob("*")
                      if q.is_file() and "__pycache__" not in q.parts and q.relative_to(alvo).as_posix() not in somas]
            for e in extras:
                avisos.append(f"instalação: arquivo a mais na cópia instalada: {e}")

    for av in avisos:
        print(f"AVISO: {av}")
    for er in erros:
        print(f"ERRO: {er}")
    print(f"\nResultado: {len(erros)} erro(s), {len(avisos)} aviso(s).")
    return 1 if erros else 0


if __name__ == "__main__":
    sys.exit(main())
