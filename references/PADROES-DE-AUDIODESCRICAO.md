# Padrões de audiodescrição

Manual operacional para escrever a audiodescrição (AD) em `02-audiodescricao.md`. O leitor é uma pessoa cega que usa leitor de tela. A AD é texto, então não há pausa a respeitar, mas a ordem e a concisão importam, porque tudo é lido em sequência.

## Sumário

1. Princípios
2. Formato de cada entrada
3. Padrões por elemento educacional
4. Padrões de entretenimento
5. Profundidade proporcional
6. Evite
7. Checklist final de revisão

## 1. Princípios

### 1.1 Seja objetivo

Descreva o que se vê. Opinião, juízo estético e adivinhação de intenção ficam de fora.

| Evite | Prefira |
| --- | --- |
| Uma sala lindíssima e aconchegante. | Uma sala com sofá cinza, lareira acesa e tapete vermelho. |
| O professor parece entediado. | O professor olha para o relógio e boceja. |

### 1.2 Presente do indicativo, voz ativa, terceira pessoa

| Evite | Prefira |
| --- | --- |
| A janela foi quebrada por Ted. | Ted quebra a janela. |
| Ela estava correndo quando caiu. | Ela corre e cai. |
| Você vê um gráfico de barras. | Aparece um gráfico de barras. |

Primeira pessoa só se o próprio vídeo se dirige ao público.

### 1.3 Do geral ao específico

Ordem: local ou contexto, quem está em cena, ação principal, detalhes.

- Ruim: "Uma gola branca, botões dourados, e é um homem num escritório."
- Bom: "Em um escritório, um homem de paletó azul assina um papel. Os botões do paletó são dourados."

### 1.4 O que se vê é diferente do que se infere

Descreva o fato visível. Dê o rótulo emocional só quando a pista visual for inequívoca, e junto do gesto.

| Evite | Prefira |
| --- | --- |
| Ela está furiosa. | Ela bate a mão na mesa e franze a testa. |
| Ele mente. | Ele desvia o olhar e esfrega o pescoço. |
| Ela chora, triste. | Ela chora, as mãos cobrindo o rosto. |

Se a expressão é ambígua, descreva a expressão e pare. Nunca atribua pensamento ou motivo que não esteja visível ou dito.

### 1.5 Não censure

Descreva violência, nudez e sexo na ordem em que acontecem, com palavras neutras e precisas. Sem eufemismo, sem omitir, sem sensacionalismo.

- Ruim: "Acontece uma cena forte."
- Bom: "O homem acerta três socos no rosto do outro. O nariz sangra."

### 1.6 Não antecipe

Descreva só o que a imagem já mostrou. Não revele o que a obra esconde (identidade, parentesco, desfecho). Use a característica física até o nome ser dito.

- Ruim: "O vilão entra na sala." (a obra ainda não revelou que ele é o vilão)
- Bom: "Um homem de casaco preto entra na sala."

Se for preciso antecipar um nome por clareza, registre a razão em uma frase.

### 1.7 Identificadores consistentes

Cada personagem desconhecido recebe um epíteto fixo, baseado em um traço visível e estável, repetido sempre igual. Quando a obra disser o nome, avise uma vez e troque.

- "O homem de camisa vermelha abre a porta."
- "O homem de camisa vermelha, Rui, senta-se."
- Depois: "Rui pega o copo."

Não alterne "o homem de vermelho", "o rapaz" e "o sujeito" para a mesma pessoa. Se a roupa muda no vídeo, escolha um traço que não muda (barba, altura, cabelo).

### 1.8 Texto na tela

Transcreva literalmente, entre aspas, preservando grafia, números e idioma. Diga que é texto na tela.

- Bom: Texto na tela: "Resultado final: 42,7%".
- Textos longos: resuma com fidelidade e diga que é resumo. Exemplo: "Resumo do texto na tela, cinco linhas: ...".
- Ilegível: "Texto na tela ilegível." Não adivinhe.

### 1.9 Marque incerteza

Quando não der para ter certeza, escreva `[incerto: ...]`.

- "Ele segura um objeto pequeno. [incerto: parece uma chave]"
- "O gráfico tem uma legenda borrada. [incerto: pode dizer 2021]"

Não preencha dados, nomes ou números sem base. Não presuma raça, gênero, idade exata ou condição de saúde. Descreva faixa etária e traços visíveis como aparentes, só se importarem.

### 1.10 Não repita o áudio

Se a fala já diz, não descreva de novo. Exceção: para identificar quem fala ou o que aparece quando isso não fica claro pela fala.

## 2. Formato de cada entrada

Cada entrada em `02-audiodescricao.md` segue este molde.

```markdown
### [HH:MM:SS] Tipo do elemento

Descrição em frases curtas.

Relação com a fala: durante / antes / depois / sem fala.
```

Campos:

- **Timestamp:** `[HH:MM:SS]`, sempre com horas, mesmo em vídeos curtos (`[00:03:12]`).
- **Tipo do elemento:** slide, gráfico, tabela, diagrama, fórmula, código, tela de software, demonstração, animação, cena, texto na tela, videoclipe, inserção.
- **Descrição:** o conteúdo, seguindo os padrões abaixo.
- **Relação com a fala:** diz se a imagem acontece enquanto a pessoa fala (durante), antes de falar (antes), depois (depois) ou se não há fala (sem fala). Quando há fala sobre a imagem, anote em uma frase o que é dito, se isso ajudar a ligar as duas coisas.

Exemplo:

```markdown
### [00:04:35] Gráfico

Gráfico de linhas, título "Vendas por trimestre, 2024". ...

Relação com a fala: durante. A professora diz que o terceiro trimestre foi o melhor.
```

Uma entrada por mudança visual relevante. Não crie entradas para trocas sem informação (a mesma imagem parada, um corte sem novidade).

## 3. Padrões por elemento educacional

### 3.1 Slide

Título, estrutura (lista, colunas, imagem), texto na ordem de leitura, depois imagens e relações visuais. Diga o que mudou em relação ao slide anterior.

- Bom: "Slide 4, título "Ciclo da água". Duas colunas. À esquerda, lista com três itens: "Evaporação", "Condensação", "Precipitação". À direita, ilustração de nuvem sobre o mar."

### 3.2 Lista de tópicos

Use lista Markdown, preservando a ordem e os níveis.

- Bom:
  - "Causas"
    - "Desmatamento"
    - "Queimadas"
  - "Consequências"

Diga quando um item está destacado (negrito, cor, caixa).

### 3.3 Gráfico

Siga esta ordem:

1. Tipo (barras, linhas, pizza, dispersão).
2. Título.
3. Eixos, com rótulo, unidade e escala.
4. Séries e legenda, inclusive cores.
5. Valores lidos (máximo, mínimo, pontos de virada, rótulos de dados).
6. Tendência em uma frase.
7. Conclusão que o professor tira, em frase à parte.

Exemplo:

> Gráfico de barras, título "Matrículas por ano". Eixo horizontal: anos, de 2019 a 2023. Eixo vertical: milhares de alunos, de 0 a 500. Uma série, azul. Valores: 2019, 320; 2020, 290; 2021, 340; 2022, 410; 2023, 470. Tendência: queda em 2020 e alta contínua depois. O professor conclui que a retomada começou em 2021.

Se não der para ler um valor, use `[incerto: ...]`. Em gráficos densos, dê a conclusão principal e uma tabela com os dados lidos.

### 3.4 Tabela

Reproduza como tabela Markdown com linha de cabeçalho quando for legível. Antes da tabela, diga o número de linhas e colunas. Se a tabela for grande demais, descreva a estrutura e dê os dados mais relevantes.

```markdown
Tabela com 3 colunas e 3 linhas de dados.

| Planeta | Distância do Sol (milhões de km) | Luas |
| --- | --- | --- |
| Terra | 150 | 1 |
| Marte | 228 | 2 |
| Júpiter | 778 | 95 |
```

Diga se alguma célula tem destaque visual, por exemplo "a célula de Marte está em amarelo".

### 3.5 Diagrama e fluxograma

Diga o tipo, o ponto de partida e as conexões em ordem, em lista aninhada. Cor e formato só entram se carregam significado.

- Bom:
  - Fluxograma, começa em "Início".
    - "Início" leva a "O usuário está logado?".
      - Se sim, vai para "Mostrar painel".
      - Se não, vai para "Pedir senha". Daí volta para "O usuário está logado?".
    - "Mostrar painel" leva a "Fim".

### 3.6 Fórmula

Dê a notação legível e a leitura por extenso, sem ambiguidade de agrupamento. Informe fração, raiz, expoente, somatório, integral e limites.

- Notação: `(x^2 + 2x + 1) / (x - 3)`
- Leitura: "x ao quadrado mais 2x mais 1, tudo dividido por x menos 3."

Não resolva nem simplifique, a menos que a imagem mostre a resolução. Se o professor mostra passos, descreva cada passo.

### 3.7 Código

Bloco de código com a linguagem identificada, transcrito por inteiro e sem correções. Depois, diga em uma ou duas frases o que ele faz, se o professor explica. Indique destaques (linha selecionada, erro sublinhado).

````markdown
```python
def soma(a, b):
    return a + b
```

A função `soma` recebe dois números e devolve o resultado da soma. A linha do `return` está destacada em amarelo.
````

Se a linguagem for incerta, escreva `[incerto: parece Python]`. Trecho ilegível: marque com `[incerto: ...]`.

### 3.8 Tela de software

Diga o aplicativo e a janela, a região da tela (menu, painel lateral, área principal), o elemento em foco, seu estado (selecionado, desativado, erro) e o texto dos botões e campos. Depois de uma ação, diga o que mudou.

- Bom: "Editor de planilhas. Na barra superior, o botão "Salvar" está ativo. A célula B2, na área principal, está selecionada e contém "150"."

### 3.9 Demonstração passo a passo

Uma ação por frase, em ordem, com objeto, local e resultado.

- Ruim: "Ele faz as configurações."
- Bom: "Ele clica em "Arquivo", no canto superior esquerdo. Abre-se um menu. Ele escolhe "Salvar como". Aparece uma janela pedindo o nome do arquivo."

Descreva também o que o instrutor aponta com cursor ou laser.

### 3.10 Animação ou transição que carrega significado

Descreva só se mudar o sentido: uma seta que percorre um circuito, uma barra que cresce, uma peça que se encaixa. Ignore efeitos decorativos.

- Bom: "A seta vermelha percorre o fio da bateria até a lâmpada, que acende."

### 3.11 Imagem complexa em duas camadas

Mapas, esquemas anatômicos e infográficos recebem duas partes, separadas e identificadas:

- **Resumo:** o que é e a ideia principal, em até três frases.
- **Descrição detalhada:** o conteúdo por regiões, em ordem.

## 4. Padrões de entretenimento

### 4.1 Personagens na primeira aparição

Apresente o essencial: faixa etária aparente, traços marcantes, vestuário só se importar. Ordem sugerida: faixa etária, estatura e compleição, cabelo, traços marcantes, roupa. Não repita a ficha completa depois.

- Bom: "Uma mulher de uns 40 anos, alta, cabelo grisalho curto, de jaleco branco."

### 4.2 Cenário

Abra a cena pelo local e pelo momento, diga quem e quantos estão presentes e avise retornos ou mudanças no local.

- Bom: "Noite. Uma cozinha pequena. Três crianças estão sentadas à mesa."

### 4.3 Ação

Verbos específicos, ordem cronológica, sujeito claro.

| Evite | Prefira |
| --- | --- |
| Ele vai até a porta. | Ele corre até a porta. |
| Algo acontece com o carro. | O carro bate no poste e a frente amassa. |

### 4.4 Expressão física antes do rótulo

- "Os olhos arregalados, a boca aberta." Pode seguir "Ele parece assustado" só se o contexto deixar claro. Prefira não rotular quando duvidar.

### 4.5 Câmera e corte

Só quando mudam o sentido: câmera subjetiva (vemos pelos olhos do personagem), vista de cima que diminui alguém, flashback, mudança de local ou de tempo. Use frases simples, não jargão.

- Bom: "Corte para o dia seguinte. A mesma rua, agora vazia."

### 4.6 Acontecimentos simultâneos

Escolha uma ordem e deixe clara a simultaneidade.

- Bom: "Enquanto Ana fala ao telefone, atrás dela, no corredor, um homem de boné vermelho abre uma gaveta."

Dê prioridade ao que importa para a trama e não está no áudio.

### 4.7 Humor visual

Primeiro descreva o que se vê, na ordem em que se revela. Depois, se a graça depende de uma relação que se perderia, explique o mecanismo em uma frase, sem antecipar o desfecho.

- Bom: "O cão de óculos escuros caminha em direção à parede. Ele bate de frente e cai sentado. A graça está em ele agir como se enxergasse."

### 4.8 Videoclipe

Resuma o conceito visual no início, descreva a cena predominante, destaque mudanças relevantes e texto na tela. A letra funciona como fala e não é descrita.

### 4.9 Vídeo sem fala

A descrição carrega a narrativa sozinha. Use mais entradas, cada uma ligando a ação anterior à seguinte. Registre também sons visíveis importantes, como "o trovão faz o cachorro se esconder", quando só a imagem mostra isso.

### 4.10 Memes e inserções de criadores de conteúdo

Descreva a imagem do meme em uma ou duas frases, transcreva o texto entre aspas e diga a relação com o que vem antes. Efeitos de edição (zoom, flash, figurinhas) só se contribuem para o sentido.

- Bom: "Aparece o meme de um gato de terno olhando para uma tela. Texto: "Eu lendo o e-mail de segunda". A criadora ri."

### 4.11 Textos sobrepostos

Legendas de fala em outro idioma ou ilegíveis sem leitura: transcreva literalmente. Créditos iniciais: leia de forma corrida no começo ou deixe para o fim, se houver imagem importante ao mesmo tempo. Créditos finais: resuma os principais e diga que são créditos.

## 5. Profundidade proporcional

| Situação | Nível de detalhe |
| --- | --- |
| Vídeo curto e simples (até 3 min, poucas mudanças visuais) | Poucas entradas. Cena, personagens essenciais, texto na tela. |
| Vídeo médio com slides ou telas | Uma entrada por slide ou tela nova, com texto na íntegra. |
| Aula longa (mais de 30 min) | Priorize o que não está na fala: gráficos, fórmulas, código, esquemas. Uma tela estática vira uma só entrada. |
| Conteúdo infantil | Tom mais leve e menos detalhe. |

Se o usuário pedir versão curta, mantenha nesta ordem: 1) o que é essencial e não está no áudio, 2) o que se vê agora, 3) estilo e ambiente, 4) detalhe decorativo.

## 6. Evite

- Opinião, juízo estético, adivinhação de pensamento.
- Rótulo emocional sem pista visual.
- Eufemismo e sensacionalismo em cenas sensíveis.
- Spoiler e antecipação.
- Repetir o que o áudio já diz.
- Inventar texto ilegível, números ou nomes.
- Presumir raça, gênero, deficiência ou doença.
- Gírias, jargão de cinema sem necessidade e frases longas e aninhadas.
- Descrever em excesso o irrelevante (figurino em toda cena, cenário de passagem).
- Misturar tempos verbais ou nomes para o mesmo personagem.
- Use "pessoa cega" ou "pessoa com deficiência visual"; não use expressões que tratem a deficiência como algo que a pessoa carrega.

## 7. Checklist final de revisão

Antes de entregar, confira:

1. Tudo está no presente, em voz ativa e terceira pessoa?
2. Há alguma opinião ou adjetivo de juízo?
3. Cada rótulo emocional tem um gesto visível ao lado?
4. Há spoiler ou nome dito antes da obra revelar?
5. O mesmo personagem tem sempre o mesmo identificador?
6. O texto na tela está entre aspas, igual ao original, ou marcado como resumo ou ilegível?
7. Gráficos, tabelas e fórmulas têm os dados completos, não só a impressão geral?
8. Código tem linguagem identificada e transcrição integral?
9. Toda dúvida está marcada com `[incerto: ...]`?
10. Cada entrada tem timestamp `[HH:MM:SS]`, tipo e relação com a fala?
11. Algo repete o que já está na transcrição da fala?
12. A linguagem é simples, com frases curtas e termos corretos sobre deficiência?
