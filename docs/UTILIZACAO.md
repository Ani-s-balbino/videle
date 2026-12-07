# Utilização

Este guia mostra como pedir, o que acontece em cada etapa, onde ficam os arquivos e como ajustar o processamento.

## Como pedir

Você pode usar o comando ou escrever em linguagem natural. Em ambos os casos, o Claude precisa do link direto do vídeo ou do arquivo no seu computador. Um título de filme não basta.

### Com o comando

```text
/videle https://www.youtube.com/watch?v=EXEMPLO
```

### Em linguagem natural: educação

- "Assista a esta aula e faça o guia de estudo: (link)"
- "Transcreva esta palestra e descreva os slides, com horários."
- "Este vídeo é do curso de Estatística, módulo 2, aula 4. Prepare o material de estudo."
- "Explique o código que o professor digita neste tutorial."
- "Descreva o gráfico que aparece aos 12 minutos."

### Em linguagem natural: entretenimento

- "Assista a este vídeo e produza a transcrição e a audiodescrição."
- "Audiodescreva este curta e explique o que acontece em cada cena."
- "Este desenho tem pouca fala. Descreva a história na ordem."
- "O que aparece na tela neste vídeo de um criador de conteúdo?"
- "Não me conte o final antes da hora."

### Arquivos no computador

Informe o caminho completo, entre aspas se houver espaços:

```text
Assista a "C:\Users\SeuNome\Videos\aula 3.mp4" e prepare o guia de estudo.
```

A skill nunca apaga o seu arquivo original.

### Aulas que exigem login

No modo educação, se o link for de um ambiente EAD, o Claude abre a aula em um navegador controlado e pede que você faça o login. Você digita a senha na janela do navegador. Nunca escreva senha ou código de verificação no chat. Veja [references/NAVEGADOR-AUTENTICADO.md](../references/NAVEGADOR-AUTENTICADO.md).

## O que acontece em cada etapa

| Etapa | O que ocorre | Quem faz |
|---|---|---|
| 1. Modo | Decide entre educação e entretenimento | Claude |
| 2. Classificação | Confere se o endereço é de streaming comercial (recusa), de plataforma pública, de ambiente EAD ou arquivo local | `classificar_link.py` |
| 3. Aviso de privacidade | Para material privado, o Claude avisa e espera a sua concordância | Claude |
| 4. Metadados e legendas | Lê título, duração e legendas disponíveis. Prefere legenda oficial, depois automática | `processar.py`, `legendas.py` |
| 5. Download | Baixa o vídeo (até 720p) e o áudio só se necessário | yt-dlp |
| 6. Transcrição local | Só se não houver legenda utilizável | faster-whisper |
| 7. Quadros | Extrai quadros-chave, remove repetidos, monta mosaicos | `quadros.py` |
| 8. OCR | Lê texto dos quadros, se o Tesseract existir | `ocr.py` |
| 9. Linha do tempo | Junta fala, quadros e OCR em segmentos de cerca de 10 minutos | `linha_do_tempo.py` |
| 10. Análise | O Claude lê os segmentos, abre os quadros e escreve os documentos | Claude |
| 11. Biblioteca | Cria a pasta e grava os documentos e as fontes | `biblioteca.py`, Claude |
| 12. Limpeza | Apaga a pasta temporária | `limpar.py` |

Vídeos longos levam mais tempo. Uma aula de uma hora pode levar vários minutos só na transcrição local, e a análise pelo Claude acontece segmento a segmento. O Claude deve avisar quando o processamento for demorado.

## Onde ficam os arquivos

A Biblioteca Audiovisual fica, por padrão, em `Documentos/Biblioteca-Audiovisual`.

```text
Biblioteca-Audiovisual/
  Educacao/
    <instituição>/<curso>/<disciplina>/<módulo>/<aula>/
      00-indice.md
      01-transcricao-revisada.md
      02-audiodescricao.md
      03-guia-de-estudo.md
      04-linha-do-tempo.md
      fontes/
        transcricao-bruta.md
        legenda-original.vtt
  Entretenimento/
    <categoria>/<título>/
      (mesmos arquivos; o 03 chama-se compreensao-do-conteudo)
```

Os níveis que o Claude não conseguir descobrir são omitidos. Para uma palestra do YouTube, o canal faz o papel de instituição. Os nomes das pastas não têm acento nem caracteres especiais, para funcionar em qualquer sistema.

Categorias de entretenimento: Animacoes, Desenhos, Filmes-e-Curtas, Series, Criadores-de-Conteudo, Documentarios, Musica-e-Videoclipes, Videos-de-Redes-Sociais e Outros.

Se a pasta de destino já tiver conteúdo, a skill cria uma nova com a data no nome (por exemplo `Aula-3-2026-12-07`), em vez de sobrescrever.

Para saber onde está a sua biblioteca agora:

```powershell
python scripts/biblioteca.py raiz
```

## Opções avançadas do processar.py

Normalmente o Claude chama o script por você. Você pode pedir ajustes em linguagem natural ("use o modelo medium", "tire quadros mais seguidos"), ou rodar o script direto:

```powershell
python scripts/processar.py "<link-ou-arquivo>" --modo educacao --idioma pt
```

| Opção | Efeito | Quando usar |
|---|---|---|
| `--modo educacao` ou `--modo entretenimento` | Obrigatória. Muda limiar de cena e intervalo máximo | Sempre |
| `--idioma pt` | Idioma esperado da fala | Quando a detecção errar ou para escolher a legenda certa |
| `--modelo small` | Modelo do faster-whisper (tiny, base, small, medium, large-v3) | `medium` ou `large-v3` para áudio difícil. Mais lentos e maiores |
| `--forcar-whisper` | Ignora legendas e transcreve localmente | Legenda automática ruim |
| `--sem-quadros` | Não extrai imagens, só fala | Podcast, entrevista sem imagem relevante |
| `--manter-midia` | Não apaga o vídeo baixado | Só se você pedir |
| `--limiar-cena 0.3` | Sensibilidade à mudança de cena (menor detecta mais mudanças) | Vídeos com muitas ou poucas trocas |
| `--intervalo 2` | Intervalo máximo, em segundos, entre quadros | Cenas rápidas ou slides que mudam aos poucos |
| `--max-quadros 200` | Teto de quadros-chave | Reduzir custo ou aumentar detalhe |
| `--idiomas-ocr por+eng` | Idiomas do OCR | Material em outro idioma |
| `--minutos-por-segmento 10` | Tamanho dos segmentos de análise | Segmentos menores para vídeos densos |
| `--trabalho <pasta>` | Pasta de trabalho própria | Depuração. Por padrão é uma pasta temporária `videle-*` |

O script imprime um JSON com `pasta_trabalho`, `etapas`, `avisos` e `resumo`. O código de saída diz o que ocorreu:

| Código | Significado |
|---|---|
| 0 | Material pronto para análise |
| 3 | Fonte fora do escopo (streaming comercial ou entrada que não é link nem arquivo) |
| 4 | Vídeo inacessível sem login |
| 5 | Falha (leia a mensagem) |

Os parâmetros padrão e como ajustá-los estão em [references/ARQUITETURA.md](../references/ARQUITETURA.md).

## Como pedir para manter a mídia

Por padrão, o vídeo ou áudio baixado é apagado ao fim do processamento. Para guardar, diga na hora do pedido:

- "Assista a este vídeo e mantenha o arquivo de vídeo baixado."

O Claude usará `--manter-midia`. O arquivo fica na pasta de trabalho temporária, que o Claude apaga ao final com `limpar.py`. Se você quiser mesmo ficar com o vídeo, peça que ele diga onde o arquivo está antes de limpar e copie para um lugar seu, ou peça que ele não limpe a pasta de trabalho. Lembre-se de que baixar e guardar um vídeo depende de você ter direito de fazê-lo.

## Como mudar a biblioteca

Defina a variável de ambiente `VIDELE_BIBLIOTECA` com o caminho da pasta que você quer.

Windows, só para o usuário atual (vale para novos terminais):

```powershell
setx VIDELE_BIBLIOTECA "D:\Estudos\Biblioteca-Audiovisual"
```

macOS e Linux, no arquivo do seu terminal (`~/.zshrc` ou `~/.bashrc`):

```bash
export VIDELE_BIBLIOTECA="$HOME/Estudos/Biblioteca-Audiovisual"
```

Feche e abra o terminal e o Claude Code. Confira com `python scripts/biblioteca.py raiz`.

Regras da skill:

- A biblioteca não pode ficar dentro da pasta da skill nem dentro de um repositório Git.
- Se o caminho tiver "onedrive", "dropbox", "google drive", "icloud", "mega", "pcloud" ou "box sync", a skill avisa que as transcrições serão copiadas para a nuvem.
- No Windows, a pasta Documentos pode estar dentro do OneDrive. Para material privado, escolha uma pasta fora da sincronização.

## Dicas

- Dê o contexto que você tiver: nome do curso, disciplina e aula ajudam a organizar a pasta.
- Peça um trecho: "leia a transcrição entre 10 e 15 minutos" ou "descreva de novo o slide das fórmulas".
- Confira números, fórmulas e nomes no vídeo original sempre que forem importantes.
- Se a legenda automática estiver ruim, peça para transcrever localmente.
