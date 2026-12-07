# Instalação detalhada

Este guia leva você da máquina limpa até a skill funcionando. Cada etapa tem uma forma de conferir se deu certo. Faça uma etapa de cada vez.

Antes de começar, leia a seção "Segurança, privacidade e responsabilidade de uso" do [README](../README.md). Revisar o código antes de instalar é parte do processo, e os scripts em `scripts/` são curtos.

## O que será instalado

| Item | Obrigatório | Observação |
|---|---|---|
| Claude Code | Sim | Com login feito |
| Python 3.10 ou superior | Sim | Testado com 3.14 |
| FFmpeg e FFprobe | Sim | Testado com 9.1 |
| yt-dlp | Sim, para links | Testado com 2026.12.06 |
| faster-whisper | Sim, sem legenda | Testado com 1.2.1 |
| Pillow | Sim | Quadros repetidos e mosaicos |
| Tesseract e idioma português | Opcional | Testado com 5.4 |
| Node.js 20 ou superior | Só para EAD com login | Necessário para o MCP de navegador |

## Windows (PowerShell)

Abra o PowerShell pelo menu Iniciar. Os comandos abaixo não precisam de administrador, exceto quando o instalador de um programa pedir.

### 1. Claude Code

Siga a instalação oficial da Anthropic para Windows e entre com a sua conta. Confira:

```powershell
claude --version
```

### 2. Python

Baixe o instalador no [site oficial do Python](https://www.python.org/downloads/). Na primeira tela, marque "Add python.exe to PATH". Depois confira:

```powershell
python --version
```

Se aparecer uma mensagem sobre a Microsoft Store em vez da versão, veja a seção Problemas comuns.

### 3. FFmpeg

```powershell
winget install --id Gyan.FFmpeg -e
```

Feche o PowerShell, abra de novo e confira:

```powershell
ffmpeg -version
ffprobe -version
```

### 4. Bibliotecas Python

```powershell
python -m pip install --upgrade pip
python -m pip install --upgrade yt-dlp faster-whisper Pillow
```

Para instalar exatamente as versões com que a skill foi testada, use o arquivo `requirements.txt` da pasta da skill: `python -m pip install -r requirements.txt`.

Confira:

```powershell
python -m yt_dlp --version
python -c "import faster_whisper, PIL; print('ok')"
```

### 5. Tesseract e português (opcional)

O OCR lê o texto que aparece nos quadros. Sem ele, o Claude lê o texto olhando as imagens, o que também funciona, só que com mais esforço.

```powershell
winget install --id UB-Mannheim.TesseractOCR -e
```

Essa instalação traz só o inglês. Para instalar o português, rode o instalador da skill, na pasta da skill:

```powershell
python instalacao\instalar_portugues_ocr.py
```

Ele baixa `por.traineddata` e `eng.traineddata` do repositório oficial [tesseract-ocr/tessdata_fast](https://github.com/tesseract-ocr/tessdata_fast) (versão 4.1.0), confere o SHA-256 de cada arquivo e grava em `%LOCALAPPDATA%\videle\tessdata`. Se o arquivo baixado não bater com o esperado, nada é gravado. Para só conferir o que está instalado, use `--verificar`.

Se preferir instalar à mão, baixe os dois arquivos do mesmo repositório e copie-os para essa pasta.

A skill usa essa pasta automaticamente. Não é preciso mexer na pasta de instalação do Tesseract nem ter permissão de administrador. Se a pasta do usuário tiver arquivos `.traineddata`, a skill lista os idiomas a partir dela. Por isso, se você colocar só `por.traineddata` ali, coloque também `eng.traineddata` (do mesmo repositório) para manter o inglês.

### 6. A skill

Baixe a skill do [repositório no GitHub](https://github.com/ani-s-balbino/videle) direto para a pasta de skills do seu usuário (precisa do Git instalado):

```powershell
git clone https://github.com/ani-s-balbino/videle "$env:USERPROFILE\.claude\skills\videle"
```

Sem o Git, use o botão "Code", opção "Download ZIP", na página do repositório; extraia e copie a pasta `videle` para `%USERPROFILE%\.claude\skills\`.

Reinicie o Claude Code. Dentro dele, digite `/videle` para ver se a skill aparece.

### 7. Navegador para EAD (só se precisar)

Instale o Node.js 20 ou superior pelo [site oficial do Node.js](https://nodejs.org/) e confira:

```powershell
node --version
```

Depois adicione o Playwright MCP:

```powershell
claude mcp add playwright --scope user -- npx -y @playwright/mcp@latest
```

Se o servidor aparecer como com falha em `claude mcp list`, remova e adicione de novo usando `cmd /c`, que o Windows costuma exigir para o `npx`:

```powershell
claude mcp remove playwright
claude mcp add playwright --scope user -- cmd /c npx -y @playwright/mcp@latest
claude mcp list
```

O resultado esperado é o servidor `playwright` conectado.

## macOS e Linux

Os comandos abaixo foram escritos para esses sistemas, mas não foram testados neles.

### 1. Claude Code

Siga a instalação oficial da Anthropic e confira com `claude --version`.

### 2. Python

```bash
python3 --version
```

Se for anterior à 3.10 ou não existir, instale pelo Homebrew (`brew install python`) ou pelo gerenciador da sua distribuição.

### 3. FFmpeg e Tesseract

```bash
# macOS
brew install ffmpeg tesseract

# Debian e Ubuntu
sudo apt update
sudo apt install ffmpeg tesseract-ocr tesseract-ocr-por
```

Confira:

```bash
ffmpeg -version
tesseract --list-langs
```

### 4. Bibliotecas Python

Em muitas distribuições é preferível usar um ambiente virtual, porque o sistema pode bloquear a instalação global:

```bash
python3 -m venv ~/.venvs/videle
source ~/.venvs/videle/bin/activate
python -m pip install --upgrade yt-dlp faster-whisper Pillow
```

Os scripts da skill usam o Python que você mesmo chamar. Se instalar em um ambiente virtual, ative-o antes de abrir o Claude Code, ou peça ao Claude para chamar o `python` desse ambiente.

### 5. Português no Tesseract (se faltar)

Se `tesseract --list-langs` não mostrar `por`, rode o instalador da skill, na pasta da skill. Ele grava os idiomas em `~/.local/share/videle/tessdata`, conferindo o SHA-256:

```bash
python3 instalacao/instalar_portugues_ocr.py
```

### 6. A skill

```bash
mkdir -p ~/.claude/skills
cp -r videle ~/.claude/skills/
```

Reinicie o Claude Code.

### 7. Navegador para EAD (só se precisar)

Instale o Node.js 20 ou superior e rode:

```bash
claude mcp add playwright --scope user -- npx -y @playwright/mcp@latest
claude mcp list
```

## Alternativa: Chrome DevTools MCP

O Playwright MCP é o recomendado. O Chrome DevTools MCP é uma opção para quem já o usa. Não instale os dois sem necessidade.

Pelo comando direto (macOS e Linux):

```bash
claude mcp add chrome-devtools --scope user -- npx -y chrome-devtools-mcp@latest --no-usage-statistics --no-performance-crux
```

No Windows, adapte com `cmd /c` se for preciso e confirme com `claude mcp list`:

```powershell
claude mcp add chrome-devtools --scope user -- cmd /c npx -y chrome-devtools-mcp@latest --no-usage-statistics --no-performance-crux
```

Ou, pelo plugin, dentro do Claude Code:

```text
/plugin marketplace add ChromeDevTools/chrome-devtools-mcp
/plugin install chrome-devtools-mcp@chrome-devtools-plugins
```

As duas opções de telemetria mostradas na seção Alternativa: Chrome DevTools MCP só valem para a instalação por comando. Pelo plugin, a documentação consultada não diz como passar essas opções. Se instalar o plugin, remova antes uma instalação direta anterior. Evite as opções `--autoConnect` e `--browserUrl` apontando para o seu navegador pessoal.

## Verificação

Na pasta da skill (`~/.claude/skills/videle`), rode:

```powershell
python scripts/verificar_ambiente.py
```

No macOS e no Linux, use `python3`. O resultado é um JSON. Como ler:

| Campo | Significado |
|---|---|
| `pronto` | `true` quando nada obrigatório falta |
| `faltando` | Lista do que é obrigatório e não foi encontrado |
| `opcional_ausente` | Tesseract ou idioma português, se faltarem |
| `ferramentas` | Caminho e versão do FFmpeg, FFprobe e Tesseract |
| `modulos` | Se yt-dlp, faster-whisper e Pillow estão instalados |
| `tesseract_idiomas` | Idiomas que o Tesseract vai usar |

O script não instala nada e não usa a internet.

## Primeira execução

Na primeira vez que uma transcrição local for necessária, o faster-whisper baixa o modelo `small` do Hugging Face (da ordem de centenas de megabytes). Isso pode levar alguns minutos e só acontece uma vez por modelo. Se você pediu uma sessão sem rede, avise o Claude.

## Problemas comuns

### `python` não funciona ou abre a Microsoft Store (Windows)

O Windows tem um atalho que abre a loja quando o Python não está instalado. Instale pelo site oficial com "Add python.exe to PATH". Em Configurações, Aplicativos, Configurações avançadas, Aliases de execução de aplicativo, desligue os atalhos do `python.exe`. Como alternativa, o `py` costuma funcionar: `py -m pip install ...`.

### `python` ou `python3` (macOS e Linux)

Nesses sistemas, o comando costuma ser `python3`. Em todos os exemplos deste guia, troque `python` por `python3`. Se a skill rodar com um Python diferente do que você usou no `pip`, os módulos "não existem". Para ver qual é qual, rode `python -c "import sys; print(sys.executable)"` e use `-m pip` com o mesmo comando.

### FFmpeg instalado, mas "não encontrado"

Depois do `winget install`, o PATH só é atualizado em terminais novos. Feche o PowerShell e o Claude Code e abra de novo. A skill também procura o FFmpeg na pasta de pacotes do winget (`%LOCALAPPDATA%\Microsoft\WinGet\Packages`), então ela costuma encontrá-lo mesmo antes disso. Se mesmo assim falhar, confira com `where.exe ffmpeg`.

### O Tesseract não aparece

A skill procura o Tesseract no PATH e nos locais comuns (`C:\Program Files\Tesseract-OCR`, `/opt/homebrew/bin`, `/usr/local/bin`, `/usr/bin`). Se você instalou em outro lugar, adicione a pasta ao PATH.

### Aviso sobre symlinks do Hugging Face (Windows)

O Hugging Face usa links simbólicos no cache do modelo. Sem o Modo de Desenvolvedor do Windows, ele cai para cópias de arquivo e pode ocupar um pouco mais de disco. Isso não impede o funcionamento. O script já silencia o aviso. Se quiser, ative o Modo de Desenvolvedor em Configurações, Sistema, Para desenvolvedores.

### Erro com PyAV (`av`)

O faster-whisper instala o PyAV, e versões novas dele podem quebrar o decodificador interno do faster-whisper. A skill evita o problema: ela decodifica o áudio com o FFmpeg e entrega o resultado já pronto ao Whisper. Se mesmo assim aparecer um erro mencionando `av`, instale uma versão mais antiga: `python -m pip install "av<16"`. Esse limite vem da auditoria do projeto video-transcript-skill, que o registra para o faster-whisper 1.2.1.

### O yt-dlp falha em um vídeo que abria antes

As plataformas mudam e o yt-dlp precisa acompanhar. Atualize:

```powershell
python -m pip install --upgrade yt-dlp
```

Desde 2025, o YouTube exige um ambiente JavaScript para liberar todos os formatos. Sem ele, o yt-dlp mostra um aviso ("No supported JavaScript runtime") e às vezes falha no download. A skill tenta de novo uma vez e registra o motivo em `erro_download`.

A solução é opcional e tem duas partes:

1. O resolvedor oficial do yt-dlp (`yt-dlp-ejs`), que vem na versão completa do pacote:

   ```powershell
   python -m pip install --upgrade "yt-dlp[default]"
   ```

2. Um ambiente JavaScript. O yt-dlp usa o [Deno](https://deno.com) por padrão. Se o Deno não estiver instalado e o Node.js estiver (ele já é necessário para os servidores MCP de navegador), a skill usa o Node automaticamente.

Essa combinação (yt-dlp-ejs com Node.js) foi testada com esta skill no Windows. A skill nunca usa a opção `--remote-components`, que baixaria código do GitHub durante a execução.

### Instalar o pacote deu "externally-managed-environment" (Linux e macOS)

Use um ambiente virtual, como mostrado na seção 4. Bibliotecas Python (macOS e Linux).

### `claude mcp list` mostra o servidor com falha

Confira `node --version` (precisa ser 20 ou superior). No Windows, use a forma com `cmd /c npx`. Se ainda falhar, rode `npx -y @playwright/mcp@latest` direto no terminal para ver a mensagem de erro.

### O OneDrive está guardando minha biblioteca

Veja "Como mudar a biblioteca" em [UTILIZACAO.md](UTILIZACAO.md).

## Desinstalar

- Apague a pasta `~/.claude/skills/videle/`.
- Remova o MCP de navegador: `claude mcp remove playwright`.
- Apague a pasta de idiomas do Tesseract (`%LOCALAPPDATA%\videle` no Windows, `~/.local/share/videle` no macOS e no Linux).
- Apague o cache do modelo do Hugging Face, se quiser liberar espaço.
- A biblioteca de documentos fica onde está. Apague-a se não precisar mais.
