# Arquitetura da skill videle

Este documento descreve como os scripts se encaixam, que arquivos eles produzem e quais parâmetros podem ser ajustados. A fonte da verdade é o código em `scripts/`. Se este texto e o código divergirem, vale o código.

## Componentes

| Script | Função | Rede |
|---|---|---|
| `comum.py` | Funções compartilhadas: localizar programas, executar comandos, formatar horários, nomes de pasta, JSON | Não |
| `classificar_link.py` | Classifica a fonte pelo endereço: `publico`, `educacional`, `streaming_fora_do_escopo`, `arquivo_local` ou `desconhecido`. Decide se está bloqueada | Não |
| `legendas.py` | Metadados e legendas via yt-dlp. Converte VTT em segmentos, sem as repetições das legendas "rolantes" | Sim (plataforma de origem) |
| `transcrever.py` | Transcrição local com faster-whisper | Só na primeira vez (modelo) |
| `quadros.py` | Extração de quadros-chave, deduplicação e mosaicos | Não |
| `ocr.py` | OCR dos quadros com Tesseract (opcional) | Não |
| `som.py` | Mapa local de silêncio e som (filtro silencedetect do ffmpeg), para distinguir "sem fala" de "silêncio" | Não |
| `linha_do_tempo.py` | Junta fala, quadros e OCR. Gera os segmentos de análise e a transcrição bruta | Não |
| `processar.py` | Orquestrador do fluxo completo | Via `legendas.py` e yt-dlp |
| `biblioteca.py` | Escolhe a pasta de destino na Biblioteca Audiovisual e copia as fontes textuais | Não |
| `limpar.py` | Apaga a pasta de trabalho temporária (`videle-*`) | Não |
| `verificar_ambiente.py` | Confere as dependências. Não instala nada | Não |

O yt-dlp é chamado sempre como `python -m yt_dlp --ignore-config --no-playlist --no-warnings`. Os scripts nunca passam `--cookies`, `--cookies-from-browser`, `--username` ou `--password`.

## Fluxo de dados

```text
fonte (link ou arquivo)
  |
  v
classificar_link.py ---- bloqueada ----> saída 3
  |
  v
metadados (yt-dlp) ---- sem acesso ----> saída 4
  |
  v
legenda oficial -> legenda automática (se existir)
  |                         |
  | sem legenda             | com legenda
  v                         v
download do áudio/vídeo     (o vídeo ainda é baixado se houver quadros)
  |
  v
faster-whisper (local)  ->  transcricao.json
  |
  v
quadros.py -> quadros/ + quadros.json (+ mosaicos)
  |
  v
ocr.py -> campo "ocr" em quadros.json
  |
  v
som.py -> som.json (trechos de silêncio)
  |
  v
linha_do_tempo.py -> analise/segmento-NN.md, transcricao-bruta.md, linha_do_tempo.json
  |
  v
(Claude lê, olha os quadros e escreve os documentos)
  |
  v
biblioteca.py preparar -> pasta final     limpar.py -> apaga a pasta de trabalho
```

Em palavras: a ordem de preferência para o texto da fala é legenda oficial, legenda automática da plataforma e, por último, transcrição local. A mídia só é baixada se for necessária: o vídeo (até 720p) quando há quadros a extrair, só o áudio quando falta transcrição e o pedido é sem quadros. Ao fim, o vídeo baixado é apagado, a menos que `--manter-midia` tenha sido usado. Um arquivo local seu nunca é apagado.

## Pasta de trabalho

A pasta fica no diretório temporário do sistema, com nome `videle-` seguido de caracteres aleatórios. Conteúdo:

| Caminho | O que é |
|---|---|
| `estado.json` | Estado final do processamento: etapas, avisos, resumo, código de saída |
| `metadados.json` | Título, duração, canal, descrição (limitada a 3000 caracteres), idiomas de legenda disponíveis |
| `fontes/legenda-original.vtt` | Legenda baixada, quando existe |
| `midia.*` | Vídeo ou áudio baixado. Apagado ao final, salvo `--manter-midia` |
| `transcricao.json` | Segmentos de fala com início, fim, texto e, na transcrição local, `incerto` e `confianca` |
| `transcricao-bruta.md` | Fala com horários, sem revisão |
| `quadros/qNNNN_HH-MM-SS.jpg` | Quadros-chave |
| `quadros/mosaico_NNN.jpg` | Quatro quadros por imagem (só quando há mais de quatro quadros) |
| `quadros/quadros.json` | Índice dos quadros, parâmetros usados, texto de OCR e `ocr_status` |
| `linha_do_tempo.json` | Eventos (fala e quadros) em ordem temporal e resumo |
| `analise/segmento-NN.md` | Roteiro de análise por segmento |

Na biblioteca, o `biblioteca.py` copia só `transcricao-bruta.md` e `legenda-original.vtt`, para a subpasta `fontes/`.

## Códigos de saída

| Script | Código | Significado |
|---|---|---|
| `processar.py` | 0 | Pronto |
| `processar.py` | 3 | Fonte bloqueada (streaming comercial ou entrada que não é link nem arquivo) |
| `processar.py` | 4 | Inacessível sem login. O JSON traz `erro_acesso` e a mensagem |
| `processar.py` | 5 | Falha. Também usado para transmissão ao vivo e erros inesperados (o rastro vai para stderr) |
| `classificar_link.py` | 0 ou 3 | 3 quando `bloqueado` é verdadeiro. 2 se faltar o argumento |
| `limpar.py` | 0 ou 1 | 1 quando nada foi apagado. 2 se faltar o argumento |
| `verificar_ambiente.py` | 0 ou 1 | 1 quando falta algo obrigatório |
| `legendas.py` | 1 ou 4 | 1 sem legendas, 4 fonte inacessível |

Todos os scripts imprimem JSON, com UTF-8 forçado para evitar erros no console do Windows.

## Parâmetros e como ajustá-los

### Quadros-chave

| Parâmetro | Valor padrão | Opção ou onde mudar |
|---|---|---|
| Limiar de cena | 0.25 (educação), 0.20 (entretenimento) | `--limiar-cena`. Menor detecta mais mudanças |
| Intervalo máximo entre quadros | Adaptativo: 2 s até 2 min; 4 s até 10 min; 8 s até 30 min; 15 s acima. Sem duração conhecida: 5 s. No entretenimento, no máximo 6 s | `--intervalo` (segundos), ou a função `intervalo_padrao` em `quadros.py` |
| Deduplicação | dHash 16x16 em tons de cinza, distância de Hamming mínima 8 em relação ao último quadro mantido | `--distancia-minima` em `quadros.py` (não exposta no `processar.py`) |
| Teto de quadros | 200 | `--max-quadros`. Ao exceder, remove primeiro os mais parecidos com o anterior |
| Tamanho do quadro | Largura máxima 1280 px, JPEG | Filtro em `quadros.py` |
| Mosaicos | 2x2, células de até 640x360, rótulo com horário e número do quadro | Constantes em `gerar_mosaicos` |

A seleção usa um único passe do FFmpeg: o primeiro quadro, todo quadro cuja mudança de cena passe o limiar e um quadro a cada intervalo máximo, se nada mudar. Assim, mudanças lentas, como tópicos que surgem em um slide, não se perdem.

### Transcrição local

| Parâmetro | Valor | Observação |
|---|---|---|
| Modelo | `small` | `--modelo`: tiny, base, small, medium, large-v3 |
| Dispositivo e precisão | CPU, int8 | Fixos em `transcrever.py` |
| Beam size | 5 | Sem observação |
| Filtro de silêncio (VAD) | Ligado, silêncio mínimo de 700 ms | |
| `condition_on_previous_text` | Desligado | Reduz repetições em laço |
| Áudio | Decodificado pelo FFmpeg para 16 kHz, mono | Não depende do PyAV |
| Idioma | Detectado, ou o de `--idioma` | Sem observação |

Um segmento é marcado como incerto (`incerto: true`) se qualquer uma destas condições valer:

- `avg_logprob` menor que -1.0;
- `compression_ratio` maior que 2.4;
- `no_speech_prob` maior que 0.6.

As constantes estão no topo de `transcrever.py`.

### OCR

| Parâmetro | Valor |
|---|---|
| Idiomas pedidos | `por+eng` (`--idiomas-ocr`). Usa só os que estiverem instalados; se nenhum, tenta `eng` |
| Modo de segmentação | `--psm 3` |
| Filtro de ruído | Descarta linhas com menos de 3 caracteres alfanuméricos; só guarda o texto com 4 caracteres ou mais |
| Pasta extra de idiomas | `%LOCALAPPDATA%\videle\tessdata` (Windows) ou `~/.local/share/videle/tessdata`. Se tiver arquivos `.traineddata`, é a única pasta usada |

### Linha do tempo e segmentos

| Parâmetro | Valor |
|---|---|
| Tamanho do segmento de análise | 10 minutos (`--minutos-por-segmento`, mínimo de 1 minuto) |
| Lacuna de fala registrada | 20 segundos ou mais sem fala |

Cada `segmento-NN.md` traz, em ordem temporal, as falas com horário, os quadros com o caminho da imagem e o texto de OCR, e os trechos sem fala detectada.

## Separação entre repositório, instalação e biblioteca

Três lugares diferentes, de propósito:

| Lugar | O que fica | Contém dados pessoais? |
|---|---|---|
| Repositório (fonte pública) | Código, documentação, modelos | Não. Nunca |
| Instalação (`~/.claude/skills/videle/`) | Cópia da skill para uso | Não |
| Biblioteca Audiovisual (`Documentos/Biblioteca-Audiovisual` ou `VIDELE_BIBLIOTECA`) | Documentos gerados e fontes textuais | Pode conter. É sua |
| Pasta de trabalho (temporária `videle-*`) | Material intermediário | Pode conter. É apagada ao fim |

O `biblioteca.py` recusa criar a biblioteca dentro da pasta da skill ou dentro de qualquer pasta que tenha um repositório Git acima. Isso evita publicar aulas privadas por engano.

## Como estender

- Novas plataformas públicas ou ambientes educacionais: acrescente o domínio nos dicionários `PUBLICAS` e `EDUCACIONAIS` de `classificar_link.py`.
- Novos serviços de streaming a recusar: acrescente em `STREAMING`.
- Novas categorias de entretenimento: edite `CATEGORIAS` em `biblioteca.py` e a lista no `SKILL.md`.
- Outro mecanismo de transcrição: troque a função `transcrever` em `transcrever.py`, mantendo o mesmo formato de saída. Serviços externos exigem autorização expressa da pessoa e mudança na documentação de privacidade.
- Ao mudar qualquer comportamento de rede, atualize [PRIVACY.md](../PRIVACY.md) e [SECURITY.md](../SECURITY.md).
