# Registro de alterações

Todas as mudanças relevantes deste projeto são registradas neste arquivo. O formato segue o [Keep a Changelog](https://keepachangelog.com/pt-BR/1.1.0/).

## [1.1.0] - 2026-12-07

### Alterado

- O projeto passou a se chamar **Videlê** (vídeo + ler): a skill lê e interpreta o audiovisual e transforma o conteúdo em informação acessível, organizada e consultável. O nome técnico da skill e do repositório é `videle`, e o comando é `/videle`.
- A variável da biblioteca passou a ser `VIDELE_BIBLIOTECA`. O nome antigo, `APRENDER_COM_VIDEO_BIBLIOTECA`, continua aceito.
- A pasta de idiomas do OCR passou a ser `videle/tessdata`. A pasta antiga continua sendo lida se for a única existente.
- As pastas temporárias agora começam com `videle-`.

## [1.0.0] - 2026-12-07

Primeira versão pública.

### Adicionado

- Skill `aprender-com-video` para o Claude Code, com os modos educação e entretenimento.
- Classificação de links (`classificar_link.py`): reconhece plataformas públicas, ambientes educacionais, arquivos locais e serviços de streaming comercial, que são recusados.
- Orquestrador `processar.py`, com códigos de saída 0 (pronto), 3 (fora do escopo), 4 (inacessível sem login) e 5 (falha).
- Metadados e legendas por yt-dlp, sem cookies (`legendas.py`), com ordem de prioridade entre legenda oficial, legenda automática e transcrição local.
- Transcrição local com faster-whisper (`transcrever.py`), com marcação de trechos de baixa confiança.
- Extração de quadros-chave por mudança de cena e intervalo máximo, com remoção de quadros repetidos e mosaicos (`quadros.py`).
- OCR opcional com Tesseract (`ocr.py`), com pasta de idiomas do usuário para o português.
- Linha do tempo e segmentos de análise (`linha_do_tempo.py`).
- Mapa local de som e silêncio (`som.py`), para distinguir silêncio de música, tons e ruídos sem fala.
- Arquivo `requirements.txt` com as versões testadas.
- Organização da Biblioteca Audiovisual (`biblioteca.py`), com aviso para pastas sincronizadas com a nuvem e variável `APRENDER_COM_VIDEO_BIBLIOTECA`.
- Limpeza segura da pasta de trabalho (`limpar.py`).
- Verificação do ambiente (`verificar_ambiente.py`).
- Manuais de audiodescrição e referências normativas, e auditoria de ferramentas e projetos de referência.
- Documentação: README, SECURITY, PRIVACY, guias de instalação, utilização e limitações, arquitetura e orientações de segurança para o Claude.

### Correções feitas nos testes com vídeos reais

- Nova tentativa de download e motivo do erro registrado sem endereços; código 5 quando não há nada a analisar.
- Deduplicação de quadros que preserva objetos pequenos em movimento e marca cenas paradas.
- Horários da transcrição local por palavra, com divisão em pausas longas.
- Caracterização simples do som sem fala (tom, música ou ruído).
- Categoria `Musica-e-Videoclipes` e regra para não reproduzir letras de músicas.
- Chrome DevTools MCP testado e documentado como alternativa ao Playwright MCP.
- Instalador do português para o OCR (`instalacao/instalar_portugues_ocr.py`), com SHA-256 conferido.
- Uso automático do Node.js como ambiente JavaScript do yt-dlp quando o Deno não está instalado.

### Observações

- Licença MIT.
- Testes de segurança e integridade (`evals/testes/`) e verificador de publicação (`evals/ferramentas/verificar_publicacao.py`).
- Publicação condicionada à revisão dos testes de privacidade e da documentação.
- Testada em Windows 11. macOS e Linux não foram testados.
