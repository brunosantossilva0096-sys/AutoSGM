# ⚡ Guia Completo - Power Automate SGM

Sistema de automação visual idêntico ao Power Automate da Microsoft com processamento de imagens integrado para documentos médicos.

## 🎯 Visão Geral

O **Power Automate SGM** é uma plataforma de automação visual que permite criar fluxos de trabalho complexos através de uma interface intuitiva drag-and-drop, com processamento completo de imagens para extração de dados médicos e integração total com o SGM.

### 🌟 Características Principais

- **🎨 Interface Visual** - Idêntica ao Power Automate da Microsoft
- **🖼️ Processamento de Imagens** - OCR integrado para documentos médicos
- **🏥 Extração Médica** - Nome, Nascimento, Atendimento, Ultrassom
- **🔗 Conexões Visuais** - Arraste e conecte nós facilmente
- **⚙️ Propriedades Dinâmicas** - Configure cada ação individualmente
- **🚀 Execução em Tempo Real** - Acompanhe cada passo do fluxo
- **💾 Persistência** - Salve e compartilhe seus fluxos
- **📊 Logs Detalhados** - Monitoramento completo da execução

## 🚀 Como Usar

### Passo 1: Iniciar o Sistema
```bash
py power_automate_sgm.py
```

### Passo 2: Criar Novo Fluxo
1. **➕ Novo** - Clique no menu lateral
2. **Nome do Fluxo** - Digite um nome descritivo
3. **Canvas** - Área de trabalho aparecerá vazia

### Passo 3: Adicionar Ações
1. **Expanda Categorias** no menu lateral:
   - ⚡ **Gatilhos** - Início do fluxo
   - 🔄 **Processamento** - Manipulação de dados
   - 🏥 **SGM** - Integração com sistema
   - 🎮 **Controle** - Lógica e fluxo

2. **Clique na Ação** desejada para adicionar ao canvas

### Passo 4: Configurar Ações
1. **Selecione o Nó** clicando nele
2. **Painel Direito** mostra propriedades
3. **Configure** parâmetros específicos
4. **💾 Salve** as configurações

### Passo 5: Conectar Nós
1. **Clique Direito** no nó de origem
2. **➕ Adicionar Conexão**
3. **Clique** no nó de destino
4. **Seta azul** mostra a conexão

### Passo 6: Executar Fluxo
1. **▶️ Executar** na barra superior
2. **Acompanhe** execução em tempo real
3. **Logs** mostram cada passo
4. **Progresso** visual da execução

## 📋 Categorias de Ações

### ⚡ Gatilhos (Triggers)
Iniciam o fluxo automaticamente ou manualmente:

#### 📁 Arquivo Criado
- **Função**: Monitora pasta e dispara quando arquivo é criado
- **Configuração**: Caminho da pasta, padrão do arquivo
- **Uso**: Automatizar processamento ao receber novos documentos

#### ⏰ Agendado
- **Função**: Executa em horários programados
- **Configuração**: Frequência (minutos/horas/dias), horário
- **Uso**: Processamentos batch, backups, relatórios

#### 🖼️ Imagem Processada
- **Função**: Dispara após processamento de imagem
- **Configuração**: Tipo de processamento
- **Uso**: Cadeias de processamento complexas

#### 🔔 Manual
- **Função**: Inicia manualmente pelo usuário
- **Configuração**: Nenhuma
- **Uso**: Testes, execuções sob demanda

### 🔄 Processamento
Manipulação e transformação de dados:

#### 🖼️ Ler Imagem
- **Função**: Carrega e processa imagem
- **Configuração**: 
  - Fonte: Arquivo único, pasta, câmera
  - Caminho: Local da imagem/pasta
  - Preview: Visualização da imagem
- **Uso**: Início do processamento OCR

#### 🏥 Extrair Dados Médicos
- **Função**: OCR especializado para documentos médicos
- **Configuração**:
  - Campos: Nome, Nascimento, Atendimento, Ultrassom
  - Motor OCR: EasyOCR ou Tesseract
- **Uso**: Extração inteligente de dados médicos

#### 📝 Validar Dados
- **Função**: Validação de dados extraídos
- **Configuração**: Regras de validação por campo
- **Uso**: Garantir qualidade dos dados

#### 🔄 Transformar
- **Função**: Transformação e formatação de dados
- **Configuração**:
  - Normalizar datas
  - Formatar nomes
  - Adicionar timestamps
- **Uso**: Preparar dados para SGM

### 🏥 SGM
Integração completa com o sistema SGM:

#### 🔗 Conectar SGM
- **Função**: Estabelece conexão com SGM
- **Configuração**: Título da janela SGM
- **Uso**: Preparar integração

#### 📝 Preencher Formulário
- **Função**: Preenche campos no SGM
- **Configuração**: Arquivo de mapeamento
- **Uso**: Automação de cadastros

#### 💾 Salvar Cadastro
- **Função**: Salva dados no SGM
- **Configuração**: Nenhuma
- **Uso**: Finalizar cadastro

#### 🧪 Testar Conexão
- **Função**: Testa comunicação com SGM
- **Configuração**: Nenhuma
- **Uso**: Verificar integração

### 🎮 Controle
Lógica de fluxo e controle:

#### ⏸️ Esperar
- **Função**: Pausa a execução
- **Configuração**: Segundos, tipo de espera
- **Uso**: Sincronização, delays

#### 🔄 Repetir
- **Função**: Loop de repetição
- **Configuração**: Número de iterações, tipo
- **Uso**: Processamento em lote

#### ❓ Condição
- **Função**: Desvio condicional
- **Configuração**: Tipo de condição, expressão
- **Uso**: Lógica de negócio

#### 📧 Notificar
- **Função**: Envio de notificações
- **Configuração**: Tipo (log/desktop/email), mensagem
- **Uso**: Alertas, confirmações

## 🎨 Interface Power Automate

### Layout Principal
```
┌─────────────────────────────────────────────────────────────┐
│ ⚡ Power Automate SGM           [Exportar] [Importar] [Sync] │
├─────────────────────────────────────────────────────────────┤
│ ┌─────────────┐ ┌─────────────────────────┐ ┌─────────────┐ │
│ │   MENU      │ │       CANVAS            │ │ PROPRIEDADES│ │
│ │   LATERAL   │ │    (Fluxo Visual)       │ │   (Nó Atual) │ │
│ │             │ │                         │ │             │ │
│ │ 🔄 Meus     │ │   [Nó1] → [Nó2] → [Nó3] │ │ 🔧 Config   │ │
│ │ Fluxos      │ │                         │ │ 📝 Detalhes │ │
│ │             │ │   Grid: 20px             │ │ 🧪 Testar   │ │
│ │ ⚡ Gatilhos  │ │                         │ │ 🗑️ Excluir  │ │
│ │ 🔄 Process  │ │   Zoom: 100%            │ │ 📋 Duplicar │ │
│ │ 🏥 SGM      │ │                         │ │             │ │
│ │ 🎮 Controle │ │                         │ │             │ │
│ │             │ │                         │ │             │ │
│ └─────────────┘ └─────────────────────────┘ └─────────────┘ │
├─────────────────────────────────────────────────────────────┤
│ 🚀 Executar | ⏹️ Parar | 🔍 Validar | 📊 Estatísticas    │
└─────────────────────────────────────────────────────────────┘
```

### Menu Lateral
- **🔄 Meus Fluxos**: Lista de fluxos salvos
- **⚡ Gatilhos**: Ações de início
- **🔄 Processamento**: Manipulação de dados
- **🏥 SGM**: Integração sistema
- **🎮 Controle**: Lógica e fluxo

### Canvas de Fluxo
- **Grid**: Alinhamento visual (20px)
- **Nós**: Arrastáveis, redimensionáveis
- **Conexões**: Setas direcionais
- **Zoom**: 50% a 150%
- **Auto Layout**: Organização automática

### Painel de Propriedades
- **Dinâmico**: Muda conforme tipo de nó
- **Configurações**: Específicas por ação
- **Teste**: Execução individual
- **Ações**: Excluir, duplicar, testar

## 🖼️ Processamento de Imagens Integrado

### Fluxo Típico de Imagem
```
📁 Arquivo Criado → 🖼️ Ler Imagem → 🏥 Extrair Dados → 📝 Validar → 🏥 SGM
```

### Configuração de Leitura
- **Fonte**: Arquivo único ou pasta
- **Formatos**: JPG, PNG, BMP, TIFF
- **Preview**: Visualização imediata
- **Validação**: Verificação de integridade

### Extração Médica
- **Campos**: Nome, Nascimento, Atendimento, Ultrassom
- **OCR**: EasyOCR (recomendado) ou Tesseract
- **Validação**: Formato e consistência
- **Transformação**: Normalização automática

### Integração SGM
- **Mapeamento**: Configuração visual de campos
- **Preenchimento**: Automático e validado
- **Salvamento**: Com confirmação
- **Teste**: Validação de conexão

## 🚀 Exemplos de Fluxos

### Fluxo 1: Processamento Manual
```
🔔 Manual → 🖼️ Ler Imagem → 🏥 Extrair Dados → 📝 Validar → 🔗 Conectar SGM → 📝 Preencher → 💾 Salvar → 📧 Notificar
```

### Fluxo 2: Monitoramento de Pasta
```
📁 Arquivo Criado → 🖼️ Ler Imagem → 🏥 Extrair Dados → 🔄 Transformar → 🏥 Preencher SGM → 📧 Notificar Sucesso
```

### Fluxo 3: Processamento em Lote
```
⏰ Agendado → 🔄 Repetir (10x) → 🖼️ Ler Imagem → 🏥 Extrair Dados → ❓ Validar? → 🏥 Preencher SGM → 📧 Relatório
```

### Fluxo 4: Validação Avançada
```
🔔 Manual → 🖼️ Ler Imagem → 🏥 Extrair Dados → 📝 Validar → ❓ Dados OK? → 
├── ✅ Sim: 🔗 Conectar SGM → 📝 Preencher → 💾 Salvar
└── ❌ Não: 📧 Notificar Erro → ⏸️ Esperar → 🔄 Tentar Novamente
```

## ⚙️ Configurações Avançadas

### Propriedades por Tipo de Nó

#### 🖼️ Ler Imagem
```json
{
  "source": "folder",
  "path": "C:/documentos/medicos",
  "file_pattern": "*.jpg",
  "preview": true,
  "validate_format": true
}
```

#### 🏥 Extrair Dados Médicos
```json
{
  "extract_nome_paciente": true,
  "extract_data_nascimento": true,
  "extract_data_atendimento": true,
  "extract_ultrassom": true,
  "ocr_engine": "easyocr",
  "confidence_threshold": 0.8
}
```

#### 📝 Validar Dados
```json
{
  "required_fields": ["nome_paciente", "data_nascimento"],
  "date_format": "DD/MM/YYYY",
  "name_min_length": 2,
  "strict_validation": true
}
```

#### ⏰ Agendado
```json
{
  "frequency": "daily",
  "time": "09:00",
  "timezone": "America/Sao_Paulo",
  "retry_on_fail": true
}
```

### Configurações Globais
- **Theme**: Light/Dark (Power Automate style)
- **Auto-save**: Salvar automático a cada 30 segundos
- **Grid**: Visibilidade e tamanho
- **Zoom**: Nível padrão
- **Logs**: Nível de detalhamento

## 📊 Monitoramento e Logs

### Execução em Tempo Real
- **Status**: Idle → Running → Success/Error
- **Progresso**: Barra visual e percentual
- **Nó Atual**: Destaque visual durante execução
- **Logs**: Timestamp detalhados

### Tipos de Logs
- **🚀 INFO**: Início/fim de ações
- **✅ SUCCESS**: Ações concluídas
- **❌ ERROR**: Falhas e exceções
- **⚠️ WARNING**: Alertas e avisos
- **🔍 DEBUG**: Detalhes de depuração

### Estatísticas
- **Total de Nós**: Quantidade no fluxo
- **Conexões**: Links entre nós
- **Tipos de Nós**: Distribuição por categoria
- **Tempo de Execução**: Duração total
- **Taxa de Sucesso**: Percentual de conclusão

## 🔧 Solução de Problemas

### Problemas Comuns

#### 1. "Nó não executa"
**Solução**:
- Verifique configurações do nó
- Teste conexões anteriores
- Verifique dados de entrada
- Use 🧪 Testar Individual

#### 2. "Conexão não funciona"
**Solução**:
- Verifique ordem dos nós
- Confirme tipos compatíveis
- Teste nós individualmente
- Recrie conexão se necessário

#### 3. "OCR não extrai dados"
**Solução**:
- Verifique qualidade da imagem
- Confirme formato suportado
- Teste diferentes motores OCR
- Ajuste configurações de extração

#### 4. "SGM não conecta"
**Solução**:
- Verifique se SGM está aberto
- Confirme título da janela
- Teste com 🧪 Testar Conexão
- Verifique permissões

### Dicas de Performance

#### Para Fluxos Rápidos
- **Minimize esperas** desnecessárias
- **Use validação precoce** de dados
- **Otimize imagens** antes do OCR
- **Cache resultados** quando possível

#### Para Fluxos Robustos
- **Adicione validação** em cada etapa
- **Use notificações** de erro
- **Implemente retentativas** automáticas
- **Monitore logs** regularmente

## 💾 Gerenciamento de Fluxos

### Salvar Fluxos
- **Automático**: A cada 30 segundos
- **Manual**: Ctrl+S ou 💾 Salvar
- **Local**: `flows/flow_id.json`
- **Backup**: Versões anteriores mantidas

### Compartilhar Fluxos
- **Exportar**: JSON completo
- **Importar**: De outros sistemas
- **Compatibilidade**: Cross-platform
- **Versionamento**: Controle de mudanças

### Organização
- **Nomes Descritivos**: Claros e objetivos
- **Categorias**: Por função ou departamento
- **Tags**: Para busca fácil
- **Documentação**: Descrição detalhada

## 🎯 Melhores Práticas

### Design de Fluxos
1. **Comece simples**: Fluxo básico funcional
2. **Adicione complexidade**: Gradualmente
3. **Teste cada passo**: Individualmente
4. **Documente**: Propósito e uso
5. **Monitore**: Performance e erros

### Nomenclatura
- **Nomes Claros**: Descrevem a função
- **Consistência**: Padrão em todo fluxo
- **Sem Abreviações**: Exceto padrões conhecidos
- **Contexto**: Informação relevante

### Estrutura
- **Gatilho no topo**: Sempre
- **Processamento no meio**: Lógica principal
- **SGM no final**: Integração e salvamento
- **Notificações**: Feedback ao usuário

## 🚀 Casos de Uso

### Ambiente Médico
- **Processamento de Laudos**: Automatizar cadastros
- **Validação de Dados**: Garantir qualidade
- **Integração SGM**: Cadastros em lote
- **Relatórios**: Estatísticas de processamento

### Escritório
- **Digitalização**: Processar documentos
- **Extração**: Dados estruturados
- **Validação**: Regras de negócio
- **Integração**: Sistemas legados

### Indústria
- **Automação**: Processos repetitivos
- **Monitoramento**: Qualidade em tempo real
- **Relatórios**: KPIs e métricas
- **Alertas**: Notificações automáticas

## 🔮 Roadmap Futuro

### Próximas Funcionalidades
- **🤖 IA/ML**: Classificação inteligente
- **☁️ Cloud**: Processamento na nuvem
- **📱 Mobile**: Interface mobile
- **🔌 APIs**: Integrações externas
- **📊 Analytics**: Dashboards avançados

### Melhorias Planejadas
- **Performance**: Otimização de速度
- **UI/UX**: Melhorias na interface
- **Documentação**: Guias interativos
- **Comunidade**: Templates compartilhados

---

## 🎉 Conclusão

O **Power Automate SGM** oferece:
- ⚡ **Interface Power Automate** familiar e intuitiva
- 🖼️ **Processamento de Imagens** integrado e poderoso
- 🏥 **Extração Médica** especializada e precisa
- 🔗 **Integração SGM** completa e robusta
- 🚀 **Execução Visual** em tempo real
- 💾 **Persistência** e compartilhamento de fluxos
- 📊 **Monitoramento** completo e detalhado

**Perfeito para automação de processos médicos com a experiência Power Automate!**

---

**Versão**: 1.0 Power Automate  
**Atualização**: 2025  
**Compatibilidade**: Windows 10+ | Python 3.8+ | SGM Desktop  
**Estilo**: Microsoft Power Automate
