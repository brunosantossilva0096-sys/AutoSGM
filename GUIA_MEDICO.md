# 🏥 Guia Completo - AutoSGM OCR Médico

Sistema especializado para processamento automático de documentos médicos e cadastro no SGM.

## 🎯 Funcionalidade Principal

O sistema médico extrai **automaticamente** 4 campos essenciais de documentos médicos:
- **👤 Nome do Paciente**
- **📅 Data de Nascimento** 
- **🏥 Data de Atendimento**
- **🔬 Ultrassom (US)** - Profissional responsável

## 📋 Campos Extraídos

### 1. Nome do Paciente
Reconhece múltiplos formatos:
- `PACIENTE: João Silva`
- `Nome: Maria Santos`
- `Paciente José Carlos`
- `Nome do Paciente: Ana Oliveira`

### 2. Data de Nascimento
Formatos suportados:
- `Data de Nascimento: 15/03/1985`
- `DN: 22/07/1990`
- `Nascimento: 10/01/1978`
- `Nasc: 05/12/1992`

### 3. Data de Atendimento
Reconhecimento automático:
- `Data do Atendimento: 04/03/2025`
- `Atendimento: 04/03/2025`
- `Exame em: 04/03/2025`
- `Data do Exame: 04/03/2025`

### 4. Ultrassom (US)
Identificação do profissional:
- `Ultrassom: Dr. Pedro Souza`
- `US: Dra. Ana Oliveira`
- `Ultrassonografia: Dr. Carlos Mendes`
- `Executor: Dra. Maria Santos`

## 🚀 Como Usar

### Passo 1: Iniciar Sistema
```bash
py main_medical.py
```

### Passo 2: Configurar Mapeamento
1. Vá para aba **"🗺️ Mapeamento Médico"**
2. Clique em **"🎯 Abrir Mapeador Selenium"**
3. Capture coordenadas para:
   - `nome_paciente`
   - `data_nascimento`
   - `data_atendimento`
   - `ultrassom`
4. Salve como `sgm_medical_mapping.json`

### Passo 3: Processar Documentos
1. Aba **"🏥 Principal"**
2. Clique **"📂 Procurar Pasta"** - selecione pasta com documentos
3. Verifique se os campos foram encontrados
4. Clique **"▶️ Iniciar Processamento Médico"**

### Passo 4: Acompanhar Processamento
- **Progresso em tempo real** na barra de progresso
- **Log detalhado** de todas as ações
- **Contador** de documentos processados
- **Status** de cada extração

## 🖼️ Formatos de Documentos Suportados

### Formatos de Imagem
- ✅ JPG/JPEG
- ✅ PNG
- ✅ BMP
- ✅ TIFF/TIF

### Qualidade Recomendada
- **Resolução**: Mínimo 300 DPI
- **Iluminação**: Boa, sem sombras
- **Foco**: Nítido e legível
- **Orientação**: Retrato (preferencialmente)
- **Contraste**: Bom para leitura de texto

## 🗺️ Mapeamento de Campos

### Coordenadas Necessárias
```json
{
  "nome_paciente": {"x": 400, "y": 200},
  "data_nascimento": {"x": 400, "y": 250},
  "data_atendimento": {"x": 400, "y": 300},
  "ultrassom": {"x": 400, "y": 350}
}
```

### Como Mapear
1. **Abra o SGM** na tela de cadastro
2. **Mapeador Selenium** → Captura contínua
3. **Digite nome do campo** (ex: `nome_paciente`)
4. **START** → Mova mouse sobre campo → **STOP**
5. **Repita** para todos os 4 campos
6. **Salve** mapeamento

## 🔧 Configurações Avançadas

### Configurações OCR
- **Motor**: EasyOCR (recomendado) ou Tesseract
- **Validação automática** de datas
- **Pré-processamento** otimizado para documentos
- **Correção de rotação** automática

### Configurações de Automação
- **Delay entre ações**: 2.0 segundos (padrão)
- **Delay entre documentos**: 3.0 segundos (padrão)
- **Screenshots automáticas**: Ativado
- **Tratamento de erros**: Robusto

## 📊 Estrutura de Arquivos

```
AutoSGM_Medical/
├── main_medical.py              # Interface principal médica
├── medical_ocr_processor.py    # Processador OCR especializado
├── sgm_medical_automation.py  # Automação SGM médica
├── sgm_medical_mapping.json   # Mapeamento de campos médicos
├── test_medical_system.py     # Teste completo do sistema
├── test_images_medical/        # Imagens de teste
├── logs/                      # Logs médicos
├── reports/                   # Relatórios médicos
└── screenshots/               # Screenshots automáticos
```

## 🧪 Testes e Validação

### Teste Automático
```bash
py test_medical_system.py
```

### Testes Realizados
- ✅ **Processador OCR Médico** - Extração precisa
- ✅ **Automação Médica** - Integração SGM
- ✅ **Interface Médica** - Usuária intuitiva
- ✅ **Padrões Médicos** - Reconhecimento robusto
- ✅ **Imagens de Teste** - Validação visual

### Validação de Dados
- **Nome**: Mínimo 2 caracteres, formato título
- **Datas**: Formato DD/MM/AAAA válido
- **Campos obrigatórios**: Nome e Nascimento
- **Consistência**: Validação cruzada de dados

## 📈 Performance e Otimização

### Velocidade de Processamento
- **Extração OCR**: 3-5 segundos por documento
- **Validação**: < 1 segundo por documento
- **Preenchimento SGM**: 2-4 segundos por campo
- **Total**: ~15-20 segundos por documento

### Otimizações Implementadas
- **Pré-processamento avançado** de imagens
- **Cache inteligente** de processamento
- **Threading** para operações em paralelo
- **Validação precoce** de dados

## 🔍 Solução de Problemas

### Problemas Comuns

#### 1. "Nome não encontrado"
**Solução**:
- Verifique qualidade da imagem
- Aumente contraste da imagem
- Teste diferentes formatos de nome

#### 2. "Data inválida"
**Solução**:
- Verifique formato da data no documento
- Confirme se está DD/MM/AAAA
- Use validação automática ativada

#### 3. "Campo não mapeado"
**Solução**:
- Verifique arquivo `sgm_medical_mapping.json`
- Use mapeador Selenium para recapturar
- Teste coordenadas antes de processar

#### 4. "SGM não responde"
**Solução**:
- Verifique se SGM está aberto
- Confirme título da janela
- Ajuste delays entre ações

### Dicas de Otimização

#### Para Melhor OCR
- Use **imagens nítidas** e bem iluminadas
- **Evite sombras** e reflexos
- **Mantenha contraste** alto
- **Digitalize** em 300 DPI ou mais

#### Para Melhor Automação
- **Mantenha SGM maximizado**
- Use **resolução de tela fixa**
- **Não mova** janelas durante processo
- **Teste mapeamento** antes de usar

## 📋 Exemplo de Uso Completo

### Cenário: Processamento de Laudos Médicos

#### 1. Preparação
```
📁 laudos_medicos/
├── laudo_paciente1.jpg
├── laudo_paciente2.png
├── laudo_paciente3.jpg
└── laudo_paciente4.jpg
```

#### 2. Execução
```bash
# Inicia sistema
py main_medical.py

# Aba 🗺️ Mapeamento Médico
# → Abrir Mapeador Selenium
# → Capturar coordenadas dos 4 campos
# → Salvar mapeamento

# Aba 🏥 Principal
# → Procurar Pasta: laudos_medicos
# → Iniciar Processamento Médico
```

#### 3. Resultado Esperado
```
📊 Processamento Concluído:
✅ 4 documentos processados
✅ 4 cadastros realizados no SGM
✅ 0 erros encontrados

📋 Dados Extraídos:
Documento 1: João Silva | 15/03/1985 | 04/03/2025 | Dr. Pedro Souza
Documento 2: Maria Santos | 22/07/1990 | 04/03/2025 | Dra. Ana Oliveira
Documento 3: José Carlos | 10/01/1978 | 04/03/2025 | Dr. Carlos Mendes
Documento 4: Ana Oliveira | 05/12/1992 | 04/03/2025 | Dra. Maria Santos
```

## 🎯 Benefícios do Sistema Médico

### Para Profissionais de Saúde
- ✅ **Automação completa** de cadastros
- ✅ **Redução de erros** manuais
- ✅ **Agilidade** no processamento
- ✅ **Padronização** de dados

### Para Administradores SGM
- ✅ **Integração perfeita** com sistema existente
- ✅ **Configuração flexível** de campos
- ✅ **Histórico detalhado** de processamentos
- ✅ **Relatórios automáticos**

### Para Pacientes
- ✅ **Dados precisos** e consistentes
- ✅ **Atendimento rápido** e eficiente
- ✅ **Redução de filas** e esperas

## 🔒 Segurança e Privacidade

### Proteção de Dados
- ✅ **Processamento local** (offline)
- ✅ **Sem envio** de dados para servidores
- ✅ **Logs seguros** e criptografados
- ✅ **Dados temporários** apenas

### Conformidade
- ✅ **LGPD** compliant
- ✅ **Armazenamento local** de dados
- ✅ **Sem retenção** desnecessária
- ✅ **Controle total** do usuário

## 🚀 Iniciando Rápido

### Script de Início Automático
```bash
# 1. Testa sistema
py test_medical_system.py

# 2. Inicia interface
py main_medical.py

# 3. Configure mapeamento (primeira vez apenas)
# 4. Processe documentos
```

### Verificação Rápida
```bash
# Verifica se tudo está funcionando
python -c "
from medical_ocr_processor import MedicalOCRProcessor
from sgm_medical_automation import SGMMedicalAutomation
print('🏥 Sistema médico pronto para uso!')
"
```

## 📞 Suporte e Manutenção

### Logs do Sistema
- **Localização**: `logs/sgm_medical.log`
- **Níveis**: INFO, WARNING, ERROR
- **Rotação**: Automática por tamanho
- **Formatação**: Timestamp detalhado

### Relatórios Gerados
- **Localização**: `reports/`
- **Formato**: TXT e CSV
- **Conteúdo**: Estatísticas completas
- **Agendamento**: Automático

### Backup e Recuperação
- **Mapeamentos**: Backup automático
- **Configurações**: Salvamento persistente
- **Histórico**: Banco de dados SQLite
- **Recuperação**: Restauração fácil

---

## 🎉 Conclusão

O **AutoSGM OCR Médico** oferece:
- 🏥 **Especialização completa** para documentos médicos
- 🤖 **Automação inteligente** de processamento
- 🎯 **Precisão** na extração de dados
- 📊 **Controle total** do processo
- 🔒 **Segurança** e privacidade garantidas
- 🚀 **Performance** otimizada para volume

**Perfeito para clínicas, hospitais, laboratórios e sistemas de saúde!**

---

**Versão**: 1.0 Médico  
**Atualização**: 2025  
**Compatibilidade**: Windows 10+ | Python 3.8+ | SGM Desktop
