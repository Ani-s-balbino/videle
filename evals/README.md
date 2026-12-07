# Testes e avaliações da skill videle

Esta pasta guarda tudo o que serve para testar a skill antes de publicar ou de instalar uma versão nova. Nada aqui é usado quando a skill está em uso normal.

## O que há aqui

- `evals.json`: 26 casos de avaliação, com o pedido, o resultado esperado e as verificações de cada um. Os casos 1 a 8 são de educação, 9 a 16 de entretenimento e 17 a 26 são negativos (o que a skill deve recusar ou não fazer).
- `testes/test_seguranca.py`: 36 testes automáticos de segurança e integridade. Eles não acessam a rede.
- `ferramentas/gerar_video_sintetico.py`: cria vídeos de teste sem direitos autorais de terceiros, com voz sintética do Windows.
- `ferramentas/verificar_publicacao.py`: confere se o repositório pode ser publicado sem vazar nada privado.
- `files/`: vídeos sintéticos gerados localmente. A pasta é ignorada pelo Git e nunca deve ir para o repositório.

## Como rodar os testes automáticos

Na pasta da skill:

```powershell
python -m unittest discover -s evals/testes -v
```

Os testes conferem, entre outras coisas:

- Streaming comercial bloqueado, sem confundir domínios parecidos.
- yt-dlp sempre com `--ignore-config`, sem cookies, com `--` antes do link.
- Nenhum script usa `shell=True`, módulos de rede ou `eval`/`exec`.
- A biblioteca não fica dentro da skill nem de um repositório Git, não sobrescreve aulas e não copia vídeos sem pedido.
- A limpeza só apaga pastas temporárias criadas pela própria skill.
- O mapa de som separa silêncio de som sem fala.
- O verificador de publicação passa.

## Como verificar antes de publicar

```powershell
python evals/ferramentas/verificar_publicacao.py
```

O verificador procura arquivos de mídia, transcrições e resultados reais, caminhos pessoais, segredos (chaves, tokens, chaves privadas, links assinados), e-mails, termos capacitistas proibidos no projeto e chamadas perigosas nos scripts. Ele termina com erro se encontrar algo. Avisos indicam marcadores que ainda precisam ser preenchidos, como o titular da licença.

Para conferir se a cópia instalada é idêntica ao repositório:

```powershell
python evals/ferramentas/verificar_publicacao.py --comparar "$env:USERPROFILE\.claude\skills\videle"
```

Para gerar um manifesto de integridade (`SHA256SUMS`):

```powershell
python evals/ferramentas/verificar_publicacao.py --manifesto
```

## Auditoria de vulnerabilidades das dependências

Faça a auditoria num ambiente virtual separado, para não misturar com o Python do sistema:

```powershell
python -m venv auditoria
.\auditoria\Scripts\python -m pip install pip-audit -r requirements.txt
.\auditoria\Scripts\pip-audit
```

Depois apague a pasta `auditoria`. Na versão 1.0.0, o pip-audit não encontrou vulnerabilidades conhecidas nas 23 dependências instaladas.

## Resultados da primeira rodada de avaliação

A primeira rodada usou 18 dos 26 casos, cada um rodado uma vez com a skill. Quatro deles também rodaram sem a skill, para comparação.

- Com a skill: 95% das verificações passaram.
- Sem a skill (só nos quatro casos de comparação): 73%.
- A maior diferença foi no caso de plataforma com login: sem a skill, não houve pedido de autorização, explicação do login manual nem aviso sobre o envio do conteúdo ao provedor do modelo.

Problemas encontrados e corrigidos depois da rodada:

- Em vídeos de entretenimento, parte dos quadros foi vista por amostragem, e ações rápidas se perderam. A skill agora exige ver todos os quadros, e um por um em vídeos curtos.
- Som sem fala (música, tom) não era identificado. Foi criado o mapa de som (`scripts/som.py`).
- Uma falha de áudio foi localizada no lugar errado por causa de uma frase inventada pelo reconhecimento de fala. Os segmentos agora listam os silêncios detectados, e a skill orienta sobre essas frases inventadas.
- Pastas da biblioteca foram criadas com nomes inventados ("Teste"). A skill agora só usa níveis encontrados de fato.

Essas correções ainda não passaram por uma segunda rodada de avaliação.

## Segunda rodada: vídeos reais e plataforma com login

Em dezembro de 2026, a skill rodou com quatro vídeos públicos do YouTube (um vídeo educativo, um review de celular, uma cena de desenho dublado e um videoclipe em inglês), com os três casos que tinham falhado e com uma aula real de uma plataforma de cursos, com login manual da pessoa no navegador do Playwright MCP.

O que funcionou:

- Os quatro vídeos foram processados só com o link do vídeo, mesmo quando o link trazia uma playlist.
- Na plataforma de cursos, a aula ficava num player incorporado que abria sem login. A skill usou a legenda oficial e os quadros, sem ler cookies.
- No videoclipe, a letra não foi reproduzida.
- O mapa de som identificou o tom de 220 Hz do vídeo sintético.

Problemas encontrados e corrigidos:

- **Download que falhava em execuções simultâneas.** O YouTube passou a exigir um ambiente JavaScript. Agora o script tenta de novo, registra o motivo em `erro_download` e sai com código 5 quando não há legenda nem mídia. A instalação documenta o pacote opcional que resolve o problema.
- **Quadros de ação rápida descartados como repetidos.** A deduplicação agora também mede a fração da imagem que mudou. Quando um quadro é descartado por ser igual, o segmento avisa que a cena ficou parada.
- **Horários errados quando o Whisper juntava uma palavra solta do ruído à frase seguinte.** O trecho agora é dividido nas pausas, com horários por palavra.
- **Som sem fala sem descrição.** O mapa de som agora diz se o som é um tom (com a frequência), música ou ruído.
- **Falta de categoria para música e de regras para letras, títulos longos e legendas traduzidas.** Foram acrescentadas.

## Casos ainda não testados

- 10 e 11: precisam de links públicos escolhidos por quem mantém a skill (estão como `<URL-PUBLICA-...>` no arquivo).
- 3, 12, 13, 22, 24 e 26: usam os vídeos sintéticos, mas ficaram fora da primeira rodada para economizar tempo e tokens. Entre eles estão a recusa de publicar no GitHub (22) e o pedido de transcrição "100% completa" de um áudio com falhas (24).

O OCR em português foi testado depois de instalar o idioma com `instalacao/instalar_portugues_ocr.py`: o OCR passou a rodar com português e inglês e leu corretamente palavras acentuadas dos slides.

Também não foram testados: aulas cujo player só abre com a sessão da pessoa (o fluxo de capturas de tela) e uma aula completa pelo Chrome DevTools MCP (ele foi instalado e testado dentro do Claude Code: abriu um vídeo público num contexto isolado, leu o player e fechou a aba).
