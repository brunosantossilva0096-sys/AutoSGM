# 🤖 AutoSGM OCR - Sistema de Automação de Cadastro com Extração de Imagens

Sistema completo para automação de cadastros no SGM (Sistema de Gestão Municipal) utilizando OCR para extração automática de dados de imagens de documentos.

## 🎯 Funcionalidades Principais

### 📸 Processamento de Imagens (OCR)
- ✅ Extração automática de texto de imagens (JPG, PNG, BMP, TIFF)
- ✅ Suporte para EasyOCR e Tesseract OCR
- ✅ Pré-processamento avançado de imagens:
  - Correção automática de rotação
  - Ajuste de contraste e brilho
  - Redução de ruído
  - Binarização adaptativa
- ✅ Reconhecimento de texto em português

### 🔍 Extração Inteligente de Dados
- ✅ Identificação automática de campos:
  - Nome completo
  - CPF (com validação)
  - RG
  - Data de nascimento
  - Endereço e CEP
  - Telefone
  - E-mail
  - Matrícula
- ✅ Validação automática de CPF
- ✅ Correção manual opcional dos dados extraídos

### 🖥️ Automação do SGM
- ✅ Integração completa com o SGM desktop
- ✅ Detecção automática da janela do SGM
- ✅ Navegação automática pelos menus
- ✅ Preenchimento automático dos campos
- ✅ Salvamento automático dos cadastros
- ✅ Tratamento de erros e retentativas

### 📊 Interface e Controle
- ✅ Interface moderna com CustomTkinter
- ✅ Visualização prévia das imagens
- ✅ Pré-visualização dos dados extraídos
- ✅ Progresso em tempo real
- ✅ Sistema de logs detalhado
- ✅ Histórico completo com banco de dados SQLite

## 🚀 Instalação Rápida

### Método 1: Instalador Automático
```bash
# Execute o instalador automático
install.bat
```

### Método 2: Instalação Manual
1. **Pré-requisitos**:
   - Python 3.8 ou superior
   - Windows 10 ou superior
   - SGM instalado localmente
   - Tesseract OCR (recomendado)

2. **Instale as dependências**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Execute a aplicação**:
   ```bash
   python main_ocr.py
   ```

## 📖 Como Usar

### 1. Configuração Inicial
- Abra a aplicação
- Vá para a aba **"⚙️ Configuração"**
- Configure o título da janela do SGM
- Configure o caminho do executável do SGM
- Escolha o motor OCR (EasyOCR recomendado)

### 2. Processamento de Imagens
- Na aba **"🏠 Principal"**:
  1. Clique em **"📂 Procurar Pasta"** e selecione a pasta com as imagens
  2. Ajuste os delays conforme necessário (recomendado: 2-3 segundos)
  3. Opcional: Habilite **"Salvar Screenshots"** para depuração
  4. Clique em **"▶️ Iniciar Processamento"**

### 3. Visualização e Correção
- Use a aba **"👁️ Visualização"** para:
  - Visualizar as imagens antes do processamento
  - Pré-visualizar os dados extraídos pelo OCR
  - Navegar entre as imagens
  - Extrair OCR individualmente

### 4. Histórico e Relatórios
- Na aba **"📊 Histórico"**:
  - Visualize todos os processamentos anteriores
  - Exporte dados para CSV
  - Filtre por período ou status

## 📁 Estrutura do Projeto

```
AutoSGM_OCR/
├── main_ocr.py              # Interface principal com OCR
├── ocr_processor.py          # Módulo de processamento OCR
├── sgm_automation.py         # Módulo de automação do SGM
├── sgm_ocr_automation.py     # Integração OCR + SGM
├── config.ini               # Arquivo de configuração
├── requirements.txt         # Dependências Python
├── install.bat             # Instalador automático
├── build_exe.py            # Script para criar executável
├── README.md               # Documentação
├── screenshots/            # Capturas de tela automáticas
├── logs/                   # Logs do sistema
├── reports/                # Relatórios de processamento
├── processed_images/       # Imagens processadas
└── sgm_automation.db      # Banco de dados SQLite
```

## ⚙️ Configurações Detalhadas

### Configurações do OCR
```ini
[OCR_SETTINGS]
ocr_engine = easyocr          # easyocr ou tesseract
tesseract_path = C:\Program Files\Tesseract-OCR\tesseract.exe
validate_cpf = true          # Valida CPF automaticamente
manual_correction = false    # Permite correção manual
preprocess_images = true     # Aplica pré-processamento
```

### Configurações de Automação
```ini
[AUTOMATION_SETTINGS]
default_delay_actions = 2.0  # Delay entre ações (segundos)
default_delay_images = 3.0   # Delay entre imagens (segundos)
max_retries = 3              # Número máximo de retentativas
save_screenshots = true      # Salva screenshots automáticas
```

### Mapeamento de Campos
```ini
[FIELD_MAPPING]
nome_field = Nome
cpf_field = CPF
rg_field = RG
data_nascimento_field = Data Nascimento
endereco_field = Endereço
telefone_field = Telefone
email_field = E-mail
matricula_field = Matrícula
cep_field = CEP
```

## 🔧 Personalização Avançada

### Adicionando Novos Campos
1. Edite `config.ini` e adicione o novo campo em `[FIELD_MAPPING]`
2. Atualize `ocr_processor.py` no método `extract_structured_data()`
3. Adicione validação se necessário

### Melhorando o OCR
- Para documentos específicos, crie regras customizadas em `ocr_processor.py`
- Ajuste os padrões regex para melhor extração
- Configure pré-processamento específico por tipo de documento

### Adaptando a Outros Sistemas
- Modifique `sgm_automation.py` para outros sistemas desktop
- Ajuste os seletores de janela e campos
- Configure mapeamento específico do sistema

## 🐛 Solução de Problemas

### Erros Comuns

**1. "Python não encontrado"**
- Instale Python 3.8+ de https://www.python.org/downloads/
- Marque "Add Python to PATH" durante a instalação

**2. "Tesseract não encontrado"**
- Baixe em: https://github.com/UB-Mannheim/tesseract/wiki
- Instale com suporte ao português
- Verifique o caminho em `config.ini`

**3. "SGM não encontrado"**
- Verifique se o SGM está em execução
- Confirme o título exato da janela
- Ajuste o caminho do executável

**4. "OCR não reconhece texto"**
- Verifique a qualidade das imagens
- Experimente pré-processamento diferente
- Teste com o outro motor OCR

**5. "Campo não encontrado no SGM"**
- Verifique o mapeamento dos campos
- Use modo de coordenadas como fallback
- Verifique se a interface do SGM mudou

### Dicas de Depuração
1. Habilite screenshots automáticos
2. Verifique os logs em `logs/sgm_ocr.log`
3. Use a aba de visualização para testar OCR
4. Comece com poucas imagens para testar
5. Aumente os delays se houver erros

## 📊 Relatórios e Logs

### Logs em Tempo Real
- Todos os eventos são registrados na interface
- Log detalhado salvo em `logs/sgm_ocr.log`
- Níveis de log configuráveis

### Banco de Dados
- SQLite para armazenamento permanente
- Histórico completo de processamentos
- Exportação para CSV disponível

### Relatórios Automáticos
- Gerados após cada processamento
- Incluem estatísticas e detalhes
- Salvos automaticamente em `reports/`

## 🚀 Criando Executável

Para criar um arquivo `.exe` standalone:

```bash
python build_exe.py
```

Isso criará:
- `dist/AutoSGM_OCR.exe` - Executável principal
- `AutoSGM_OCR_Distribution/` - Pacote completo para distribuição

## 🔒 Segurança e Privacidade

- ✅ Nenhuma senha é armazenada
- ✅ Dados processados localmente (offline)
- ✅ Logs com informações limitadas
- ✅ Validação segura de CPF
- ✅ Tratamento seguro de dados pessoais

## � Performance

- **Processamento**: ~2-5 segundos por imagem
- **OCR**: Suporte a múltiplos motores
- **Memória**: Otimizado para grandes volumes
- **Confiabilidade**: Sistema robusto de retentativas

## 🤝 Suporte Técnico

### Para Suporte:
1. Verifique este README completo
2. Consulte os logs de erro
3. Teste com imagens de exemplo
4. Verifique configurações do SGM

### Contato e Contribuições:
- Reporte bugs através do GitHub
- Sugira melhorias e funcionalidades
- Contribua com o desenvolvimento

## 📝 Licença

Este projeto é desenvolvido para automação de processos administrativos municipais, visando otimizar o trabalho e reduzir erros manuais.

---

## 🎉 Considerações Finais

O AutoSGM OCR representa uma solução completa e profissional para automação de cadastros, combinando:
- **Tecnologia de ponta** em OCR
- **Integração robusta** com sistemas legados
- **Interface intuitiva** e moderna
- **Flexibilidade** e personalizabilidade
- **Confiabilidade** e tratamento de erros

**Desenvolvido com ❤️ para modernizar e otimizar processos municipais!**

---

**Versão**: 2.0 OCR  
**Atualização**: 2025  
**Compatibilidade**: Windows 10+ | Python 3.8+ | SGM Desktop
