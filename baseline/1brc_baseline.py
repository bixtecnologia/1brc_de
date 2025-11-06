import timeit
import psutil
import os
import json
from datetime import datetime
from collections import defaultdict

INPUT_FILE = "../data/measurements_100M.txt"
METRICS_FILE = "../metrics/baseline_metrics.json"  # pasta e arquivo de métricas

def process_file():
    """
    Lê o arquivo sequencialmente e calcula min, max e média por cidade.
    Python puro, baseline funcional.
    """
    stats = defaultdict(lambda: [float('inf'), float('-inf'), 0.0, 0])

    with open(INPUT_FILE, "r") as f:
        for line in f:
            city, temp = line.strip().split(";")
            temp = float(temp)
            s = stats[city]

            if temp < s[0]: s[0] = temp
            if temp > s[1]: s[1] = temp
            s[2] += temp
            s[3] += 1

    # Exemplo de saída
    results = []
    for city, (min_t, max_t, total, count) in sorted(stats.items()):
        avg_t = total / count
        results.append(f"{city}={min_t:.1f}/{max_t:.1f}/{avg_t:.1f}")

    print("\n📊 Exemplo de saída (baseline):")
    print(", ".join(results[:5]), "...")

def measure_performance(engineer_name: str, version_name: str):
    """
    Mede tempo total e pico de memória usando psutil
    e salva os resultados em um JSON.
    """
    process = psutil.Process(os.getpid())

    # Mede memória antes e tempo de execução
    mem_before = process.memory_info().rss / (1024 * 1024)  # MB
    start_time = timeit.default_timer()

    process_file()  # executa a função de processamento

    execution_time = timeit.default_timer() - start_time
    mem_after = process.memory_info().rss / (1024 * 1024)  # MB
    peak_memory = max(mem_before, mem_after)

    print(f"\n⏱️ Tempo total: {execution_time:.2f} s")
    print(f"💾 Pico de memória: {peak_memory:.2f} MB")

    # Monta o dicionário de métricas
    metrics = {
        "engineer": engineer_name,
        "version": version_name,
        "dataset": os.path.basename(INPUT_FILE),
        "execution_time_sec": round(execution_time, 2),
        "peak_memory_mb": round(peak_memory, 2),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    # Cria pasta se não existir
    os.makedirs(os.path.dirname(METRICS_FILE), exist_ok=True)

    # Lê o arquivo existente (se houver)
    if os.path.exists(METRICS_FILE):
        with open(METRICS_FILE, "r") as f:
            all_metrics = json.load(f)
    else:
        all_metrics = []

    # Adiciona nova execução
    all_metrics.append(metrics)

    # Salva novamente o JSON
    with open(METRICS_FILE, "w") as f:
        json.dump(all_metrics, f, indent=4)

    print(f"\n✅ Métricas salvas em: {METRICS_FILE}")


if __name__ == "__main__":
    print("🚀 Rodando baseline 1BRC com salvamento de métricas...")

    # Informe o nome do engenheiro e a versão (pode vir por CLI depois)
    engineer = input("👤 Seu nome: ").strip()
    version = input("🔖 Nome da versão (ex: baseline, otimizada_1): ").strip()

    measure_performance(engineer, version)
