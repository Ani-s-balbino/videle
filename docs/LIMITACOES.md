# Limitações

Esta página diz com franqueza o que a skill não faz ou faz com ressalvas. Leia antes de depender dela para uma aula, uma prova ou um trabalho.

## Qualidade da transcrição

- O modelo padrão de transcrição local é o Whisper `small`, escolhido por ser leve e rodar na CPU. Ele erra com sotaques fortes, ruído, música ao fundo, várias pessoas falando ao mesmo tempo e termos técnicos ou nomes próprios.
- Os trechos em que o modelo tem baixa confiança são marcados como `[incerto]`. A ausência dessa marca não prova que o trecho está certo.
- A skill não identifica quem está falando por voz. O Claude tenta indicar interlocutores a partir do contexto, e pode errar.
- Legendas automáticas das plataformas também têm erros, e costumam errar mais em termos técnicos. Elas são usadas quando não há legenda oficial. Para trocar, peça a transcrição local.
- Para áudio difícil, o modelo `medium` ou `large-v3` melhora o resultado, mas é mais lento e usa mais memória.

## OCR sem português

- O Tesseract instalado pelo winget vem só com inglês. Sem `por.traineddata`, o OCR roda em inglês, e acentos e cedilhas saem errados. A skill avisa quando isso acontece.
- O OCR não entende gráficos, diagramas, gestos, fotos nem cenas. Ele lê texto impresso e digitado com razoável qualidade, e mal lê texto manuscrito, fórmulas e tabelas complexas.
- Por isso o Claude deve abrir as imagens dos quadros importantes e não confiar só no OCR.
- Sem o Tesseract, o pipeline funciona, e o Claude lê o texto direto das imagens.

## Vídeos sem fala

Vídeos só com música, sons ou imagens têm transcrição vazia ou quase vazia. A skill avisa quando não detecta fala. Nesse caso, o valor está na audiodescrição. O Claude não ouve o áudio: ele trabalha com o texto da fala e com as imagens. A skill não analisa trilha sonora nem efeitos sonoros, então sons e músicas só aparecem nos documentos se estiverem indicados em legenda, no título ou na própria imagem.

## Ambientes EAD

- Muitas plataformas de ensino não permitem baixar o vídeo e não oferecem legenda acessível ao yt-dlp. Nesses casos, a skill só consegue trabalhar com capturas de tela da aula tocando no navegador. Isso pode gerar apenas a parte visual, sem transcrição confiável da fala.
- A skill depende de um navegador controlado pelo Claude e de você fazer o login. Se a plataforma exigir verificação em duas etapas, CAPTCHA ou aprovação em outro aparelho, você precisa resolver, e a skill não resolve CAPTCHA.
- Players protegidos, páginas que mudam o layout e vídeos dentro de quadros embutidos (iframes) podem impedir a captura. A skill relata a limitação em vez de contornar a proteção.
- Plataformas mudam. O que funcionou em uma aula pode deixar de funcionar na próxima.

## DRM e streaming comercial

- Netflix, Prime Video, Disney+, Max, HBO Max, Globoplay, Telecine, Apple TV, Paramount+, Crunchyroll e outros streamings comerciais estão fora do escopo. A skill recusa esses endereços e não tenta contornar login, player ou proteção de cópia.
- A skill só reconhece os serviços listados em `classificar_link.py`. Para outros serviços pagos de filmes e séries, o Claude deve seguir a mesma regra. O que não estiver na lista pode falhar de outra forma.

## Instagram, TikTok e redes sociais

- Instagram, TikTok, Facebook e X às vezes exigem login até para vídeos públicos. Como a skill não usa cookies nem senha no modo entretenimento, ela falha e informa. Nada é feito para contornar.
- Vídeos privados, removidos, restritos por idade ou por região também falham.
- A skill não busca vídeos: precisa do link direto.

## Transmissões ao vivo

Uma transmissão em andamento não é processada. Use a gravação depois que terminar.

## Vídeos muito longos

- A transcrição local roda na CPU e leva tempo proporcional à duração. Um vídeo de duas horas pode levar muito mais do que uma aula curta, dependendo do computador.
- O teto padrão é de 200 quadros-chave. Em vídeos longos, o intervalo entre quadros chega a 15 segundos, e mudanças rápidas entre eles podem passar sem registro.
- O Claude tem um limite de contexto. Por isso o material é dividido em segmentos de cerca de 10 minutos, analisados em sequência. Em vídeos de várias horas, a continuidade (nomes, numeração de slides) pode se perder, e a análise pode ser demorada.
- Você pode pedir só um trecho, ou só a fala (`--sem-quadros`).

## Audiodescrição gerada por IA

- A audiodescrição produzida pela skill é um recurso de apoio. Ela não substitui o trabalho de um audiodescritor profissional nem a consultoria de uma pessoa cega, que são necessários para conteúdo que será publicado, ensinado a outras pessoas ou exigido por lei ou por edital.
- A IA pode descrever errado, omitir detalhes, interpretar mal uma expressão ou um gesto, confundir personagens e inventar o que não vê bem. O Claude deve marcar incertezas, mas nem toda incerteza é percebida.
- Cenas muito rápidas, escuras, com muitas pessoas ou com texto pequeno são as mais difíceis.
- A skill segue a fundamentação descrita em [references/REFERENCIAS-AUDIODESCRICAO.md](../references/REFERENCIAS-AUDIODESCRICAO.md), mas não é um serviço certificado.
- Fórmulas, números, doses, instruções de segurança e qualquer informação em que um erro cause dano devem ser conferidos no material original.

## Tokens, custo e limite de uso

- Olhar quadros gasta contexto. Cada imagem lida pelo Claude consome parte do limite da sua conta. Em vídeos longos ou com muitos slides, isso pesa. A skill reduz o gasto com a deduplicação de quadros e os mosaicos de quatro imagens, mas o consumo continua alto.
- O consumo depende do seu plano e das regras do provedor. Se o limite acabar no meio de um vídeo longo, o processamento pode ser interrompido. O trabalho já salvo na biblioteca permanece.
- Para economizar, peça só os trechos de que precisa, use `--sem-quadros` quando as imagens não importarem e aumente o intervalo entre quadros.

## Ambiente

- A skill foi testada no Windows 11. macOS e Linux não foram testados.
- Depende de ferramentas de terceiros que mudam. O yt-dlp em especial precisa de atualização frequente.
- A primeira transcrição precisa de internet para baixar o modelo.
- O processamento local usa bastante CPU e memória e pode deixar o computador lento.

## Privacidade

O processamento é local, mas o que o Claude lê é enviado ao provedor do modelo, e algumas ferramentas usam a internet. Leia [PRIVACY.md](../PRIVACY.md).
