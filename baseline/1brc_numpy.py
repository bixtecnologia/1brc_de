import timeit
import psutil
import os
import json
from datetime import datetime
import numpy as np
from collections import defaultdict
 
INPUT_FILE = "../data/measurements_100M.txt"
METRICS_FILE = "../metrics/baseline_metrics.json"
 
def process_file():
    """
    Lê o arquivo e usa numpy para cálculos mais eficientes.
    Processa por cidade usando arrays numpy diretamente.
    Option 2: Store data in NumPy arrays from the start.
    """
    print(f"\n📂 Abrindo arquivo: {INPUT_FILE}")
 
    # Dicionário para armazenar listas Python (append é O(1) amortizado)
    # Convertemos para arrays numpy apenas no final para cálculos
    city_temps = {}
 
    # Leitura do arquivo e agrupamento por cidade
    print("📖 Lendo arquivo e agrupando por cidade...")
    line_count = 0
    with open(INPUT_FILE, "r") as f:
        for line in f:
            city, temp = line.strip().split(";")
            temp_value = float(temp)
 
            if city not in city_temps:
                # Inicializa com uma lista Python (append rápido)
                city_temps[city] = [temp_value]
            else:
                # Append em lista Python é O(1) amortizado (muito mais rápido que np.append)
                city_temps[city].append(temp_value)
 
            line_count += 1
            # Log de progresso a cada 10 milhões de linhas
            if line_count % 10_000_000 == 0:
                print(f"   ├─ Processadas {line_count:,} linhas | {len(city_temps)} cidades encontradas")
 
    print(f"✅ Leitura concluída: {line_count:,} linhas processadas")
    print(f"🌍 Total de cidades: {len(city_temps)}")
 
    # Calcula estatísticas usando numpy (convertendo listas para arrays apenas uma vez)
    print("\n🧮 Calculando estatísticas por cidade...")
    stats = {}
    cities_processed = 0
    for city, temp_list in city_temps.items():
        # Converte lista para array numpy apenas uma vez por cidade
        temp_array = np.array(temp_list, dtype=np.float32)
        stats[city] = {
            'min': np.min(temp_array),
            'max': np.max(temp_array),
            'mean': np.mean(temp_array),
            'count': len(temp_array)
        }
        cities_processed += 1
        # Log de progresso a cada 100 cidades
        if cities_processed % 100 == 0:
            print(f"   ├─ Estatísticas calculadas para {cities_processed}/{len(city_temps)} cidades")
 
    print(f"✅ Estatísticas calculadas para todas as {len(stats)} cidades")
 
    # Formata a saída
    print("\n📊 Formatando resultados...")
    results = []
    for city in sorted(stats.keys()):
        min_t = stats[city]['min']
        max_t = stats[city]['max']
        avg_t = stats[city]['mean']
        results.append(f"{city}={min_t:.1f}/{max_t:.1f}/{avg_t:.1f}")
 
    print("\n📊 Exemplo de saída (primeiras 5 cidades):")
    print(", ".join(results[:5]), "...")
    print(f"\n✨ Processamento completo!")
 
def measure_performance(engineer_name: str, version_name: str):
    """
    Mede tempo total e pico de memória usando psutil
    e salva os resultados em um JSON.
    """
    print("\n" + "="*60)
    print(f"🔧 Engenheiro: {engineer_name}")
    print(f"🏷️  Versão: {version_name}")
    print("="*60)
 
    process = psutil.Process(os.getpid())
 
    # Mede memória antes e tempo de execução
    mem_before = process.memory_info().rss / (1024 * 1024)  # MB
    print(f"\n💾 Memória inicial: {mem_before:.2f} MB")
    print(f"⏱️  Iniciando cronômetro...")
    start_time = timeit.default_timer()
 
    process_file()  # executa a função de processamento
 
    execution_time = timeit.default_timer() - start_time
    mem_after = process.memory_info().rss / (1024 * 1024)  # MB
    peak_memory = max(mem_before, mem_after)
 
    print("\n" + "="*60)
    print("📈 RESULTADOS DE PERFORMANCE")
    print("="*60)
    print(f"⏱️  Tempo total de execução: {execution_time:.2f} segundos")
    print(f"💾 Memória final: {mem_after:.2f} MB")
    print(f"📊 Pico de memória: {peak_memory:.2f} MB")
    print(f"📈 Incremento de memória: {mem_after - mem_before:.2f} MB")
 
    # Monta o dicionário de métricas
    print("="*60)
    print("\n💾 Salvando métricas...")
 
    metrics = {
        "engineer": engineer_name,
        "version": version_name,
        "dataset": os.path.basename(INPUT_FILE),
        "execution_time_sec": round(execution_time, 2),
        "peak_memory_mb": round(peak_memory, 2),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }
 
    # Cria pasta se não existir
    metrics_dir = os.path.dirname(METRICS_FILE)
    if not os.path.exists(metrics_dir):
        os.makedirs(metrics_dir, exist_ok=True)
        print(f"   ├─ Pasta criada: {metrics_dir}")
 
    # Lê o arquivo existente (se houver)
    if os.path.exists(METRICS_FILE):
        print(f"   ├─ Lendo métricas existentes de: {METRICS_FILE}")
        with open(METRICS_FILE, "r") as f:
            all_metrics = json.load(f)
        print(f"   ├─ {len(all_metrics)} execuções anteriores encontradas")
    else:
        print(f"   ├─ Criando novo arquivo de métricas")
        all_metrics = []
 
    # Adiciona nova execução
    all_metrics.append(metrics)
    print(f"   ├─ Adicionando nova execução (total: {len(all_metrics)})")
 
    # Salva novamente o JSON
    with open(METRICS_FILE, "w") as f:
        json.dump(all_metrics, f, indent=4)
 
    print(f"\n✅ Métricas salvas com sucesso em: {METRICS_FILE}")
    print("="*60)
 
 
if __name__ == "__main__":
    print("\n" + "🔥"*30)
    print("🚀 1 BILLION ROW CHALLENGE - VERSÃO NUMPY")
    print("🔥"*30)
 
    # Informe o nome do engenheiro e a versão (pode vir por CLI depois)
    print("\n📝 Configuração da Execução:")
    engineer = input("   👤 Seu nome: ").strip()
    version = input("   🔖 Nome da versão (ex: numpy_v2_optimized): ").strip()
 
    if not engineer or not version:
        print("\n❌ Nome do engenheiro e versão são obrigatórios!")
        exit(1)
 
    measure_performance(engineer, version)
 
    print("\n" + "🎉"*30)
    print("✨ EXECUÇÃO FINALIZADA COM SUCESSO!")
    print("🎉"*30 + "\n")