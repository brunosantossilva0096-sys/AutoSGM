# 🗺️ AutoSGM OCR Custom - Instruções Completas

Sistema de automação de cadastro no SGM com **mapeamento personalizado de campos** e extração de dados por OCR.

## 🎯 Funcionalidade Principal

O sistema permite que você **defina exatamente quais campos do SGM serão preenchidos** e **onde cada informação será inserida**, usando coordenadas precisas na tela.

## 📋 Passo a Passo Detalhado

### 1️⃣ Configurar o Mapeamento de Campos

#### A) Abrir o Mapeador
1. Execute o sistema principal: `py main_custom.py`
2. Vá para a aba **"🗺️ Mapeamento"**
3. Clique em **"🗺️ Abrir Mapeador de Campos"**

#### B) Mapear os Campos
1. **Abra o SGM** e vá até a tela de cadastro
2. No mapeador, digite o nome do campo (ex: `nome`, `cpf`, `data_nascimento`)
3. Clique em **"📸 Capturar Coordenada"**
4. **Mova o mouse** sobre o campo desejado no SGM
5. **Pressione ESPAÇO** para capturar a coordenada
6. Repita para todos os campos necessários

#### C) Campos Recomendados
```
nome              - Campo de nome completo
cpf               - Campo de CPF
rg                - Campo de RG
data_nascimento   - Campo de data de nascimento
endereco          - Campo de endereço
telefone          - Campo de telefone
email             - Campo de e-mail
matricula         - Campo de matrícula
cep               - Campo de CEP
```

#### D) Salvar o Mapeamento
1. Após mapear todos os campos, clique em **"💾 Salvar Mapeamento"**
2. Salve como `sgm_field_mapping.json`
3. Feche o mapeador

### 2️⃣ Preparar as Imagens

#### Formatos Suportados
- ✅ JPG/JPEG
- ✅ PNG
- ✅ BMP
- ✅ TIFF/TIF

#### Qualidade Recomendada
- **Resolução**: Mínimo 300 DPI
- **Iluminação**: Boa, sem sombras
- **Foco**: Nítido e legível
- **Orientação**: Retrato (preferencialmente)

#### Organização
```
pasta_imagens/
├── documento1.jpg
├── documento2.png
├── documento3.jpg
└── ...
```

### 3️⃣ Configurar e Executar

#### A) Configuração Inicial
1. Na aba **"⚙️ Configuração"**:
   - Configure o título da janela do SGM
   - Escolha o motor OCR (EasyOCR recomendado)
   - Ajuste os delays conforme necessário

#### B) Processamento
1. Na aba **"🏠 Principal"**:
   - Clique em **"📂 Procurar Pasta"** e selecione a pasta com imagens
   - Verifique se os campos mapeados aparecem como ✅
   - Ajuste os delays (recomendado: 2-3 segundos)
   - Clique em **"▶️ Iniciar Processamento"**

#### C) Acompanhamento
- **Progresso em tempo real** na barra de progresso
- **Log detalhado** de todas as ações
- **Screenshots automáticas** (se habilitado)
- **Contador** de imagens processadas

### 4️⃣ Visualização e Validação

#### A) Pré-visualização
1. Vá para aba **"👁️ Visualização"**
2. Navegue entre as imagens com **⬅️ Anterior** e **Próxima ➡️**
3. Clique em **"🔍 Extrair OCR"** para ver os dados extraídos
4. Verifique se os campos foram reconhecidos corretamente

#### B) Teste de Mapeamento
1. Na aba **"🗺️ Mapeamento"**, clique em **"🧪 Testar Mapeamento Atual"**
2. O sistema irá clicar em cada campo mapeado
3. Verifique se o foco vai para os campos corretos

## 🔧 Funcionalidades Avançadas

### Mapeamento Preciso
- **Coordenadas exatas** (X, Y) para cada campo
- **Teste individual** de cada campo
- **Validação automática** de mapeamento
- **Backup e restore** de mapeamentos

### OCR Inteligente
- **Pré-processamento** automático de imagens
- **Correção de rotação** e alinhamento
- **Melhoria de contraste** e nitidez
- **Validação automática** de CPF

### Automação Robusta
- **Retentativas automáticas** em caso de erro
- **Tratamento de exceções** detalhado
- **Logs completos** para depuração
- **Screenshots** automáticos em caso de erro

## 📊 Estrutura de Arquivos

```
AutoSGM_Custom/
├── main_custom.py              # Interface principal com mapeamento
├── field_mapper.py            # Ferramenta de captura de coordenadas
├── sgm_custom_automation.py  # Automação com mapeamento personalizado
├── sgm_ocr_custom.py        # Integração OCR + mapeamento
├── ocr_processor.py          # Processamento OCR (reutilizado)
├── sgm_field_mapping.json    # Arquivo de mapeamento (criado por você)
├── settings_custom.json      # Configurações personalizadas
├── screenshots/             # Screenshots automáticos
├── logs/                   # Logs do sistema
├── reports/                # Relatórios de processamento
└── processed_images/       # Imagens processadas
```

## 🛠️ Solução de Problemas

### Problemas Comuns

#### 1. "Nenhum campo mapeado encontrado"
**Solução**: 
- Use a aba **"🗺️ Mapeamento"** primeiro
- Clique em **"🗺️ Abrir Mapeador de Campos"**
- Mapeie pelo menos os campos obrigatórios (nome, cpf)

#### 2. "Campo não encontrado ao testar"
**Solução**:
- Verifique se o SGM está aberto na tela correta
- Capture as coordenadas novamente
- Verifique se a janela do SGM mudou de tamanho/posição

#### 3. "OCR não reconhece o texto"
**Solução**:
- Verifique a qualidade da imagem
- Use imagens com melhor iluminação
- Experimente o outro motor OCR (Tesseract)
- Ajuste o pré-processamento

#### 4. "Sistema clica no lugar errado"
**Solução**:
- Redefina as coordenadas do campo
- Verifique a resolução da tela
- Use o **"🧪 Testar Mapeamento"** para validar

### Dicas de Otimização

#### Para Melhor OCR
- Use imagens com **alta resolução**
- Garanta **boa iluminação**
- Evite **sombreamento**
- Use **contraste** adequado

#### Para Melhor Automação
- **Mantenha o SGM maximizado**
- Use **resolução de tela fixa**
- **Não mova** janelas durante o processo
- Use **delays adequados** (2-5 segundos)

## 📈 Performance

### Tempos de Processamento
- **Extração OCR**: 2-5 segundos por imagem
- **Preenchimento SGM**: 1-3 segundos por campo
- **Processamento total**: ~10-20 segundos por documento

### Capacidade
- **Processamento em lote**: Ilimitado
- **Campos mapeáveis**: Ilimitado
- **Histórico**: Armazenamento permanente

## 🔒 Segurança

### Privacidade
- ✅ **Processamento local** (offline)
- ✅ **Sem envio de dados** para servidores
- ✅ **Logs seguros** e limitados
- ✅ **Dados temporários** apenas

### Recomendações
- Mantenha o **mapeamento seguro**
- Faça **backup** dos arquivos de configuração
- Use em **ambiente controlado**

## 🚀 Iniciando Rápido

### Script de Início Rápido
```bash
# 1. Instale dependências (se ainda não fez)
py -m pip install -r requirements.txt

# 2. Execute o sistema principal
py main_custom.py

# 3. Configure o mapeamento (aba 🗺️)
# 4. Selecione pasta de imagens (aba 🏠)
# 5. Inicie processamento
```

### Verificação Rápida
```bash
# Teste se tudo está funcionando
py test_system.py
```

## 📞 Suporte

### Para Ajuda
1. **Verifique os logs** em `logs/sgm_ocr_custom.log`
2. **Teste o mapeamento** antes de processar em lote
3. **Comece com poucas imagens** para testar
4. **Use a visualização** para validar OCR

### Relatórios de Erro
Ao reportar problemas, inclua:
- **Screenshot** do erro
- **Arquivo de log** correspondente
- **Arquivo de mapeamento** usado
- **Exemplo de imagem** que causou o erro

---

## 🎉 Considerações Finais

O AutoSGM OCR Custom oferece:
- **Precisão total** no preenchimento de campos
- **Flexibilidade** para qualquer layout do SGM
- **Robustez** com tratamento de erros
- **Facilidade** de uso com interface intuitiva

**Perfeito para**: 
- Prefeituras e órgãos públicos
- Processamento em grande volume
- Redução de erros manuais
- Otimização de tempo

**Desenvolvido com ❤️ para automação governamental!**

---

**Versão**: 3.0 Custom Mapping  
**Atualização**: 2025  
**Compatibilidade**: Windows 10+ | Python 3.8+ | SGM Desktop
