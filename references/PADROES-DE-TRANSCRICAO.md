# Padrões de transcrição

Como transformar a fala bruta (legenda ou Whisper) em `01-transcricao-revisada.md`. A transcrição bruta continua guardada em `fontes/transcricao-bruta.md`, então a revisão pode limpar sem medo de perder o original.

## Ordem de preferência das fontes

1. Legenda oficial enviada pelo autor.
2. Transcrição exibida pela plataforma.
3. Legenda automática da plataforma.
4. Transcrição local com faster-whisper.

O `processar.py` já segue essa ordem. Registre no índice qual fonte foi usada. Se a legenda automática estiver claramente ruim (palavras sem sentido em sequência, idioma errado), rode de novo com `--forcar-whisper` e compare.

## O que a revisão corrige

- **Duplicações acidentais**: frases repetidas pelo processamento (legenda "rolante", laço do Whisper, segmentos sobrepostos).
- **Erros de reconhecimento com correção segura**: quando o contexto deixa a palavra certa evidente. Fontes de contexto confiáveis, em ordem: o texto do slide no mesmo momento (OCR ou a imagem), o título e a descrição do vídeo, a repetição do termo em outro ponto da fala, o domínio da aula. Exemplo: a fala diz "fotostese" enquanto o slide mostra "Fotossíntese"; corrija para "fotossíntese".
- **Pontuação, maiúsculas e parágrafos**: um parágrafo por ideia ou a cada 30 a 60 segundos, com o horário de início.
- **Números**: escreva como algarismos quando forem dados (valores, anos, percentuais), por extenso quando fizerem parte da fala comum.
- **Ruído do reconhecimento**: textos que claramente não foram ditos, como "marca registrada", "legendas pela comunidade", "obrigado por assistir" em trechos de silêncio. Remova e, se houver dúvida, marque.

## O que a revisão preserva

- **Repetições pedagógicas**: o professor repete um conceito, soletra, revisa no fim. Isso é conteúdo.
- **Vícios de linguagem relevantes**: em entrevistas e humor, hesitações e repetições podem fazer parte do sentido. Em aulas, tire "né", "tipo", "éé" quando não acrescentam nada.
- **Termos técnicos, nomes próprios e siglas**: não "corrija" para uma palavra mais comum. Se não tiver certeza, mantenha e marque.
- **Idioma original**: não traduza a transcrição. Se a pessoa pedir tradução, faça um documento à parte e diga que é tradução.

## Marcações

| Situação | Marcação |
|---|---|
| Trecho que não dá para entender | `[inaudível 00:12:31]` |
| Palavra ou termo provável, mas não confirmado | `[incerto: termodinâmica?]` |
| Fala sobreposta | `[falas sobrepostas]` |
| Som relevante sem fala | `[música instrumental]`, `[risadas da plateia]`, `[aplausos]` |
| Trecho cantado | `[canção em inglês: refrão; fala sobre ...]`, sem copiar a letra |
| Trecho sem fala longo | `[00:05:10 a 00:06:40: sem fala; demonstração na tela]` |
| Fala em outro idioma | `[em inglês] texto original` |

Segmentos que o `processar.py` marcou como `[incerto]` merecem atenção: releia com o contexto visual antes de decidir. Se não der para confirmar, mantenha a marca.

## Interlocutores

Identifique quem fala quando for possível: pelo nome dito no vídeo, pelo nome na tela (crédito, crachá, legenda) ou pelo papel ("Professora", "Entrevistador", "Pessoa da plateia"). Sem evidência do nome, use um rótulo consistente ("Voz masculina 1"). Não invente nomes. A troca de interlocutor abre novo parágrafo com horário.

## Formato

```markdown
# Transcrição revisada: Título do vídeo

Fonte do texto: legenda automática do YouTube, revisada. Trechos incertos estão marcados.

## Parte 1: Introdução

**[00:00:00] Professora:** Bem-vindos à aula sobre fotossíntese. Hoje vamos entender como as plantas produzem energia.

**[00:00:09] Professora:** Este gráfico mostra a taxa de fotossíntese em três intensidades de luz.
```

Em vídeos longos, divida em partes com títulos de nível 2 que acompanhem os tópicos da aula. Isso permite navegar por títulos no leitor de tela.

## Não faça

- Não resuma na transcrição. Resumo vai para o guia de estudo ou para a compreensão do conteúdo.
- Não complete frases interrompidas com o que você acha que seria dito.
- Não apague trechos porque parecem irrelevantes.
- Não declare a transcrição completa se houve lacunas; liste-as no índice.
