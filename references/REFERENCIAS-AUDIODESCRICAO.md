# Referências de audiodescrição da skill videle

Este documento registra de onde vêm as regras de audiodescrição (AD) da skill, como cada fonte foi lida e quais decisões foram tomadas quando as fontes divergem. Serve a quem mantém ou audita a skill. O manual que o Claude usa na hora de escrever está em `PADROES-DE-AUDIODESCRICAO.md`.

Todas as fontes foram consultadas em 2026-12-07. O conteúdo abaixo é paráfrase. Citações são curtas e atribuídas.

## 1. Fontes consultadas

### 1.1 W3C WAI: Making Audio and Video Media Accessible

- **Instituição:** World Wide Web Consortium (W3C), Web Accessibility Initiative (WAI).
- **Endereço oficial:** [W3C WAI, Making Audio and Video Media Accessible](https://www.w3.org/WAI/media/av/)
- **Consulta:** 2026-12-07.
- **Como foi lida:** por resumo automático da página (ferramenta WebFetch). Não é leitura integral do texto.

Princípios fundamentais:

- Pensar a acessibilidade já no planejamento, no roteiro e no storyboard. Corrigir depois custa mais e funciona pior.
- A descrição visual deve cobrir o que quem não vê a imagem perde, inclusive gráficos, tabelas e texto na tela.

Boas práticas identificadas:

- Audiodescrição, legendas e transcrição descritiva (fala mais descrição visual).
- A transcrição descritiva é indispensável para pessoas surdocegas.
- Players que ofereçam esses recursos e áudio de fundo baixo.

### 1.2 W3C WAI: Description of Visual Information

- **Instituição:** W3C WAI.
- **Endereço oficial:** [W3C WAI, Description of Visual Information](https://www.w3.org/WAI/media/av/description/)
- **Consulta:** 2026-12-07.
- **Como foi lida:** por resumo automático, em duas consultas (a página e a seção sobre descrição estendida). Não é leitura integral.

Princípios fundamentais:

- Transmitir o que é visual e necessário para entender o conteúdo. Não se aplica a conteúdo só de áudio.
- Quando o vídeo mostra só uma pessoa falando, sem informação visual relevante, a descrição pode ser dispensada.
- Nas diretrizes WCAG, para vídeo pré-gravado, a descrição ou transcrição descritiva é nível A, a audiodescrição é nível AA e a descrição estendida é nível AAA.

Boas práticas identificadas:

- Descrever o que importa para a mensagem, sem tentar dizer tudo e sem repetir o que já se ouve.
- Texto objetivo, sem interpretação nem julgamento, no presente, em voz ativa e terceira pessoa.
- Incluir o texto na tela (títulos, links, e-mails, nomes de palestrantes, slides). A literalidade não é exigida, desde que toda a informação esteja disponível.
- Descrição estendida serve quando as pausas do áudio não comportam a descrição. A transcrição descritiva em texto é a alternativa.

### 1.3 DCMP: Description Key (página principal)

- **Instituição:** Described and Captioned Media Program (DCMP), Estados Unidos. Os guias foram desenvolvidos originalmente com a American Foundation for the Blind, a partir de revisão de literatura.
- **Endereço oficial:** [DCMP, Description Key](https://dcmp.org/learn/descriptionkey)
- **Consulta:** 2026-12-07.
- **Como foi lida:** por resumo automático. A página é um índice com introdução, então traz pouco conteúdo normativo por si só.

Princípio central: a descrição dá acesso à informação visual a pessoas com deficiência visual e também melhora a compreensão e a retenção de outros públicos.

Limite importante: a partir desta página não localizei subpáginas específicas para conteúdo educacional nem para matemática e STEM. Nada foi inventado sobre elas.

### 1.4 DCMP: How to Describe

- **Instituição:** DCMP.
- **Endereço oficial:** [DCMP, Description Key: How to Describe](https://dcmp.org/learn/617-description-key---how-to-describe)
- **Consulta:** 2026-12-07.
- **Como foi lida:** por resumo automático.

Princípios fundamentais:

- Neutralidade: sem interpretação pessoal, censura ou comentário.
- Presente, voz ativa, terceira pessoa. Primeira pessoa só se o programa fala diretamente ao público.
- Nomear antes de definir. Usar "o/a" para o que já foi citado e "um/uma" para o que é novo. Pronomes só quando a referência é clara.

Boas práticas identificadas:

- Referências espaciais (frente, atrás, esquerda, direita, relógio, pontos cardeais).
- Formas e tamanhos por comparação com objetos familiares.
- Texto na tela: estabelecer um padrão de anúncio e ler legendas de fala literalmente.
- Descrever perto da ação. Com pouco tempo, priorizar o que está na tela e é essencial.
- Deixar silêncio e som ambiente. Não cobrir diálogo nem som essencial. Tratar letra de música como diálogo.
- Descrever a fonte de sons não reconhecíveis.
- Linguagem clara, concisa e precisa. Informar o título do programa.

### 1.5 DCMP: What to Describe

- **Instituição:** DCMP.
- **Endereço oficial:** [DCMP, Description Key: What to Describe](https://dcmp.org/learn/618-description-key---what-to-describe)
- **Consulta:** 2026-12-07 (fonte além da lista inicial de pesquisa).
- **Como foi lida:** por resumo automático.

Princípios fundamentais:

- Priorizar o que é necessário aos objetivos de aprendizagem e o que não está claro no áudio.
- Ir do contexto aos detalhes: estilo, cenário, época, vestuário, objetos.

Boas práticas identificadas:

- Mesmo nome para o personagem recorrente. Sem nome, usar a característica física mais marcante.
- Descrever gestos e traços visíveis sem dizer o que supostamente significam emocionalmente.
- Não presumir raça. Usar cores básicas.
- Sinalizar mudança de cena e passagem do tempo pelos sinais visuais, sem interpretar sem evidência.
- Quando possível, dar a descrição antes do trecho a que ela se refere.

Limite: esta página não trata especificamente de texto em tela, créditos, gráficos ou matemática.

### 1.6 Ministério da Cultura: Guia para Produções Audiovisuais Acessíveis (2016)

- **Instituição:** Ministério da Cultura (MinC), Brasil. Publicado na Biblioteca Cultura Viva, no portal gov.br. A página indica licença CC BY-ND 3.0.
- **Endereço oficial:** [MinC, Guia para Produções Audiovisuais Acessíveis com Audiodescrição das Imagens (2016), PDF no portal gov.br](https://www.gov.br/culturaviva/pt-br/biblioteca-cultura-viva/documentos-e-publicacoes/documentos/minc-guia-para-producoes-audiovisuais-acessiveis-com-audiodescricao-das-imagens-2016.pdf/view)
- **Consulta:** 2026-12-07.
- **Como foi lida:** a ferramenta WebFetch não extraiu texto do PDF. O PDF (80 páginas) foi baixado e o texto, extraído localmente. Foi lido na íntegra o item 3, sobre audiodescrição. As seções sobre legenda para surdos e janela de Libras não foram lidas em detalhe.

Princípios fundamentais:

- As orientações vêm de pesquisas e testes de recepção com pessoas com deficiência visual.
- Linguagem objetiva, simples, sucinta e ainda assim vívida, no presente do indicativo, sem gíria nem termos chulos.
- Adjetivos e advérbios expressam estados e emoções amplamente reconhecíveis, sem valoração subjetiva de quem descreve.
- Verbos específicos para a maneira da ação (pular, saltar, saltitar).
- Cores devem ser nomeadas, porque muitas pessoas cegas têm ou tiveram memória de cor e ela tem significado sociocultural.

Boas práticas identificadas:

- Inserir a AD entre os diálogos, sem cobrir som ou música relevantes. Sobrepor só quando a informação visual pesa mais que a falada para o enredo. Pode-se deslocar levemente a descrição no tempo, sem antecipar fatos.
- Personagens: ordem sugerida de gênero, faixa etária, etnia, cor da pele, estatura, compleição, olhos, cabelos e traços marcantes, só na medida em que contribuem para a cena. Figurino das peças maiores para as menores, depois acessórios.
- Estados emocionais: admite descrever o gesto que leva à inferência e, havendo tempo, gesto mais significado. Alerta que o gesto puro às vezes não é entendido. Cenas românticas ou sexuais são descritas à medida que ocorrem, sem resumo eufemístico.
- Nomeação: personagens recebem nome quando a narrativa os nomeia. Em cenas com muitos personagens ou em séries, pode valer apresentar os nomes cedo, ponderando o risco de quebrar suspense.
- Ambiente e tempo: iniciar pela mudança de local, dizer quem e quantos estão em cena, avisar retornos e anunciar mudanças de tempo (dia, madrugada, flashback).
- Planos e câmera: usar o enquadramento para decidir o nível de detalhe e explicitar quando ele altera o sentido (vista de cima, de baixo, câmera subjetiva).
- Elementos verbais: ler créditos, textos, títulos, legendas e intertítulos. Créditos iniciais sobre imagens importantes são lidos de forma corrida no início ou deixados para o final.
- Sons: identificar a fonte do som, não o som genérico.
- Séries: fichas de personagens e ambientes evitam repetir descrições longas.
- Público infantil: tom lúdico, sem sobrecarga de informação.

## 2. Critérios adotados pela skill

Cada critério é verificável olhando o texto produzido.

1. Todo texto de AD usa presente do indicativo, voz ativa e terceira pessoa.
2. Nenhuma frase traz juízo de valor ou opinião de quem descreve ("belo", "estranho", "engraçado"), salvo quando a palavra está escrita na imagem.
3. A emoção só é nomeada quando a pista visual a torna inequívoca. Sem essa pista, descreve-se a expressão física, sem rótulo.
4. Quando há rótulo emocional, o gesto ou a expressão que o sustenta aparece junto (exemplo: "chora, as mãos cobrindo o rosto").
5. Violência, nudez e sexo são descritos na ordem em que ocorrem, com vocabulário neutro e preciso, sem eufemismo e sem omissão.
6. Nada é adiantado em relação ao que a imagem já mostrou. O nome ou a identidade de um personagem só aparece depois de dito na obra, salvo decisão explícita justificada por clareza.
7. Cada personagem tem um único nome ou epíteto de referência, mantido do início ao fim. A troca para o nome real é avisada uma vez.
8. Texto visível na tela é transcrito literalmente entre aspas ou resumido com indicação de resumo. Texto ilegível é declarado como tal.
9. Cada descrição segue do geral ao específico: local ou contexto, quem está em cena, ação principal, detalhes.
10. Cores relevantes são nomeadas com cores básicas. Posições usam referências espaciais explícitas.
11. Gráficos informam tipo, título, eixos com unidade, séries, tendência em uma frase e valores relevantes. Tabelas informam dimensões, cabeçalhos e dados.
12. Fluxogramas e diagramas são descritos em ordem lógica de leitura, com início, conexões, decisões e fim.
13. Fórmulas têm leitura por extenso sem ambiguidade de agrupamento, além da notação legível.
14. Código visível é transcrito integralmente com a linguagem indicada. Telas de software informam janela, região, elemento em foco, estado e texto dos controles.
15. Demonstrações passo a passo usam uma ação por frase, em ordem, com objeto, local e resultado visível.
16. Imagens complexas recebem duas camadas: resumo curto e descrição detalhada separada e identificada.
17. Em mudança de cena, local ou tempo, a primeira frase situa o novo contexto.
18. Não se presume raça, gênero, idade exata ou condição de saúde. O que é visível é descrito como aparente e só se for relevante.
19. Não se repete o que o áudio, a legenda ou o texto da obra já informam, exceto para identificar quem fala ou o que aparece.
20. Incertezas são marcadas no formato `[incerto: ...]`, nunca preenchidas com palpite.
21. A terminologia é "pessoa cega" ou "pessoa com deficiência visual". Expressões que tratam a deficiência como algo que a pessoa carrega não aparecem em nenhuma saída.

## 3. Recomendações para conteúdos educacionais

- Priorizar o que serve ao objetivo de aprendizagem e que o professor não diz em voz alta.
- Dar ao leitor o dado, não só a impressão. Gráficos e tabelas devem ter valores, não apenas "o gráfico sobe".
- Registrar a conclusão que o professor tira de um gráfico ou esquema, separada do que se vê.
- Em imagens complexas, oferecer resumo e depois detalhe, para que a pessoa possa pular o detalhe.
- Não resolver nem simplificar fórmulas, a menos que a imagem mostre a resolução.
- Não explicar código por conta própria. Registrar o que o código faz apenas quando o professor o explica ou o pedido do usuário inclui isso.
- Manter a ordem de leitura de slides e telas, e dizer o que mudou entre um quadro e o seguinte.

## 4. Recomendações para entretenimento

- Apresentar cada personagem na primeira aparição com poucos traços marcantes. Não repetir a descrição completa depois.
- Descrever a expressão física antes de rotular a emoção.
- Abrir cada cena pelo local e pelo momento, dizer quem está presente e avisar retornos.
- Explicar o mecanismo de uma piada visual somente depois de descrever o que se vê, e sem antecipar o desfecho.
- Em videoclipes, resumir o conceito visual, destacar mudanças e texto na tela. A letra tem o tratamento de fala e não é descrita.
- Para público infantil, usar tom mais leve e menos densidade.
- Evitar spoilers: usar a descrição física até que a obra diga o nome ou a relação.

## 5. Divergências entre fontes e decisão adotada

| Tema | O que diz cada fonte | Decisão da skill |
| --- | --- | --- |
| Nomear emoções | O guia do MinC aceita descrever o gesto e também o significado, e admite só o significado se faltar tempo. O DCMP pede descrever gestos e traços sem dizer o que significam emocionalmente. | Posição intermediária. Descrever primeiro o gesto. Rotular a emoção só quando a pista visual é inequívoca, e sempre junto do gesto. Em AD escrita não há falta de tempo, então o gesto nunca é suprimido. |
| Nomear personagens antes da obra | O MinC admite apresentar nomes cedo em cenas cheias e em séries, avaliando o suspense. O DCMP usa a característica física até o nome aparecer. | Regra padrão do DCMP. Antecipar o nome só com justificativa de clareza, registrada na própria entrada. |
| Descrever raça e cor da pele | O MinC inclui etnia e cor da pele na ordem sugerida. O DCMP orienta a não presumir raça. | Descrever só traços visíveis, como aparentes e quando relevantes. Não afirmar raça ou etnia. |
| Cobertura de diálogo | As fontes tratam de AD em áudio, que não pode cobrir fala. Em texto não há esse limite. | A relação com a fala é registrada na entrada (antes, durante, depois), sem restrição de tempo. |
| Nível de detalhe | O W3C pede só o que importa. O MinC aceita detalhes do figurino e do ambiente quando contribuem. | Priorizar o essencial à mensagem. Detalhe extra só quando contribui para a cena ou o objetivo de estudo. |
| Literalidade do texto na tela | O W3C aceita resumo desde que a informação esteja toda disponível. O DCMP pede leitura literal de legendas. | Transcrever literalmente textos curtos e dados. Resumir textos longos, indicando que é resumo. |

## 6. Limitações desta síntese

- As páginas do W3C e do DCMP foram lidas por resumo automático, não no texto integral. Detalhes finos podem ter se perdido.
- Do guia do MinC, só o item sobre audiodescrição foi lido na íntegra, e o texto vem de extração automática do PDF, sujeita a erros de formatação.
- Não foram localizadas orientações específicas do DCMP para conteúdo educacional ou STEM. As regras para gráficos, tabelas, fórmulas, código e telas de software são extensões dos princípios gerais das três fontes e de boas práticas de acessibilidade. Não são citações delas.
- O MinC trata de produções audiovisuais com AD em áudio. A adaptação para AD em texto (sem limite de pausas, com marcação de tempo) é decisão desta skill.
- As regras não foram validadas com pessoas cegas usuárias de leitor de tela. Recomenda-se esse teste antes de tratar os critérios como definitivos.
- As fontes podem ter mudado desde 2026-12-07.
