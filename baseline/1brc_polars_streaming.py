import timeit
import psutil
import os
import json
from datetime import datetime
import polars as pl

INPUT_FILE = "../data/measurements_100M.txt"
METRICS_FILE = "../metrics/polars_streaming_metrics.json"

def process_file():
    """
    Lê o arquivo usando Polars com streaming (lazy evaluation).
    Processa os dados sem carregar tudo na memória de uma vez.
    Ideal para arquivos muito grandes.
    """
    # Lê o arquivo CSV com LazyFrame (streaming)
    df = pl.scan_csv(
        INPUT_FILE,
        separator=";",
        has_header=False,
        new_columns=["city", "temperature"],
        schema={"city": pl.Utf8, "temperature": pl.Float64}
    )
    
    # Agrupa por cidade e calcula estatísticas (lazy)
    stats = df.group_by("city").agg([
        pl.col("temperature").min().alias("min_temp"),
        pl.col("temperature").max().alias("max_temp"),
        pl.col("temperature").mean().alias("avg_temp")
    ]).sort("city")
    
    # Executa com streaming (collect com streaming=True)
    stats_collected = stats.collect(streaming=True)
    
    # Exemplo de saída
    results = []
    for row in stats_collected.iter_rows(named=True):
        city = row["city"]
        min_t = row["min_temp"]
        max_t = row["max_temp"]
        avg_t = row["avg_temp"]
        results.append(f"{city}={min_t:.1f}/{max_t:.1f}/{avg_t:.1f}")
    
    print("\n📊 Exemplo de saída (polars streaming):")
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
    print("🚀 Rodando 1BRC com Polars (Streaming Mode)...")
    
    # Informe o nome do engenheiro e a versão (pode vir por CLI depois)
    engineer = input("👤 Seu nome: ").strip()
    version = input("🔖 Nome da versão (ex: polars_streaming_v1): ").strip()
    
    measure_performance(engineer, version)

