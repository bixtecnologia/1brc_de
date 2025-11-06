import timeit
import psutil
import os
import json
import sys
import argparse
from datetime import datetime
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import multiprocessing

# Caminhos padrão relativos à raiz do projeto (um nível acima deste arquivo)
_BASE_DIR = os.path.dirname(os.path.abspath(__file__))
_PROJECT_ROOT = os.path.abspath(os.path.join(_BASE_DIR, ".."))
DEFAULT_INPUT_FILE = os.path.join(_PROJECT_ROOT, "data", "measurements_100M.txt")
DEFAULT_METRICS_FILE = os.path.join(_PROJECT_ROOT, "metrics", "baseline_metrics.json")

def process_chunk(lines):
    """
    Processa um chunk de linhas e retorna estatísticas locais.
    """
    stats = defaultdict(lambda: [float('inf'), float('-inf'), 0.0, 0])
    
    for line in lines:
        if not line:
            continue
        city, temp = line.strip().split(";")
        temp = float(temp)
        s = stats[city]

        if temp < s[0]: s[0] = temp
        if temp > s[1]: s[1] = temp
        s[2] += temp
        s[3] += 1
    
    return stats


def merge_stats(stats_list):
    """
    Merge múltiplos dicionários de estatísticas em um único.
    """
    merged = defaultdict(lambda: [float('inf'), float('-inf'), 0.0, 0])
    
    for stats in stats_list:
        for city, (min_t, max_t, total, count) in stats.items():
            s = merged[city]
            if min_t < s[0]: s[0] = min_t
            if max_t > s[1]: s[1] = max_t
            s[2] += total
            s[3] += count
    
    return merged


def process_file(input_file: str):
    """
    Lê o arquivo com buffer maior e processa em paralelo usando multithreading.
    Otimizado para melhor performance.
    """
    # Buffer de 64MB para reduzir chamadas ao disco
    BUFFER_SIZE = 64 * 1024 * 1024  # 64 MB
    
    # Número de threads baseado nos cores disponíveis
    NUM_THREADS = max(4, multiprocessing.cpu_count())
    
    # Tamanho do chunk para cada thread processar
    CHUNK_SIZE = 100000  # linhas por chunk
    
    chunks = []
    current_chunk = []
    
    # Lê o arquivo com buffer maior
    with open(input_file, "r", buffering=BUFFER_SIZE) as f:
        for line in f:
            current_chunk.append(line)
            if len(current_chunk) >= CHUNK_SIZE:
                chunks.append(current_chunk)
                current_chunk = []
        
        # Adiciona o último chunk se houver linhas restantes
        if current_chunk:
            chunks.append(current_chunk)
    
    # Processa os chunks em paralelo usando ThreadPoolExecutor
    with ThreadPoolExecutor(max_workers=NUM_THREADS) as executor:
        stats_list = list(executor.map(process_chunk, chunks))
    
    # Merge os resultados de todas as threads
    stats = merge_stats(stats_list)

    # Exemplo de saída
    results = []
    for city, (min_t, max_t, total, count) in sorted(stats.items()):
        avg_t = total / count
        results.append(f"{city}={min_t:.1f}/{max_t:.1f}/{avg_t:.1f}")

    print("\n📊 Exemplo de saída (otimizada):")
    print(", ".join(results[:5]), "...")

def measure_performance(engineer_name: str, version_name: str, input_file: str, metrics_file: str):
    """
    Mede tempo total e pico de memória usando psutil
    e salva os resultados em um JSON.
    """
    process = psutil.Process(os.getpid())

    # Mede memória antes e tempo de execução
    mem_before = process.memory_info().rss / (1024 * 1024)  # MB
    start_time = timeit.default_timer()

    process_file(input_file)  # executa a função de processamento

    execution_time = timeit.default_timer() - start_time
    mem_after = process.memory_info().rss / (1024 * 1024)  # MB
    peak_memory = max(mem_before, mem_after)

    print(f"\n⏱️ Tempo total: {execution_time:.2f} s")
    print(f"💾 Pico de memória: {peak_memory:.2f} MB")

    # Monta o dicionário de métricas
    metrics = {
        "engineer": engineer_name,
        "version": version_name,
        "dataset": os.path.basename(input_file),
        "execution_time_sec": round(execution_time, 2),
        "peak_memory_mb": round(peak_memory, 2),
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    }

    # Cria pasta se não existir
    os.makedirs(os.path.dirname(metrics_file), exist_ok=True)

    # Lê o arquivo existente (se houver)
    if os.path.exists(metrics_file):
        with open(metrics_file, "r") as f:
            all_metrics = json.load(f)
    else:
        all_metrics = []

    # Adiciona nova execução
    all_metrics.append(metrics)

    # Salva novamente o JSON
    with open(metrics_file, "w") as f:
        json.dump(all_metrics, f, indent=4)

    print(f"\n✅ Métricas salvas em: {metrics_file}")


def _parse_args(argv: list[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Processa 1BRC e salva métricas em JSON.")
    parser.add_argument("--engineer", "-e", required=False, default=os.getenv("ENGINEER", "unknown"), help="Nome do engenheiro")
    parser.add_argument("--version", "-v", required=False, default=os.getenv("VERSION", "baseline"), help="Nome da versão")
    parser.add_argument("--input", "-i", required=False, default=DEFAULT_INPUT_FILE, help="Caminho para o arquivo de entrada (measurements)")
    parser.add_argument("--metrics", "-m", required=False, default=DEFAULT_METRICS_FILE, help="Caminho do arquivo JSON de métricas")
    return parser.parse_args(argv)


def _validate_paths(input_file: str, metrics_file: str) -> None:
    if not os.path.exists(input_file):
        print(f"❌ Arquivo de entrada não encontrado: {input_file}")
        print("   Dica: use --input para informar o caminho correto.")
        sys.exit(1)
    metrics_dir = os.path.dirname(metrics_file) or "."
    os.makedirs(metrics_dir, exist_ok=True)


if __name__ == "__main__":
    print("🚀 Rodando baseline 1BRC com salvamento de métricas...")
    args = _parse_args(sys.argv[1:])
    _validate_paths(args.input, args.metrics)
    measure_performance(args.engineer, args.version, args.input, args.metrics)
