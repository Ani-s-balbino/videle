# Videlê — Personal Audiovisual Accessibility Skill

Assistive video understanding, transcription, audio description and learning workflows for Claude Code.

**Videlê** junta vídeo e ler: a skill lê e interpreta o audiovisual e transforma o conteúdo em informação acessível, organizada e consultável. Pronuncia-se "vi-de-lê". No Claude Code, o nome técnico é `videle`, sem acento, e o comando é `/videle`.

- Versão: 1.1.0
- Distribuição: código aberto (licença MIT), instalação voluntária
- Execução: local-first (veja a seção Local-first não é offline)
- Idioma da skill e dos documentos: português do Brasil

Uma skill do Claude Code que "assiste" a vídeos por uma pessoa cega ou com deficiência visual. Ela produz a transcrição revisada, a audiodescrição, um guia de estudo (ou de compreensão do conteúdo) e uma linha do tempo, tudo em Markdown que leitores de tela leem bem.

## O problema

Muitos vídeos carregam informação que só está na imagem: o slide com a fórmula, o código na tela, o gráfico, a expressão de um personagem, a piada visual. Legenda automática e transcrição cobrem a fala, mas não o que é mostrado. Quem não enxerga a tela perde essa parte, e em uma aula isso pode ser a parte principal.

Esta skill junta as duas coisas. Ela pega a fala e as imagens do vídeo, e o Claude escreve o que foi dito e o que apareceu, com horários, para que a pessoa possa estudar ou acompanhar a história sem ver a tela.

## Para quem é

- Pessoas cegas e pessoas com baixa visão que estudam ou se divertem com vídeos.
- Estudantes e pesquisadores que precisam de transcrições, descrições e guias de estudo de aulas e palestras.
- Qualquer pessoa que queira compreender melhor um conteúdo audiovisual.
- Familiares, professores e colegas que preparam material acessível.
- Quem já usa o Claude Code e quer instalar a skill no próprio computador.

A instalação pede alguns comandos no terminal. Este guia explica cada passo, mas é útil ter ajuda na primeira vez.

## Como funciona

Em linguagem simples, o caminho de um vídeo é este:

1. A skill olha o endereço. Se for um serviço de streaming comercial (Netflix e similares), ela recusa e para.
2. Busca o texto da fala. Primeiro procura a legenda oficial do vídeo, depois a legenda automática da plataforma. Se não houver nenhuma, transcreve o áudio no próprio computador com o faster-whisper.
3. Baixa o vídeo só se precisar, e extrai quadros-chave: um quadro a cada mudança de cena e outros em intervalos regulares, descartando os repetidos.
4. Se o Tesseract estiver instalado, lê o texto que aparece nos quadros (OCR).
5. Monta uma linha do tempo que junta fala, quadros e texto lido, dividida em segmentos de cerca de 10 minutos.
6. O Claude lê esse material, olha as imagens e escreve os documentos finais.
7. A skill grava os documentos na sua Biblioteca Audiovisual e apaga os arquivos temporários.

Os scripts cuidam do trabalho repetitivo. O que exige julgamento (revisar a fala, descrever imagens, explicar o conteúdo) é feito pelo Claude.

## Os dois modos

| Modo | Para quê | Documentos |
|---|---|---|
| Educação | Aulas, cursos, palestras, tutoriais, vídeos técnicos, ambientes EAD | Índice, transcrição revisada, audiodescrição, guia de estudo e linha do tempo (sempre os cinco) |
| Entretenimento | Desenhos, curtas, esquetes, videoclipes, vídeos de criadores e de redes sociais públicos | Índice, transcrição e audiodescrição (quando há fala); compreensão do conteúdo e linha do tempo quando o vídeo é mais longo ou complexo |

O Claude escolhe o modo pelo seu pedido e pelo link. Se ficar em dúvida, ele pergunta.

## O que a skill produz

Para cada vídeo, uma pasta na biblioteca com arquivos como estes:

| Arquivo | Conteúdo |
|---|---|
| `00-indice.md` | Resumo do material, método de transcrição, cobertura e avisos |
| `01-transcricao-revisada.md` | Fala limpa, com horários e incertezas marcadas |
| `02-audiodescricao.md` | O que aparece na tela, com horário e relação com a fala |
| `03-guia-de-estudo.md` (educação) ou `03-compreensao-do-conteudo.md` (entretenimento) | Conceitos, definições, procedimentos, ou personagens e cenas |
| `04-linha-do-tempo.md` | Tabela com horário, fala resumida e o que aparece |
| `fontes/` | Transcrição bruta e legenda original, quando existirem |

A biblioteca fica em `Documentos/Biblioteca-Audiovisual`, fora da pasta da skill. O vídeo completo não é guardado, a menos que você peça.

## Plataformas contempladas

- Vídeos públicos de YouTube, Vimeo, Loom, Instagram, TikTok, Facebook, X, Dailymotion, Twitch, Reddit, Internet Archive, TED e outros que o yt-dlp consiga abrir sem login.
- Arquivos de vídeo ou áudio no seu computador.
- Ambientes EAD que exigem login (modo educação), usando um navegador controlado pelo Claude em que você mesmo digita a senha. Veja [references/NAVEGADOR-AUTENTICADO.md](references/NAVEGADOR-AUTENTICADO.md).

Instagram e TikTok às vezes pedem login. Nesse caso a skill não insiste, informa a limitação e para. Veja [docs/LIMITACOES.md](docs/LIMITACOES.md).

## Fora do escopo

- Streaming comercial: Netflix, Prime Video, Disney+, Star+, Max, HBO Max, Paramount+, Globoplay, Telecine, Apple TV, Crunchyroll, MUBI, Looke, Claro TV+, DIRECTV GO, Hulu, Peacock e Google Play Filmes. A skill reconhece esses endereços e recusa. Não tenta contornar login, player ou proteção de cópia.
- Buscar um filme ou série pelo título. A skill precisa do link direto ou do arquivo.
- Transmissões ao vivo em andamento. Use a gravação depois.
- Editar vídeo ou gerar legendas para publicação.
- Usar cookies, sessões ou senhas para acessar vídeos em modo entretenimento.

## Requisitos

| Item | Obrigatório | Para quê |
|---|---|---|
| Claude Code | Sim | Executa a skill |
| Python 3.10 ou superior | Sim | Roda os scripts (testado com 3.14) |
| FFmpeg e FFprobe | Sim | Áudio e quadros |
| yt-dlp | Sim, para links | Metadados, legendas e download |
| faster-whisper | Sim, quando não há legenda | Transcrição local |
| Pillow | Sim | Descarta quadros repetidos e monta mosaicos |
| Tesseract OCR e idioma português | Opcional | Ler texto dos slides automaticamente |
| Node.js 20 ou superior e um MCP de navegador | Só para EAD com login | Abrir a aula autenticada |

Ambiente em que a skill foi testada: Windows 11, Python 3.14, FFmpeg 9.1, yt-dlp 2026.12.06, faster-whisper 1.2.1 e Tesseract 5.4. Em macOS e Linux os scripts foram escritos para funcionar, mas não foram testados.

## Instalação passo a passo

Este é o resumo. A versão detalhada, com verificação de cada etapa, está em [docs/INSTALACAO.md](docs/INSTALACAO.md).

### Windows (PowerShell)

1. Instale o Claude Code seguindo as instruções oficiais da Anthropic e entre uma vez para fazer login.
2. Instale o Python 3.10 ou superior pelo [site oficial do Python](https://www.python.org/downloads/). Marque a opção "Add python.exe to PATH".
3. Instale o FFmpeg e o Tesseract (opcional) com o winget:

```powershell
winget install --id Gyan.FFmpeg -e
winget install --id UB-Mannheim.TesseractOCR -e
```

4. Feche e abra o PowerShell. Instale as bibliotecas Python:

```powershell
python -m pip install --upgrade yt-dlp faster-whisper Pillow
```

5. Opcional, para o OCR em português: rode `python instalacao\instalar_portugues_ocr.py` na pasta da skill. Ele baixa o idioma do repositório oficial do Tesseract, confere o SHA-256 e grava em `%LOCALAPPDATA%\videle\tessdata`.
6. Baixe a skill para `%USERPROFILE%\.claude\skills\videle\` (por exemplo, com `git clone https://github.com/ani-s-balbino/videle "%USERPROFILE%\.claude\skills\videle"`) e reinicie o Claude Code.

### macOS e Linux

1. Instale o Claude Code seguindo as instruções oficiais.
2. Instale Python 3.10 ou superior (no macOS, `brew install python`; no Linux, pelo gerenciador da distribuição).
3. Instale FFmpeg e Tesseract:

```bash
# macOS
brew install ffmpeg tesseract
# Debian e Ubuntu
sudo apt install ffmpeg tesseract-ocr tesseract-ocr-por
```

4. Instale as bibliotecas Python:

```bash
python3 -m pip install --upgrade yt-dlp faster-whisper Pillow
```

5. Se o Tesseract não tiver o português, rode `python3 instalacao/instalar_portugues_ocr.py` na pasta da skill.
6. Copie a pasta para `~/.claude/skills/videle/` e reinicie o Claude Code:

```bash
mkdir -p ~/.claude/skills
cp -r videle ~/.claude/skills/
```

### Navegador para EAD com login (só se precisar)

Se você nunca vai usar a skill com aulas que exigem login, pule esta parte. O navegador recomendado é o Playwright MCP:

```bash
claude mcp add playwright --scope user -- npx -y @playwright/mcp@latest
```

No Windows, se o comando da seção Navegador para EAD com login (só se precisar) não funcionar, use `cmd /c npx`:

```powershell
claude mcp add playwright --scope user -- cmd /c npx -y @playwright/mcp@latest
```

O Chrome DevTools MCP é uma alternativa opcional. Não instale os dois sem necessidade. Os comandos dele estão em [docs/INSTALACAO.md](docs/INSTALACAO.md).

## Verificação

Na pasta da skill, rode:

```powershell
python scripts/verificar_ambiente.py
```

No macOS e no Linux, use `python3`. O resultado é um JSON. O campo `pronto` deve ser `true`. O campo `faltando` lista o que precisa ser instalado, e `opcional_ausente` lista o que é dispensável (Tesseract e o idioma português).

## Como usar

### Ativação explícita

Digite o comando seguido do link ou do arquivo:

```text
/videle https://www.youtube.com/watch?v=EXEMPLO
```

### Por linguagem natural

Basta pedir. O Claude reconhece o pedido pela descrição da skill. Exemplos de educação:

- "Assista a esta aula e faça o guia de estudo: `https://www.youtube.com/watch?v=EXEMPLO`"
- "Transcreva esta palestra e descreva os slides."
- "Estou na disciplina de Cálculo. Explique o que o professor escreve no quadro neste vídeo."

Exemplos de entretenimento:

- "Assista a este vídeo e produza a transcrição e a audiodescrição."
- "Audiodescreva este desenho animado e explique as piadas visuais."
- "O que acontece neste curta? Descreva as cenas na ordem."
- "Veja este vídeo de um criador de conteúdo e me diga o que aparece na tela."

Mais exemplos e opções em [docs/UTILIZACAO.md](docs/UTILIZACAO.md).

## Desativação

Há dois níveis.

1. Desligar só a invocação automática. Em `SKILL.md`, no cabeçalho (frontmatter), acrescente a linha do bloco YAML da seção Desativação. O Claude deixa de usar a skill por conta própria, mas `/videle` continua funcionando.

```yaml
disable-model-invocation: true
```

2. Remover a skill. Apague a pasta `~/.claude/skills/videle/` e reinicie o Claude Code. Os documentos já gerados ficam na biblioteca, que é outra pasta.

Se a skill for distribuída como plugin no futuro, haverá também a opção de desativar o plugin pelo gerenciador do Claude Code. Isso ainda não existe.

Para remover o navegador MCP: `claude mcp remove playwright`.

## Recomendação de uso local

- Use no seu próprio computador, com o Claude Code instalado nele.
- **Para aulas com login, use um perfil de navegador separado, só para isso.** Um agente conectado a uma sessão existente do navegador pode herdar as contas e os cookies dessa sessão; a documentação do Chrome DevTools MCP alerta para isso, e o Playwright também tem modos que reutilizam sessões autenticadas. Por isso a skill usa, por padrão, o navegador próprio do Playwright MCP, com perfil separado. Não conecte o Claude ao Chrome do dia a dia, com e-mail, banco e redes sociais abertos. Se usar o Chrome, crie um perfil novo só para estudo.
- Não use a skill em ambientes hospedados ou compartilhados (computadores de laboratório, máquinas virtuais de terceiros, serviços de terminal na nuvem).
- Não envie aulas privadas ao Claude.ai pela web. A skill foi pensada para rodar no computador da pessoa.

### Local-first não é offline

A skill processa vídeos, áudio e quadros no seu computador. Mas ela não é offline:

- O yt-dlp se conecta à plataforma de origem para baixar o vídeo e a legenda.
- Na primeira transcrição local, o faster-whisper baixa o modelo do Hugging Face.
- O texto, o OCR e as imagens que o Claude lê vão ao provedor do modelo (Anthropic), conforme a sua conta.

O que "local" garante: os arquivos de vídeo e áudio, a transcrição local, o OCR e a biblioteca ficam no seu computador. O que "local" não garante: o que o Claude lê para escrever os documentos sai do computador e vai ao provedor do modelo. Executar o Claude Code localmente não significa que o conteúdo enviado ao modelo permanece só no seu dispositivo.

Detalhes em [PRIVACY.md](PRIVACY.md).

## Material público e material privado

Regra permanente do projeto: o que é distribuído e o que é seu ficam em lugares diferentes.

| Onde | O que contém | Quem tem acesso |
|---|---|---|
| Repositório público (GitHub) | SKILL.md, README.md, SECURITY.md, PRIVACY.md, LICENSE, references/, scripts/, assets/modelos/, docs/, evals/ (só dados sintéticos) | Qualquer pessoa |
| Seu computador | A cópia instalada em `~/.claude/skills/videle/`, a Biblioteca-Audiovisual/, transcrições, audiodescrições, materiais acadêmicos e arquivos temporários | Só você (e os serviços que você usar, conforme a seção Local-first não é offline) |

A skill nunca grava resultados na pasta da skill nem no repositório; o script da biblioteca recusa pastas dentro de um repositório git. Antes de publicar uma alteração, quem mantém o projeto roda `python evals/ferramentas/verificar_publicacao.py`, que procura mídia, transcrições reais, segredos, e-mails e caminhos pessoais.

## Três camadas de responsabilidade

| Camada | Quem precisa avaliar |
|---|---|
| Código e dependências da skill | Quem mantém o projeto e quem instala |
| Acesso ao navegador, contas e plataformas | Quem usa |
| Dados enviados ao modelo e a serviços externos | Quem usa, considerando os termos de cada provedor |

Instalar a skill não transfere a ninguém a responsabilidade pela segurança dos seus dados. A skill foi feita para reduzir riscos (sem cookies, sem senhas, sem APIs externas por padrão, mídia apagada ao final), mas cada camada depende de escolhas de quem a usa.

## Segurança, privacidade e responsabilidade de uso

Leia esta seção antes de instalar.

- **Uso pessoal e comunitário.** Este é um software de uso pessoal e comunitário, feito para ajudar pessoas a acessar vídeos. Não é um serviço comercial.
- **Instalação voluntária.** Você instala por vontade própria, no seu computador.
- **Revise o código.** Antes de instalar e executar, revise o código. Os scripts estão em `scripts/`, são curtos e estão em português. Se não souber ler código, peça a alguém de confiança ou ao próprio Claude que explique o que cada script faz.
- **Avalie os riscos do navegador autenticado.** Conectar o Claude a um navegador onde sua conta está conectada dá a ele acesso ao que a sua conta enxerga. Pese esse risco antes de usar o fluxo de EAD.
- **Proteja arquivos e credenciais.** Não grave senhas, tokens ou cookies em arquivos da skill, do repositório ou da biblioteca. Proteja sua pasta de usuário, o perfil do navegador e a biblioteca.
- **Ambiente de terceiros.** O desenvolvedor não controla o seu ambiente, os serviços de terceiros nem as políticas dos provedores (plataformas de vídeo, Anthropic, Hugging Face, Microsoft, Google e outros). Elas podem mudar.
- **Dados.** O desenvolvedor não recebe nem administra os seus dados. A skill não tem servidor, banco de dados remoto nem envio automático.
- **Conheça os serviços envolvidos.** Veja quais serviços entram em cada etapa em [PRIVACY.md](PRIVACY.md) e confira os termos de cada um.
- **Direitos de acesso e uso.** Verifique se você tem direito de acessar e de usar cada material, inclusive de baixá-lo, transcrevê-lo e guardar cópias. Respeite licenças, termos das plataformas e direitos autorais.
- **Erros de IA.** Transcrições, descrições e explicações geradas por IA podem ter erros, omissões e interpretações equivocadas. Confira o que for importante, principalmente números, fórmulas, nomes e instruções.
- **Sem garantias.** O software é fornecido "como está" (as is), sem garantia de funcionamento ininterrupto, de precisão absoluta nem de adequação a uma finalidade específica.
- **Responsabilidade de uso.** O uso é por conta e responsabilidade da pessoa usuária, respeitada a legislação aplicável.
- **Natureza deste aviso.** Este aviso é informativo. Ele estabelece as condições de uso, mas não afasta obrigações legais aplicáveis, nem as de quem usa nem as de quem mantém o projeto. Antes da publicação, recomenda-se revisão jurídica dos termos de uso e da licença.

Veja também [SECURITY.md](SECURITY.md) e [PRIVACY.md](PRIVACY.md).

## Resolução de problemas

| Sintoma | O que fazer |
|---|---|
| `python` não é reconhecido | Reinstale o Python marcando "Add to PATH", ou use `py` no Windows e `python3` no macOS e Linux |
| `FFmpeg não encontrado` logo depois de instalar com winget | Feche e abra o terminal. Se persistir, veja [docs/INSTALACAO.md](docs/INSTALACAO.md) |
| `verificar_ambiente.py` mostra algo em `faltando` | Instale o item indicado e rode de novo |
| Código de saída 3 | O endereço é de streaming comercial. A skill não processa |
| Código de saída 4 | O vídeo não abre sem login. No modo educação, use o fluxo de navegador. No entretenimento, a skill para |
| Primeira transcrição muito demorada | O modelo está sendo baixado e a transcrição roda na CPU. Veja [docs/LIMITACOES.md](docs/LIMITACOES.md) |
| OCR com acentos errados | O Tesseract está sem português. Instale `por.traineddata` |
| Aviso de biblioteca na nuvem | A pasta Documentos está no OneDrive. Defina `VIDELE_BIBLIOTECA` para outra pasta |
| A skill não aparece | Confira se a pasta está em `~/.claude/skills/videle/` e reinicie o Claude Code |

## Estrutura do repositório

```text
videle/
  README.md                 este guia
  SECURITY.md               segurança e relato de vulnerabilidades
  PRIVACY.md                dados, serviços e armazenamento
  CHANGELOG.md              histórico de versões
  LICENSE                   licença MIT
  requirements.txt          dependências Python com versões testadas
  instalacao/               instalador opcional do português para o OCR
  SKILL.md                  instruções que o Claude segue
  scripts/                  scripts em Python (processamento local)
  references/               manuais lidos pelo Claude e documentos técnicos
  assets/modelos/           modelos dos documentos gerados
  docs/                     instalação, utilização e limitações
  evals/evals.json          casos de avaliação da skill
  evals/testes/             testes automáticos de segurança e integridade
  evals/ferramentas/        gerador de vídeos sintéticos e verificador de publicação
```

## Créditos e inspirações

As ideias de arquitetura vieram da leitura de três projetos abertos, todos com licença MIT. Nenhum código foi copiado: os scripts desta skill são próprios.

- [watch-video](https://github.com/WebDevBar/watch-video), de WebDevBar: seleção de quadros por cena e intervalo, deduplicação, linha do tempo.
- [video-transcript-skill](https://github.com/camilbenameur/video-transcript-skill), de Camil Benameur: cascata de legendas antes do Whisper.
- [video-analyze](https://github.com/mfrashad/video-analyze), de mfrashad: mosaicos de quadros e intervalo adaptativo.

A auditoria completa está em [references/INTEGRACOES-E-FERRAMENTAS.md](references/INTEGRACOES-E-FERRAMENTAS.md). A fundamentação da audiodescrição está em [references/REFERENCIAS-AUDIODESCRICAO.md](references/REFERENCIAS-AUDIODESCRICAO.md).

## Licença

Licença MIT. O texto completo está no arquivo [LICENSE](LICENSE). A licença cobre o código e a documentação deste repositório; ela não dá direitos sobre os vídeos que você processa, que continuam sujeitos aos direitos autorais e aos termos de cada plataforma.

## Repositório

O código está no [repositório videle no GitHub](https://github.com/ani-s-balbino/videle). Problemas e sugestões podem ser enviados pela aba de issues do repositório. Falhas de segurança seguem as instruções do [SECURITY.md](SECURITY.md).
