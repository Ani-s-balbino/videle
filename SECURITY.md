# Política de segurança

Este documento explica o que a skill `videle` faz do ponto de vista de segurança, que cuidados você deve ter e como relatar uma vulnerabilidade. Para dados pessoais e serviços de terceiros, veja [PRIVACY.md](PRIVACY.md).

## Escopo

Esta política cobre o conteúdo deste repositório: `SKILL.md`, os scripts em `scripts/`, os textos em `references/` e `docs/` e os modelos em `assets/`.

Ela não cobre:

- O Claude Code, o Claude e os serviços da Anthropic.
- O yt-dlp, o FFmpeg, o faster-whisper, o Tesseract, o Pillow, o Node.js e os servidores MCP de navegador (Playwright MCP, Chrome DevTools MCP). Falhas nesses projetos devem ser relatadas aos respectivos mantenedores.
- As plataformas de vídeo e de ensino que você acessa.
- O seu computador, a sua conta e a sua rede.

## Software de uso pessoal e comunitário

A skill é um software de uso pessoal e comunitário, fornecido "como está", sem garantia. O desenvolvedor não opera servidor, não recebe seus dados e não controla o ambiente em que você a instala. A segurança do conjunto depende também de como você configura a sua máquina.

## Dados que podem ser processados

Dependendo do uso, a skill pode tocar nos seguintes dados:

- Links de vídeos e metadados (título, canal, descrição, legendas disponíveis).
- Vídeos e áudios baixados ou arquivos que você indicar.
- Transcrições, quadros-chave, texto lido por OCR e documentos gerados.
- No fluxo de EAD, páginas de cursos, nomes de disciplinas, capturas de tela e o conteúdo exibido na sua conta.
- Credenciais e sessão de login: a skill não os lê, não os pede e não os grava. Mas o navegador controlado guarda a sessão no próprio perfil (veja a seção Cuidados com autenticação).

Tudo o que o Claude lê (transcrições, OCR, imagens, páginas) passa para o provedor do modelo, conforme a sua conta. Isso está descrito em [PRIVACY.md](PRIVACY.md).

## Cuidados com autenticação

- Faça o login pessoalmente, digitando a senha na janela do navegador. Nunca escreva senha, código de verificação ou token no chat.
- A skill não resolve CAPTCHA e não usa cookies, `--cookies`, `--cookies-from-browser`, usuário ou senha com o yt-dlp. O comando do yt-dlp usa `--ignore-config` para que uma configuração global não adicione nada disso sem aviso.
- Use um perfil de navegador dedicado. O Playwright MCP faz isso por padrão: ele guarda a sessão em um perfil próprio, separado do seu Chrome pessoal.
- Não conecte o Claude ao navegador do dia a dia. Opções como `--extension`, `--cdp-endpoint`, `--autoConnect` e `--browserUrl` dão acesso a todas as contas abertas nesse navegador. Evite-as.
- Não use a ferramenta `browser_run_code_unsafe` do Playwright MCP. Ela executa código arbitrário no processo do servidor.
- Se uma página pedir que o Claude faça algo que você não pediu (enviar dados, baixar um arquivo, abrir outro endereço), isso deve ser tratado como conteúdo suspeito. Veja [references/SEGURANCA-E-PRIVACIDADE.md](references/SEGURANCA-E-PRIVACIDADE.md) e [references/NAVEGADOR-AUTENTICADO.md](references/NAVEGADOR-AUTENTICADO.md).
- Ao terminar, saia da conta na plataforma e feche o navegador controlado. O perfil persistente mantém o login até você apagá-lo.

## Proteção de credenciais

- Não coloque senhas, tokens, chaves de API ou cookies em arquivos da skill, do repositório ou da biblioteca.
- Não inclua transcrições de aulas privadas, nomes de alunos, matrículas ou capturas de tela de contas no repositório, em issues, em pull requests ou em mensagens públicas.
- Se você usar controle de versão (Git) na pasta da skill, confira o que está sendo enviado antes de publicar. O script `biblioteca.py` recusa criar a biblioteca dentro da pasta da skill ou de um repositório Git, justamente para evitar isso.
- Se uma credencial vazar, troque a senha na plataforma e encerre as sessões ativas.

## Dependências

A skill depende de ferramentas de terceiros. Elas foram avaliadas na auditoria registrada em [references/INTEGRACOES-E-FERRAMENTAS.md](references/INTEGRACOES-E-FERRAMENTAS.md), com estas regras:

- Instale só de fontes oficiais: PyPI para yt-dlp, faster-whisper e Pillow; winget, Homebrew ou o gerenciador da sua distribuição para FFmpeg e Tesseract; o site oficial do Python; o npm para os MCP.
- A skill não usa instaladores opacos (nada de `curl | sh` ou `irm | iex`) e não instala nada sozinha. O `verificar_ambiente.py` só verifica.
- Os scripts usam apenas a biblioteca padrão do Python, mais yt-dlp, faster-whisper, Pillow e numpy (este vem com o faster-whisper).
- Não há chamadas de rede nos scripts além das feitas pelo yt-dlp e pelo faster-whisper. Para conferir, procure por `urllib`, `requests` e `socket` em `scripts/`. A única importação é `urlparse`, que só analisa o texto do endereço.

## Comunicação de vulnerabilidades

Se você encontrou uma falha de segurança neste repositório:

1. Use o relato privado do GitHub: na página do repositório, aba Security, botão "Report a vulnerability" (GitHub Security Advisories), quando estiver habilitado.
2. Se o botão não estiver disponível, use o canal que o mantenedor informar na página do repositório.
3. Não abra uma issue pública com detalhes da falha, e não inclua dados pessoais, credenciais, capturas de tela de contas ou conteúdo de aulas privadas em nenhum relato.

Ao relatar, descreva o que você viu, os passos para reproduzir, o sistema operacional e as versões das ferramentas, sem anexar material privado. Este é um projeto mantido de forma voluntária: não há prazo garantido de resposta.

## Práticas de atualização

- Atualize as ferramentas de vez em quando. O yt-dlp em particular muda com frequência, porque as plataformas mudam: `python -m pip install --upgrade yt-dlp`.
- Atualize faster-whisper e Pillow da mesma forma, e FFmpeg e Tesseract pelo gerenciador de pacotes.
- Quando baixar uma nova versão da skill, leia o [CHANGELOG.md](CHANGELOG.md) e revise o que mudou nos scripts antes de substituir a pasta instalada.
- Se usar o Playwright MCP com `@latest`, o `npx` baixa a versão mais recente a cada início. Se preferir controlar isso, fixe uma versão no comando.

## Limites de responsabilidade

O software é fornecido "como está", sem garantia de funcionamento ininterrupto, de precisão absoluta nem de adequação a uma finalidade específica. O uso é por conta e responsabilidade da pessoa usuária, respeitada a legislação aplicável. O desenvolvedor não controla o ambiente de terceiros nem as políticas dos provedores. Este texto é informativo e não afasta obrigações legais aplicáveis.

## Condutas recomendadas

- Revise o código antes de instalar e de executar.
- Use um perfil de navegador dedicado e mantenha o Claude longe das suas contas pessoais.
- Processe aulas privadas só quando você concordar em que o texto e as imagens sejam lidos pelo Claude.
- Aponte a biblioteca para uma pasta que não seja sincronizada com a nuvem, se o material for sensível.
- Confira números, fórmulas e nomes nos documentos gerados.
- Verifique se você tem direito de acessar e usar o material.
- Apague a pasta da biblioteca e o perfil do navegador quando não precisar mais deles.
