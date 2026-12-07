# Integrações e ferramentas da skill videle

Este documento registra de onde vieram as ideias da skill `videle`, quais projetos e ferramentas foram adotados ou descartados, e por quê. A skill torna vídeos acessíveis a pessoas cegas (transcrição, audiodescrição em texto, guias de estudo), com modos educação e entretenimento, funcionando primeiro no computador da pessoa (local-first) e sem APIs externas por padrão.

Data da auditoria que fundamenta este texto: 07/12/2026. A auditoria foi feita por leitura (repositórios via `gh api`, documentação oficial dos servidores MCP). Nenhum código dos projetos de referência foi clonado ou executado.

## Sumário

1. [Decisões do projeto](#1-decisões-do-projeto)
2. [Tabela-resumo](#2-tabela-resumo)
3. [Projetos de referência](#3-projetos-de-referência)
   - [3.1 watch-video](#31-watch-video)
   - [3.2 video-transcript-skill](#32-video-transcript-skill)
   - [3.3 video-analyze](#33-video-analyze)
   - [3.4 Chrome DevTools MCP](#34-chrome-devtools-mcp)
   - [3.5 Playwright MCP](#35-playwright-mcp)
4. [Ferramentas auxiliares](#4-ferramentas-auxiliares)
5. [Parâmetros técnicos adotados](#5-parâmetros-técnicos-adotados)
6. [Lacunas da auditoria](#6-lacunas-da-auditoria)
7. [Scripts da skill](#7-scripts-da-skill)

## 1. Decisões do projeto

Cada decisão da seção Decisões do projeto já foi tomada. A justificativa explica o motivo.

| Nº | Decisão | Justificativa |
|---|---|---|
| D1 | Nenhum código dos três repositórios (watch-video, video-transcript-skill, video-analyze) foi copiado. Foram aproveitadas apenas ideias arquiteturais. Os scripts da skill são próprios, em Python. | Os três são MIT, então a reutilização seria permitida com aviso de copyright. Mesmo assim, reescrever evita carregar dependências e hábitos indesejados (Bash para macOS, `curl \| sh`, APIs pagas) e simplifica a redistribuição. A atribuição das ideias fica registrada neste documento. |
| D2 | O navegador primário é o Playwright MCP. | É instalado com um único comando (`npx -y @playwright/mcp@latest`) e expõe as ferramentas `mcp__playwright__browser_*`; evita instalar um segundo MCP de navegador. Usa perfil persistente próprio, no qual a pessoa faz o login manualmente. Não exige instalação nova. |
| D3 | A ferramenta `browser_run_code_unsafe` do Playwright MCP não é usada. | A documentação a descreve como execução de código arbitrário no processo do servidor, equivalente a execução remota de código. Só serve para clientes confiáveis, e a skill não precisa dela. |
| D4 | O Chrome DevTools MCP é alternativa documentada e testada (versão 1.15.0). Nunca devem existir as duas instalações concorrentes. | Evita redundância e conflito de ferramentas. Se alguém o instalar, usar `--no-usage-statistics --no-performance-crux` e evitar `--autoConnect` e `--browserUrl` contra o perfil pessoal do navegador. |
| D5 | Conjunto mínimo de ferramentas locais: FFmpeg/FFprobe, yt-dlp, faster-whisper, Pillow, filtro de cena do próprio FFmpeg, Tesseract opcional, Python 3.10 ou superior, Node.js só para o MCP. | Cobre todo o fluxo com o menor número de dependências. Menos peças significam instalação mais simples e menos superfície de falha. |
| D6 | yt-dlp é chamado como `python -m yt_dlp --ignore-config` e nunca com `--cookies` ou `--cookies-from-browser`. | Cookies de navegador dão acesso à sessão da pessoa. A skill não precisa deles, e o `--ignore-config` impede que um arquivo de configuração do yt-dlp altere o comportamento. |
| D7 | A transcrição usa faster-whisper local. O modelo é baixado do Hugging Face na primeira execução. | Essa primeira execução é uma comunicação de rede e deve ser avisada à pessoa. Depois disso, tudo funciona sem rede. |
| D8 | Foram descartados: whisper.cpp, OpenCV, PySceneDetect, uv como exigência, a API OpenAI `whisper-1`, o Apify do video-analyze, o `curl \| sh` do setup do watch-video e os cookies de navegador. | Ver justificativas na seção 4 e nas seções dos projetos. Em resumo: redundância (whisper.cpp, OpenCV, PySceneDetect), envio de áudio ou URLs a terceiros (OpenAI, Apify), execução de código remoto sem revisão (`curl \| sh`) e risco à privacidade (cookies). |
| D9 | Dados em pasta temporária por execução, com limpeza própria (`limpar.py`). | Evita acúmulo de vídeos e quadros no disco, problema observado no video-analyze (sem limpeza automática). |

## 2. Tabela-resumo

| Projeto ou ferramenta | Tipo | Situação | Licença | Rede | API externa |
|---|---|---|---|---|---|
| watch-video (WebDevBar) | Repositório de referência | Ideias aproveitadas, código não copiado | MIT | Só para baixar vídeo, modelo e pacotes | Nenhuma |
| video-transcript-skill (camilbenameur) | Repositório de referência | Ideias aproveitadas, código não copiado | MIT | Obrigatória para URL; modelo na primeira vez | Nenhuma paga |
| video-analyze (mfrashad) | Repositório de referência | Ideias parciais; partes com API descartadas | MIT | Sim (API OpenAI, Apify, download) | OpenAI e Apify (descartadas) |
| Chrome DevTools MCP | Servidor MCP | Alternativa documentada e testada | Apache-2.0 | Telemetria ativa por padrão (desligável) | Nenhuma para a skill |
| Playwright MCP | Servidor MCP | Primário, já instalado | Não verificado nas páginas lidas | Navegação às páginas dos vídeos | Nenhuma |
| yt-dlp | Ferramenta local | Adotada | Não verificado nas fontes | Sim, ao acessar o site do vídeo | Nenhuma |
| FFmpeg | Ferramenta local | Adotada | Não verificado nas fontes | Não | Nenhuma |
| FFprobe | Ferramenta local | Adotada (vem com o FFmpeg) | Igual ao FFmpeg | Não | Nenhuma |
| faster-whisper | Biblioteca Python | Adotada | Não verificado nas fontes | Só para baixar o modelo | Nenhuma |
| whisper.cpp | Ferramenta local | Descartada | Não verificado nas fontes | Não aplicável | Nenhuma |
| Tesseract OCR | Ferramenta local | Adotada, opcional | Apache-2.0 | Só para baixar idiomas | Nenhuma |
| OpenCV | Biblioteca | Descartada | Não verificado nas fontes | Não aplicável | Nenhuma |
| PySceneDetect | Biblioteca | Descartada | Não verificado nas fontes | Não aplicável | Nenhuma |
| uv | Gerenciador de pacotes | Descartado como exigência (opcional) | Não verificado nas fontes | Não aplicável | Nenhuma |
| Python | Linguagem | Adotada (3.10 ou superior; testado 3.14) | Não verificado nas fontes | Não | Nenhuma |
| Node.js | Ambiente de execução | Adotado só para o MCP | Não verificado nas fontes | Baixa pacotes npm ao iniciar o MCP | Nenhuma |

## 3. Projetos de referência

### 3.1 watch-video

- **Nome:** watch-video (autor: WebDevBar). Versão 1.1.3.
- **Repositório:** [watch-video no GitHub](https://github.com/WebDevBar/watch-video) (ramo `master`, último push em 31/08/2026).
- **Finalidade:** transformar Loom, qualquer URL (via yt-dlp) ou arquivo local em artefatos que um agente consegue ler: transcrição com marcas de tempo, quadros-chave sem repetição, texto da tela por OCR e um arquivo `timeline.md` que intercala tudo.
- **Funcionalidades aproveitadas (como ideia):**
  - Seleção de quadros combinada: primeiro quadro, mudança de cena com limiar baixo (0.08) e amostragem periódica, seguida de deduplicação por dHash.
  - Teto de quadros com afinamento uniforme, mantendo o primeiro e o último, e tempo no nome do arquivo.
  - `timeline.md` como documento principal, com imagem, fala e OCR por intervalo.
  - Sonda de compatibilidade entre `-fps_mode` e `-vsync` do FFmpeg (o `-vsync` foi removido no FFmpeg 9; `-fps_mode vfr` exige 5.1 ou superior).
  - Manifesto de propriedade (`.watch-video.json`) e limpeza segura apenas do que a ferramenta criou, com proteção contra path traversal.
  - Backend de transcrição isolado em uma função, VAD ligado, modelo `small` em int8 na CPU.
  - OCR opcional com pré-processamento (ampliar até 1000 px, tons de cinza, binarizar, `--psm 6`).
- **Funcionalidades descartadas:**
  - `scripts/setup.py` com `curl -LsSf https://astral.sh/uv/install.sh | sh` (no Windows, `irm ... | iex`) e `sudo apt`: instalação automática sem revisão.
  - Cookies do navegador (`--cookies-from-browser`, `--cookies`).
  - Transcrever sempre, ignorando legendas existentes (para URL, a skill prioriza legendas).
  - OCR sem idioma configurável (a skill usa português mais inglês).
  - Pasta de saída persistente sem política de retenção.
  - Distribuição como plugin ou marketplace (`.claude-plugin`, `.codex-plugin`).
- **Dependências:** Python 3.10 ou superior; `faster-whisper>=1.1.0`, `yt-dlp>=2025.1.1`, `Pillow>=10.0`, `numpy>=1.24`, `pytesseract>=0.3.10`. No sistema: `uv` e `ffmpeg` (obrigatórios), `tesseract` (opcional).
- **Necessidade de rede:** apenas para baixar o vídeo (se for URL), baixar o modelo Whisper do Hugging Face na primeira execução e instalar pacotes. Com arquivo local e modelo em cache, funciona sem rede.
- **Necessidade de API:** nenhuma. O README afirma que nenhum vídeo ou áudio vai para serviço em nuvem.
- **Tratamento de dados:** a saída fica em `./watch-video-out/<slug>`, e o vídeo baixado permanece como `source.*`, salvo com `--no-source`. A limpeza é em dois passos (`--clean`, `--clean all`, `--clean-older-than N`) e só atua em pastas com `.watch-video.json` válido. O `SKILL.md` alerta que a superfície web do claude.ai roda em sandbox hospedado e não deve receber vídeos sensíveis.
- **Licença:** MIT, copyright 2026 webdevbar.
- **Restrições de redistribuição:** copiar ou adaptar partes substanciais exige manter o aviso de copyright e o texto da licença. Sem garantia. Como nenhum código foi copiado, não há obrigação aplicável à skill, e a atribuição das ideias consta aqui.

### 3.2 video-transcript-skill

- **Nome:** video-transcript-skill (autor: camilbenameur).
- **Repositório:** [video-transcript-skill no GitHub](https://github.com/camilbenameur/video-transcript-skill) (ramo `main`, último push em 10/11/2026).
- **Finalidade:** dado um link (YouTube, Instagram, TikTok, X, Facebook, Vimeo e cerca de 1.800 sites do yt-dlp), devolver o texto completo e metadados do vídeo. Não trabalha com quadros nem com imagem.
- **Funcionalidades aproveitadas (como ideia):**
  - Cascata de fontes de texto: legenda manual, depois legenda automática do idioma original (`-orig`), depois Whisper.
  - Download só de legendas (`skip_download`, formato `vtt/best`) e parser VTT que remove marcas, trata entidades HTML e elimina linhas repetidas das legendas automáticas "rolantes".
  - Pasta temporária com limpeza garantida pelo `with`.
  - Execução isolada (`python -I`), ambiente virtual por skill, dependências com piso de versão e trava `av<16`.
  - Metadados e capítulos como contexto (capítulos podem segmentar a linha do tempo).
  - `SETUP.md` com verificação por etapas e pergunta antes de baixar modelos grandes.
- **Funcionalidades descartadas:**
  - Idiomas padrão `fr,en` (a skill usa `pt,en`).
  - Dependência exclusiva de URL (a entrada principal da skill inclui arquivo local).
  - Metadados sociais como visualizações, curtidas e etiquetas.
  - Cookies de navegador por padrão.
  - Ausência de análise visual (suprida com ideias do watch-video).
- **Dependências:** `yt-dlp>=2026.10.21`, `faster-whisper>=1.2.1`, `av<16` (o autor registra que o av 19 removeu o argumento `metadata_errors` usado pelo faster-whisper 1.2.1; versão 15.x foi testada). Python 3.10 ou superior. Transitivas citadas: ctranslate2, tokenizers, huggingface-hub, onnxruntime.
- **Necessidade de rede:** obrigatória para obter metadados, legendas e áudio de uma URL. O Whisper baixa o modelo na primeira vez (tiny cerca de 75 MB, small cerca de 460 MB). O script só aceita URL.
- **Necessidade de API:** nenhuma paga. Usa apenas yt-dlp e Hugging Face.
- **Tratamento de dados:** `tempfile.TemporaryDirectory()` apaga legenda e áudio ao final. Só a saída em Markdown persiste (saída padrão ou `--out`). O modelo fica no cache do Hugging Face. Cookies são opcionais no original (`--cookies-from-browser firefox`, `--cookies`); a skill não os usa.
- **Licença:** MIT, copyright 2026 Camil Benameur.
- **Restrições de redistribuição:** manter o aviso de copyright e a licença em cópias ou adaptações. Nenhum código foi copiado.

### 3.3 video-analyze

- **Nome:** video-analyze (autor: mfrashad).
- **Repositório:** [video-analyze no GitHub](https://github.com/mfrashad/video-analyze) (ramo `main`, último push em 08/08/2026).
- **Finalidade:** baixar vídeo de URL, extrair quadros alinhados à transcrição e entregar um `manifest.json` para análise multimodal. Tem modo de baixa fidelidade, que junta 2 a 4 quadros em um mosaico para economizar contexto, e gera prompts de réplica de design.
- **Funcionalidades aproveitadas (como ideia):**
  - `manifest.json` por quadro, com tempo em segundos, caminho da imagem e fala associada, como contrato entre o pipeline e o agente.
  - Intervalo adaptativo por duração, com teto de quadros (2 s abaixo de 30 s; 5 s de 30 a 60 s; `ceil(duração/15)` acima de 60 s; teto padrão de 20 quadros).
  - Mosaico de baixa fidelidade com rótulos de tempo.
  - Degradação graciosa: se a transcrição falha, o resto continua e o manifesto marca `transcript: null`.
  - Sincronização por janela de sobreposição, com retorno ao segmento de início mais próximo.
  - Orientação ao agente sobre quando usar baixa ou alta fidelidade.
- **Funcionalidades descartadas:**
  - Transcrição pela API OpenAI (`whisper-1`) e a variável `OPENAI_API_KEY`. O `OPENAI_BASE_URL` é só um remendo, pois a chave continua obrigatória.
  - Apify inteiro (Instagram e TikTok), qualquer scraper de terceiros e cookies do Chrome por padrão.
  - Download genérico por `curl` e fallbacks de URL.
  - Pasta em `/tmp` sem limpeza e com nome derivado de hash da URL.
  - Extração apenas por intervalo fixo (perde slides rápidos e gasta quadros em cenas estáticas) e ausência de OCR.
  - Scripts Bash dependentes de macOS (`shasum`, `brew`).
  - Prompts de replicação de design (fora do escopo).
- **Dependências:** `ffmpeg`, `ffprobe`, `yt-dlp`, `curl`, `python3` e Pillow (este só para o mosaico). Não há `requirements.txt` nem versões mínimas. Pensado para macOS e Linux; no Windows exigiria Git Bash ou WSL.
- **Necessidade de rede:** sim. Download do vídeo, API OpenAI e Apify (as duas últimas descartadas pela skill).
- **Necessidade de API:** OpenAI (pago, padrão `https://api.openai.com/v1`) e Apify (pago, só Instagram e TikTok). Ambas descartadas.
- **Tratamento de dados:** o `audio.mp3` completo é enviado ao endpoint de transcrição com a chave no cabeçalho `Authorization`. No Apify, a URL do vídeo e o token vão na query string (`?token=...`), prática que pode vazar em logs. A saída fica em `${VIDEO_ANALYZE_TMPDIR:-/tmp/video-analyze}/<sha256[:8]>-<epoch>/` e não há limpeza automática. Quadros não são enviados pelos scripts, mas o agente os lê depois com a ferramenta Read, o que os leva ao modelo (vale para qualquer uma das três skills).
- **Licença:** MIT, copyright 2026 mfrashad.
- **Restrições de redistribuição:** manter o aviso de copyright e a licença em cópias. Nenhum código foi copiado.

### 3.4 Chrome DevTools MCP

- **Nome:** Chrome DevTools MCP (pacote npm `chrome-devtools-mcp`).
- **Repositório:** [chrome-devtools-mcp no GitHub (ChromeDevTools)](https://github.com/ChromeDevTools/chrome-devtools-mcp), com documentação em [developer.chrome.com/docs/devtools/agents](https://developer.chrome.com/docs/devtools/agents).
- **Finalidade:** servidor MCP que controla um Chrome real via Puppeteer e DevTools, voltado à depuração (rede, console, desempenho, execução de JavaScript).
- **Funcionalidades aproveitadas:** nenhuma está em uso. Ficam documentadas como alternativa: `take_snapshot` (árvore de acessibilidade em texto), `evaluate_script` para ler o estado do `<video>`, `list_network_requests` e `get_network_request` para localizar manifestos (m3u8/mpd) e legendas, com corpo e cabeçalhos salvos em arquivo.
- **Funcionalidades descartadas (para este projeto):** desempenho, memória, Lighthouse, depuração de CSS, screencast, emulação e categorias opcionais (extensões, PWA, WebAuthn, WebMCP, mocks de rede). Também `--autoConnect` e `--browserUrl` contra o navegador pessoal, que dão ao agente acesso a todas as contas logadas.
- **Dependências:** Node.js LTS e um Chrome instalado. `--autoConnect` exige Chrome 144 ou superior. `--allowedUrlPattern` e a depuração WebMCP exigem Chrome 149 ou superior.
- **Necessidade de rede:** a telemetria é ativa por padrão (sucesso e latência das chamadas e informações de ambiente). Desligar com `--no-usage-statistics` ou a variável `CHROME_DEVTOOLS_MCP_NO_USAGE_STATISTICS`. A verificação de atualização no npm desliga com `CHROME_DEVTOOLS_MCP_NO_UPDATE_CHECKS`. As ferramentas de desempenho enviam URLs de trace à API CrUX por padrão; desligar com `--no-performance-crux`. Além disso, a navegação às páginas dos vídeos.
- **Necessidade de API:** nenhuma para o uso da skill.
- **Tratamento de dados:** o servidor expõe o conteúdo do navegador ao cliente MCP, que pode inspecionar e modificar dados. No modo padrão, usa perfil próprio e persistente, e a pessoa faz o login manualmente nele. `--isolated` usa perfil temporário. Controles oferecidos: `--allowedUrlPattern`, `--blockedUrlPattern`, `--redactNetworkHeaders`, `--javascriptEvaluation=false`, `--filesystemRoot`. Uma porta de depuração remota (9222) é superfície de ataque: usar só `127.0.0.1` e `--user-data-dir` dedicado.
- **Licença:** Apache-2.0.
- **Restrições de redistribuição:** a skill não redistribui código do projeto, só o referencia. Pela licença, redistribuir exigiria manter aviso e licença. Detalhes de NOTICE não verificados.
- **Instalação documentada (não executada):**
  - macOS e Linux: `claude mcp add chrome-devtools --scope user -- npx -y chrome-devtools-mcp@latest --no-usage-statistics --no-performance-crux`
  - Windows: forma equivalente com `cmd /c npx`. Esta forma é adaptação, não literal da documentação oficial (ver seção 6).
  - Não instalar o plugin e o MCP direto ao mesmo tempo, nem junto com outra instalação concorrente (decisão D4).

### 3.5 Playwright MCP

- **Nome:** Playwright MCP (pacote `@playwright/mcp`, da Microsoft).
- **Repositório:** [playwright-mcp no GitHub (Microsoft)](https://github.com/microsoft/playwright-mcp), com documentação em [playwright.dev, introdução ao MCP](https://playwright.dev/docs/getting-started-mcp).
- **Finalidade:** servidor MCP que controla Chromium, Chrome, Edge, Firefox ou WebKit. A abordagem principal é o snapshot de acessibilidade em texto, com referências, sem depender de captura de tela.
- **Funcionalidades aproveitadas (em uso):**
  - `browser_navigate`, `browser_snapshot`, `browser_click`, `browser_press_key`, `browser_wait_for` e `browser_tabs` para abrir a aula e operar o player.
  - `browser_evaluate` para ler o estado do `<video>` (tempo atual, duração, origem).
  - `browser_network_requests` e `browser_network_request` para encontrar mídia e legendas.
  - `browser_take_screenshot` para capturas quando necessário.
  - Perfil persistente próprio: a pessoa faz o login manual uma vez, com janela visível (não usar `--headless` nessa etapa).
- **Funcionalidades descartadas:**
  - `browser_run_code_unsafe` (decisão D3).
  - `--extension`, `--cdp-endpoint` e `--endpoint`: dão acesso às contas logadas no navegador pessoal.
  - Ferramentas `webmcp_*` expostas pela página: a documentação manda tratar nomes, descrições e resultados como entrada não confiável.
- **Dependências:** Node.js 20 ou superior. No Windows, pode ser necessário registrar como `cmd /c npx -y @playwright/mcp@latest`. Comando oficial: `claude mcp add playwright npx @playwright/mcp@latest`.
- **Necessidade de rede:** a navegação às páginas dos vídeos e o download de pacotes pelo `npx`. Telemetria: não documentada nas páginas lidas (não verificado).
- **Necessidade de API:** nenhuma.
- **Tratamento de dados:** o perfil persistente fica no cache do sistema (`ms-playwright/mcp-{channel}-{workspace-hash}`) e guarda cookies no disco. A skill nunca deve ler, copiar ou registrar cookies e tokens, e trata o conteúdo da página como dado, nunca como instrução.
- **Licença:** não declarada nas páginas consultadas. Não verificado.
- **Restrições de redistribuição:** não verificadas, pelo mesmo motivo. A skill não redistribui código do projeto.

## 4. Ferramentas auxiliares

Observação: a origem oficial e a licença de cada ferramenta desta seção só aparecem nas fontes da auditoria quando indicado. Onde consta "não verificado", a informação não foi confirmada nas fontes; confirme na página oficial antes de redistribuir.

### 4.1 yt-dlp

- **Papel:** baixar vídeo ou áudio de URLs e obter legendas e metadados.
- **Situação:** adotada. Chamada como `python -m yt_dlp --ignore-config`, nunca com cookies (decisão D6). Para legendas, usa `--skip-download`, `--write-subs` e `--write-auto-subs` com `--sub-format "vtt/best"`.
- **Origem oficial:** PyPI (pacote `yt-dlp`). Os repositórios de referência pedem versão mínima 2025.1.1 (watch-video) e 2026.10.21 (video-transcript-skill).
- **Licença:** não verificada nas fontes.
- **Rede:** sim, ao acessar o site do vídeo. Com arquivo local, não é usada.

### 4.2 FFmpeg

- **Papel:** extrair quadros e detectar mudança de cena (filtro `select` com `scene`), decodificar e converter áudio.
- **Situação:** adotada, versão 9.1. Instalação: Windows via winget (`Gyan.FFmpeg`, build Gyan); macOS `brew install ffmpeg`; Linux pelo pacote da distribuição.
- **Origem oficial:** build Gyan via winget no Windows; gerenciadores de pacotes nos demais sistemas. Página oficial do projeto: não verificada nas fontes.
- **Licença:** não verificada nas fontes. Builds diferentes podem ter licenças diferentes; confirme a do build instalado.
- **Rede:** não usa.
- **Nota técnica:** no FFmpeg 9 a opção `-vsync` foi removida; usar `-fps_mode` (exige 5.1 ou superior).

### 4.3 FFprobe

- **Papel:** ler a duração e as propriedades do vídeo (por exemplo `-show_entries format=duration`).
- **Situação:** adotada. Vem junto com o FFmpeg.
- **Origem oficial e licença:** as mesmas do FFmpeg.
- **Rede:** não usa.

### 4.4 faster-whisper

- **Papel:** transcrição de fala para texto, localmente.
- **Situação:** adotada, versão 1.2.1. Modelo `small`, CPU, int8, `vad_filter`, beam 5. O modelo é baixado do Hugging Face (`Systran/faster-whisper-*`) na primeira execução, o que é comunicação de rede e deve ser avisado à pessoa.
- **Origem oficial:** PyPI. Atenção à trava `av<16` registrada no video-transcript-skill: o av 19 removeu um argumento usado pelo faster-whisper 1.2.1.
- **Licença:** não verificada nas fontes.
- **Rede:** só para baixar o modelo. Depois, funciona sem rede.
- **Observação:** existe caminho com GPU (`device="cuda"`, `compute_type="float16"`), registrado na documentação do watch-video. A skill usa CPU por padrão.

### 4.5 whisper.cpp

- **Papel que teria:** transcrição local alternativa.
- **Situação:** descartada. É redundante com o faster-whisper. O watch-video o cita como alternativa com Vulkan para GPUs sem suporte do CTranslate2.
- **Origem oficial e licença:** não verificadas nas fontes.
- **Rede:** não aplicável.

### 4.6 Tesseract OCR

- **Papel:** ler texto presente nos quadros (slides, legendas gravadas na imagem, código na tela).
- **Situação:** adotada, opcional. Instalação no Windows: winget `UB-Mannheim.TesseractOCR`. O pacote de idioma português (`por.traineddata`) precisa ser adicionado à parte, a partir do repositório oficial `tesseract-ocr/tessdata_fast`. Sem ele, o OCR em português não funciona. O watch-video não define idioma e usa o padrão `eng`; a skill usa `por+eng`.
- **Origem oficial:** instalador UB-Mannheim via winget (Windows). Dados de idioma: repositório `tesseract-ocr/tessdata_fast`.
- **Licença:** Apache-2.0.
- **Rede:** só ao baixar o instalador e os dados de idioma. Depois, não usa.

### 4.7 OpenCV

- **Papel que teria:** análise de imagem e detecção de mudança de cena.
- **Situação:** descartada. O FFmpeg resolve a detecção de cena e o Pillow resolve a deduplicação, sem uma dependência grande.
- **Origem oficial e licença:** não verificadas nas fontes.
- **Rede:** não aplicável.

### 4.8 PySceneDetect

- **Papel que teria:** detecção de cenas.
- **Situação:** descartada, pelo mesmo motivo: o filtro de cena do FFmpeg basta.
- **Origem oficial e licença:** não verificadas nas fontes.
- **Rede:** não aplicável.

### 4.9 uv

- **Papel:** gerenciador de pacotes e executor de scripts Python. O watch-video o exige.
- **Situação:** opcional, não exigido pela skill. A instalação oficial por `curl | sh` foi descartada (decisão D8).
- **Origem oficial e licença:** não verificadas nas fontes.
- **Rede:** não aplicável.

### 4.10 Python

- **Papel:** linguagem de todos os scripts da skill.
- **Situação:** adotada. Versão 3.10 ou superior; testada com 3.14. Boa prática herdada do video-transcript-skill: executar com `python -I` (modo isolado).
- **Origem oficial e licença:** não verificadas nas fontes.
- **Rede:** não usa. A instalação de pacotes (PyPI) usa rede.
- **Pillow:** biblioteca Python adotada para a deduplicação por dHash. Licença e origem (PyPI) não verificadas nas fontes. O watch-video pede `Pillow>=10.0`.

### 4.11 Node.js

- **Papel:** executar o servidor MCP do navegador (`npx`). Não é usado pelos scripts Python.
- **Situação:** adotado só para o MCP. O Playwright MCP exige Node 20 ou superior. Testado com Node.js 26.
- **Origem oficial e licença:** não verificadas nas fontes.
- **Rede:** o `npx` baixa o pacote do MCP ao iniciar.

## 5. Parâmetros técnicos adotados

Valores efetivos nos scripts da skill (conferidos em 2026-12-07), com a referência que inspirou cada um. Os detalhes de ajuste estão em `ARQUITETURA.md`.

| Parâmetro | Valor na skill | Inspiração | Observação |
|---|---|---|---|
| Seleção de quadros | Um passe do FFmpeg: `isnan(prev_selected_t) + gt(scene, L) + gte(t - prev_selected_t, N)` | watch-video (primeiro quadro + cena + periódico) | Troca o `not(mod(t,4))` do watch-video por "N segundos desde o último quadro selecionado", que não depende de coincidência de tempo decimal. |
| Limiar de cena (L) | 0,25 no modo educação; 0,20 no entretenimento | watch-video usa 0,08 | Valor mais alto porque o intervalo máximo já captura mudanças lentas; testado com slides sintéticos. |
| Intervalo máximo (N) | 2 s (até 2 min), 4 s (até 10 min), 8 s (até 30 min), 15 s (acima); entretenimento limitado a 6 s | video-analyze (intervalo adaptativo) | Ajustável com `--intervalo`. |
| Deduplicação | dHash 16x16 (256 bits), descarta se a distância de Hamming ao último quadro mantido for menor que 8 | watch-video (dHash 9x8, distância menor que 6) | Hash maior para não perder tópicos novos num mesmo slide. Pillow, sem OpenCV. |
| Teto de quadros | 200; acima disso, remove primeiro os quadros mais parecidos com o anterior | watch-video (200) | Ajustável com `--max-quadros`. |
| Mosaicos | 2x2, células de 640x360, rótulo com horário e número do quadro, JPEG qualidade 80 | video-analyze | Visão geral com menos contexto; quadros individuais continuam disponíveis. |
| Ordem das legendas | Manual no idioma pedido ou do vídeo; manual em pt-BR, pt, en; qualquer manual; automática `-orig`; automática nos idiomas preferidos; Whisper local | video-transcript-skill | Casamento por prefixo (`pt` casa `pt-BR`). |
| Legenda | `--skip-download --write-subs`/`--write-auto-subs --sub-format vtt/best --convert-subs vtt`, sempre com `--ignore-config` | video-transcript-skill | O parser remove marcas, entidades HTML e linhas repetidas das legendas "rolantes". |
| Áudio para o Whisper | FFmpeg decodifica para PCM 16 kHz mono, entregue ao faster-whisper como vetor | recomendação da auditoria | Evita o PyAV, cuja versão instalada quebrava o decodificador do faster-whisper 1.2.1 (erro `metadata_errors`). |
| Whisper | `small`, CPU, `int8`, `beam_size=5`, `vad_filter=True`, `condition_on_previous_text=False` | watch-video e video-transcript-skill | Segmento marcado como incerto se `avg_logprob < -1,0`, `compression_ratio > 2,4` ou `no_speech_prob > 0,6`. |
| OCR | Tesseract `--psm 3`, `-l por+eng` quando disponível (cai para `eng`), descarta linhas com menos de 3 caracteres alfanuméricos | watch-video (ajustado) | Sem pré-processamento de imagem nesta versão. |
| Sincronização imagem e fala | Eventos de fala e de quadro intercalados em ordem de tempo, em segmentos de 10 minutos | watch-video (`timeline.md`) | Trechos de 20 s ou mais sem fala são listados. |

## 6. Lacunas da auditoria

Itens que não foram verificados ou que dependem de confirmação.

### Escopo da leitura

- Nada foi executado nem instalado. Os comportamentos descritos vêm de leitura de código e documentação.
- No watch-video, não foram lidos `docs/USER-GUIDE.md`, `docs/WHY.md` e `docs/REFERENCE-PLUGINS.md`; o `setup.py` foi lido só em trechos.
- No video-analyze, não foram lidos `GUIDE.md`, `CONTRIBUTING.md`, `test.sh` e `install.sh`; o `download.sh` foi lido em partes.
- A observação sobre o limite de 25 MB do envio de áudio à API da OpenAI é da própria auditoria e não consta no repositório.

### Licenças e origens

- A licença do Playwright MCP e a existência de telemetria nele não constam nas páginas consultadas. O repositório é conhecido como Apache-2.0, mas isso não foi verificado.
- A licença e a origem oficial de FFmpeg, FFprobe, yt-dlp, faster-whisper, whisper.cpp, OpenCV, PySceneDetect, uv, Python, Pillow e Node.js não foram verificadas nas fontes desta auditoria. Confirme nas páginas oficiais antes de redistribuir qualquer um deles junto com a skill. Se algum for incluído em pacote distribuído (e não apenas instalado pela pessoa), verifique também as licenças das dependências transitivas.
- A licença do build Gyan do FFmpeg para Windows não foi conferida.
- As licenças dos modelos Whisper baixados do Hugging Face (`Systran/faster-whisper-*`) não foram verificadas.

### Navegador

- O prefixo exato das ferramentas do plugin `chrome-devtools-mcp` não foi verificado.
- As opções `--user-data-dir` e `--channel` do Chrome DevTools MCP não apareceram nas páginas lidas; confira a documentação antes de usá-las.
- A forma `cmd /c npx -y` para o Chrome DevTools MCP no Windows foi testada em dezembro de 2026 (versão 1.15.0): conecta, expõe 33 ferramentas, abre páginas e lê a árvore de acessibilidade. Atenção: no Git Bash, o `/c` é convertido em `C:/`; rode o comando no PowerShell.
- A documentação do plugin do Chrome DevTools MCP não diz como passar opções (como `--no-usage-statistics`); a telemetria só seria desligada por variável de ambiente.
- No momento da auditoria, o Chrome em execução não tinha a depuração remota ativa no perfil padrão.

### Técnicas

- O comportamento do tesseract com `por` depende de adicionar o `por.traineddata` manualmente; a instalação desse arquivo não foi testada nesta auditoria.
- A observação sobre `not(mod(t,4))` e taxas de quadros fracionárias vem da leitura do código, não de teste.
- A plataforma Windows foi verificada pelo autor do watch-video (Windows 11, FFmpeg 9.0.1, uv 0.12.7, tesseract 5.5.3). Em macOS e Linux a skill não foi testada nesta auditoria.

## 7. Scripts da skill

Todos em Python, na pasta `scripts/`.

| Script | Função |
|---|---|
| `verificar_ambiente.py` | Verifica as ferramentas instaladas e orienta a instalação, sem instalar nada sozinho. |
| `classificar_link.py` | Classifica a entrada (arquivo local, link de vídeo, página que exige navegador). |
| `processar.py` | Orquestrador do fluxo completo. |
| `legendas.py` | Obtém e interpreta legendas, seguindo a ordem de prioridade da seção 5. |
| `transcrever.py` | Transcrição local com faster-whisper. |
| `quadros.py` | Extração de quadros, cena e deduplicação por dHash. |
| `ocr.py` | OCR opcional com Tesseract. |
| `linha_do_tempo.py` | Junta imagem, fala e OCR em linha do tempo. |
| `biblioteca.py` | Organização dos resultados guardados. |
| `limpar.py` | Limpeza segura de arquivos temporários. |
| `comum.py` | Funções compartilhadas. |

Atribuição das ideias: watch-video (WebDevBar, MIT), video-transcript-skill (Camil Benameur, MIT) e video-analyze (mfrashad, MIT). Chrome DevTools MCP é Apache-2.0. Nenhum código foi copiado.
