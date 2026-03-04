# 🎯 Guia Rápido - Mapeador Selenium

## 🚀 Modo Selenium: Captura Contínua de Coordenadas

O **Mapeador Selenium** permite capturar coordenadas de forma contínua, similar ao Selenium WebDriver, onde você pode mover o mouse livremente durante um período de tempo e o sistema registra todas as posições.

## 📋 Como Usar

### 1️⃣ Abrir o Mapeador Selenium
```bash
py main_custom.py
# Vá para aba "🗺️ Mapeamento"
# Clique "🎯 Abrir Mapeador Selenium"
```

### 2️⃣ Configurar a Captura
- **Nome do Campo**: Digite o nome (ex: `nome`, `cpf`, `data_nascimento`)
- **Duração**: Tempo de captura (5-60 segundos)
- **Intervalo**: Frequência de captura (50-1000ms)

### 3️⃣ Iniciar Captura
1. Clique **"▶️ START - Iniciar Captura"**
2. **Mova o mouse** sobre o campo desejado
3. **Mantenha o mouse parado** por alguns segundos no campo
4. Clique **"⏹️ STOP - Parar Captura"** ou aguarde o tempo

### 4️⃣ Analisar Coordenadas
O sistema oferece 4 métodos de análise:

#### 📍 **Calcular Ponto Central**
- Média de todas as coordenadas capturadas
- Ideal para movimento uniforme ao redor do campo

#### 🎯 **Encontrar Ponto de Parada**
- Local onde o mouse ficou mais tempo
- **Recomendado** para maior precisão

#### 📍 **Usar Última Posição**
- Última coordenada registrada
- Útil se você parou exatamente no campo

#### 📈 **Filtrar por Área**
- Área de maior concentração de pontos
- Bom para campos grandes

### 5️⃣ Visualizar Trajetória
Clique **"👁️ Visualizar Trajetória"** para ver:
- **Linha verde**: Ponto inicial
- **Linha vermelha**: Ponto final  
- **Círculo azul**: Ponto mais estável
- **Gradiente de cores**: Movimento ao longo do tempo

### 6️⃣ Testar e Salvar
1. **"🧪 Testar Campo"** - Valida a coordenada
2. **"💾 Salvar Mapeamento"** - Salva todos os campos
3. Repita para todos os campos necessários

## 🎯 Dicas de Uso

### Para Melhor Precisão
- **Mantenha o mouse parado** por 3-5 segundos no campo
- **Use duração de 10-15 segundos** para boa cobertura
- **Evite movimentos bruscos** durante a captura
- **Foque em um ponto específico** do campo

### Configurações Recomendadas
```
Campo de texto pequeno:  Duração 10s, Intervalo 100ms
Campo de texto grande:  Duração 15s, Intervalo 150ms  
Campo de clique único:  Duração 5s,  Intervalo 50ms
```

### Sequência Ideal
1. **Posicione o mouse** no centro do campo
2. **Clique START**
3. **Mantenha parado** por 3-5 segundos
4. **Movimente levemente** ao redor (opcional)
5. **Volte ao centro** e mantenha parado
6. **Clique STOP** ou aguarde

## 🔧 Funcionalidades Avançadas

### Análise Automática
Após parar a captura, o sistema automaticamente:
- Calcula o ponto central
- Encontra o ponto mais estável
- Mostra estatísticas (desvio padrão)
- Sugere a melhor coordenada

### Visualização Gráfica
- **Trajetória completa** do mouse
- **Pontos especiais** marcados
- **Gradiente temporal** de cores
- **Estatísticas** detalhadas

### Métodos de Captura
- **Center**: Ponto médio de todas as coordenadas
- **Stable**: Onde o mouse permaneceu mais tempo
- **Last**: Última posição registrada
- **Area**: Área de maior concentração

## 📊 Comparação: Padrão vs Selenium

| Característica | Padrão | Selenium |
|----------------|--------|----------|
| **Captura** | 1 clique | Contínua |
| **Precisão** | Boa | Excelente |
| **Flexibilidade** | Média | Alta |
| **Análise** | Simples | Avançada |
| **Visualização** | Não | Sim |
| **Ideal para** | Campos fixos | Campos complexos |

## 🚀 Exemplo Prático

### Mapeando o Campo "Nome"
```
1. Nome do campo: nome
2. Duração: 10 segundos
3. Intervalo: 100ms
4. START → Mover mouse sobre campo "Nome" → Manter parado 5s → STOP
5. Análise automática sugere: (400, 200) - Método: stable
6. Testar campo → Funciona! ✅
```

### Mapeando o Campo "CPF"
```
1. Nome do campo: cpf
2. Duração: 8 segundos
3. Intervalo: 50ms
4. START → Mover mouse sobre campo "CPF" → Manter parado → STOP
5. Usar "Encontrar Ponto de Parada" → (400, 250)
6. Salvar mapeamento
```

## 🔍 Solução de Problemas

### "Nenhuma coordenada capturada"
- Verifique se clicou em START
- Mova o mouse durante a captura
- Aumente o intervalo para 200ms

### "Coordenada errada"
- Use o método "Encontrar Ponto de Parada"
- Aumente a duração da captura
- Visualize a trajetória para identificar

### "Ponto instável"
- Mantenha o mouse mais parado
- Reduza o intervalo de captura
- Use o método "Filtrar por Área"

## 📈 Performance

### Velocidade de Captura
- **50ms**: 20 pontos/segundo (máxima precisão)
- **100ms**: 10 pontos/segundo (recomendado)
- **200ms**: 5 pontos/segundo (captura rápida)

### Uso de Memória
- ~1KB por 100 pontos capturados
- Sistema otimizado para capturas longas
- Limpeza automática ao salvar

## 🎉 Benefícios do Modo Selenium

✅ **Precisão superior** - Múltiplas amostras  
✅ **Análise inteligente** - Encontra melhor ponto  
✅ **Visualização** - Veja exatamente o que foi capturado  
✅ **Flexibilidade** - Adapta a qualquer movimento  
✅ **Estatísticas** - Desvio padrão e concentração  
✅ **Controle total** - Duração e intervalo configuráveis  

---

## 🚀 Começando

1. **Execute**: `py main_custom.py`
2. **Aba**: "🗺️ Mapeamento"  
3. **Botão**: "🎯 Abrir Mapeador Selenium"
4. **Capture**: START → Mova → STOP
5. **Analise**: Escolha o melhor método
6. **Teste**: Valide cada campo
7. **Use**: Volte e processe imagens!

**O modo Selenium revoluciona a precisão do mapeamento de campos! 🎯**
