# Privacidade

Este documento diz onde os seus dados são processados e guardados pela skill `videle`, quais serviços entram em contato com a internet e o que fica no seu computador. Ele descreve o que os scripts fazem hoje. Não é uma promessa de privacidade absoluta.

Resumo: a skill processa vídeo, áudio e imagens no seu computador (local-first), mas não é offline. Algumas ferramentas se conectam à internet, e tudo o que o Claude lê vai ao provedor do modelo.

## 1. Onde os arquivos são processados

No seu computador. O FFmpeg extrai áudio e quadros, o faster-whisper transcreve na CPU, o Tesseract faz o OCR, o Pillow compara imagens. Os scripts em `scripts/` não enviam arquivos a nenhum serviço de transcrição, análise ou OCR de terceiros.

A exceção é o que o Claude lê. Veja o ponto 5.

## 2. Onde os arquivos são armazenados

| O quê | Onde | Por quanto tempo |
|---|---|---|
| Pasta de trabalho (metadados, legenda, transcrição, quadros, mosaicos, OCR, análise) | Pasta temporária do sistema, em `videle-*` | Até ser apagada com `limpar.py` |
| Vídeo ou áudio baixado | Dentro da pasta de trabalho | Apagado ao fim do processamento, salvo se você pedir `--manter-midia` |
| Arquivo de vídeo seu, indicado por caminho | Onde já estava | A skill nunca o apaga |
| Documentos finais, transcrição bruta e legenda original | Biblioteca Audiovisual, em `Documentos/Biblioteca-Audiovisual` por padrão, ou na pasta indicada por `VIDELE_BIBLIOTECA` | Até você apagar |
| Modelo do faster-whisper | Cache do Hugging Face no seu usuário | Até você apagar |
| Sessão de login do navegador (EAD) | Perfil do servidor MCP de navegador | Até você apagar o perfil |

A biblioteca nunca recebe vídeo, áudio ou quadros. O script `biblioteca.py` copia apenas `transcricao-bruta.md` e `legenda-original.vtt`. Os demais documentos são escritos pelo Claude na pasta da biblioteca.

## 3. Ferramentas que se comunicam com a internet

| Ferramenta | Com quem se comunica | Quando |
|---|---|---|
| yt-dlp | A plataforma de origem do vídeo (YouTube, Vimeo etc.) | Ao ler metadados, baixar legenda e baixar o vídeo. Sem cookies, sem login |
| faster-whisper | Hugging Face | Na primeira transcrição com cada modelo, para baixar o modelo. Depois usa o cache |
| npx (Node.js) | Registro do npm | Ao iniciar o servidor MCP de navegador, para baixar o pacote |
| Navegador controlado (Playwright MCP) | A plataforma EAD e os sites que a aula usar | Só no fluxo de EAD com login |
| Claude Code | Anthropic | Sempre que você conversa com o Claude |
| pip, winget, Homebrew | Repositórios de pacotes | Só na instalação e nas atualizações |

O FFmpeg, o Tesseract e o Pillow não abrem conexões durante o uso. O Tesseract e os idiomas dele só usam a internet quando você os baixa.

O script `transcrever.py` define `HF_HUB_DISABLE_TELEMETRY=1` para pedir que a biblioteca do Hugging Face não envie estatísticas de uso.

## 4. Quando o conteúdo vai ao modelo Claude

Tudo o que o Claude lê entra no contexto da conversa e é enviado ao provedor do modelo (Anthropic), conforme os termos e as configurações da sua conta. Isso inclui:

- transcrições, brutas e revisadas;
- texto lido por OCR;
- quadros-chave e mosaicos (o Claude abre as imagens para descrevê-las);
- capturas de tela e páginas lidas no navegador;
- metadados do vídeo, como título e descrição;
- os documentos que ele escreve.

Por isso, antes de processar uma aula privada ou material confidencial, o Claude deve avisar você e esperar a sua concordância. Se você não quer que um conteúdo vá ao provedor do modelo, não o processe com esta skill.

Consulte as políticas e os controles de privacidade da sua conta Anthropic para saber como seus dados são tratados.

## 5. Serviços externos opcionais

Por padrão, a skill não usa APIs de terceiros para transcrever, analisar ou ler imagens. Se alguma tarefa exigir um serviço externo, o Claude deve explicar, pedir autorização e, sem ela, não prosseguir. Os servidores MCP de navegador são opcionais e só entram no fluxo de EAD.

## 6. Telemetria

A skill não tem telemetria própria. Isso foi conferido nos scripts: nenhum deles contém código de coleta ou de envio de estatísticas, e o único módulo de rede importado é `urllib.parse`, usado para analisar o texto de endereços sem acessar a internet. Você pode conferir abrindo os arquivos em `scripts/`.

Isso não vale para as ferramentas de terceiros. O Claude Code, o yt-dlp, o faster-whisper e os servidores MCP têm as próprias políticas. O Chrome DevTools MCP, por exemplo, envia estatísticas de uso por padrão, e por isso a instalação recomendada nesta documentação desliga isso com `--no-usage-statistics --no-performance-crux`. Para o Playwright MCP, a telemetria não está documentada nas páginas consultadas na auditoria. Consulte a documentação de cada um.

## 7. Servidor próprio

Não existe. A skill não tem servidor, banco de dados remoto nem envio automático ao GitHub ou a qualquer outro lugar. O desenvolvedor não recebe os seus arquivos nem os seus dados.

## 8. Arquivos temporários

- A pasta de trabalho é criada no diretório temporário do sistema, com nome começando por `videle-`.
- A mídia baixada é apagada ao fim do processamento. Com `--manter-midia`, ela fica.
- Os quadros, a transcrição e os arquivos de análise ficam na pasta de trabalho até o Claude rodar `limpar.py`. Se a conversa for interrompida antes, a pasta continua no disco. Você pode apagá-la à mão.
- `limpar.py` só apaga pastas `videle-*` dentro da pasta temporária do sistema, e nunca toca na biblioteca.
- Para ver onde fica a pasta temporária, rode `python -c "import tempfile; print(tempfile.gettempdir())"`.

## 9. Limitações e riscos que sobram

- OneDrive e outras nuvens. No Windows, a pasta Documentos pode estar sincronizada com o OneDrive. Nesse caso as transcrições e os documentos da biblioteca vão para a nuvem. O script `biblioteca.py` avisa quando reconhece OneDrive, Dropbox, Google Drive, iCloud, MEGA, pCloud ou Box Sync no caminho. Para evitar, defina `VIDELE_BIBLIOTECA` para uma pasta não sincronizada.
- Logs do Claude Code. O Claude Code guarda o histórico das conversas no seu computador, e esse histórico pode conter transcrições, trechos de páginas e caminhos de arquivos. Apague as conversas se não quiser mantê-las.
- Cache do modelo. O modelo do Whisper fica no cache do Hugging Face até você apagá-lo. Ele não contém seus dados.
- Perfil do navegador. O Playwright MCP usa um perfil persistente que guarda a sessão de login e cookies no disco. Quem tiver acesso à sua conta de usuário no computador pode ter acesso a essa sessão. Saia da conta da plataforma ao terminar e apague o perfil se não for mais usá-lo.
- Metadados em arquivo. O arquivo `metadados.json` da pasta de trabalho pode incluir título, descrição e canal do vídeo. A skill não guarda os endereços das legendas, que às vezes carregam tokens.
- Cópias que você faz. Se você copiar documentos para outro lugar (e-mail, nuvem, repositório), a privacidade passa a depender desse lugar.

Este texto é informativo e não afasta obrigações legais aplicáveis. Para segurança e relato de vulnerabilidades, veja [SECURITY.md](SECURITY.md).
