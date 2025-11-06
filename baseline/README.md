# 1BRC - One Billion Row Challenge

Este diretório contém diferentes implementações para processar o desafio 1BRC (One Billion Row Challenge).

## 📁 Arquivos Disponíveis

### Implementações

1. **`1brc_baseline.py`** - Implementação baseline em Python puro
   - Usa `defaultdict` e processamento sequencial
   - Baseline para comparação de performance

2. **`1brc_polars.py`** - Implementação usando Polars
   - Usa operações vetorizadas do Polars
   - Carrega todos os dados na memória de uma vez
   - Mais rápido que o baseline

3. **`1brc_polars_streaming.py`** - Implementação usando Polars com Streaming
   - Usa LazyFrame e streaming mode
   - Processa dados sem carregar tudo na memória
   - Melhor para arquivos muito grandes
   - Menor uso de memória

### Utilitários

4. **`compare_all.py`** - Script para comparar todas as versões
   - Executa todas as implementações automaticamente
   - Gera tabela comparativa de métricas
   - Mostra estatísticas de performance

## 🚀 Como Usar

### Executar uma versão específica

```bash
# Baseline (Python puro)
python 1brc_baseline.py

# Polars (vetorizado)
python 1brc_polars.py

# Polars Streaming (memória otimizada)
python 1brc_polars_streaming.py
```

### Comparar todas as versões

```bash
python compare_all.py
```

O script oferece duas opções:
1. **Rodar todas e comparar**: Executa todas as versões sequencialmente e exibe comparação
2. **Apenas comparação**: Exibe comparação das execuções anteriores

## 📊 Métricas Coletadas

Cada execução salva as seguintes métricas em JSON:

- **engineer**: Nome do engenheiro que executou
- **version**: Nome da versão/implementação
- **dataset**: Nome do arquivo de dados processado
- **execution_time_sec**: Tempo total de execução (segundos)
- **peak_memory_mb**: Pico de uso de memória (MB)
- **timestamp**: Data e hora da execução

## 📁 Estrutura de Diretórios

```
1brc/
├── baseline/
│   ├── 1brc_baseline.py
│   ├── 1brc_polars.py
│   ├── 1brc_polars_streaming.py
│   ├── compare_all.py
│   └── README.md
├── data/
│   └── measurements_100M.txt
└── metrics/
    ├── baseline_metrics.json
    ├── polars_metrics.json
    └── polars_streaming_metrics.json
```

## 🔧 Dependências

```bash
# Instalar dependências necessárias
pip install polars psutil tabulate
```

## 📈 Performance Esperada

A ordem de performance esperada (da mais rápida para a mais lenta):

1. 🥇 **Polars Streaming** - Melhor balance entre velocidade e uso de memória
2. 🥈 **Polars** - Mais rápido, mas usa mais memória
3. 🥉 **Baseline** - Mais lento, mas implementação simples

**Nota**: Os resultados podem variar dependendo do hardware e tamanho do dataset.

## 💡 Próximos Passos

Possíveis otimizações futuras:
- Paralelização com multiprocessing
- Uso de PyArrow backend no Polars
- Implementação em Rust ou Go
- Uso de mmap para leitura de arquivo
- Chunked processing com diferentes tamanhos

## 📝 Notas

- Os arquivos de métricas são incrementais (não sobrescrevem execuções anteriores)
- Cada execução adiciona uma nova entrada ao arquivo JSON
- Use `compare_all.py` para visualizar todas as execuções de forma consolidada

