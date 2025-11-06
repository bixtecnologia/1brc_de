import random
import time

# Número de linhas a gerar
NUM_ROWS = 100_000_000
OUTPUT_FILE = "measurements_100M.txt"
BATCH_SIZE = 100_000  # Processa em batches para melhor performance

# Lista de cidades fictícias (pode expandir)
CITIES = [
    "Amsterdam", "Berlin", "Copenhagen", "Dublin", "Edinburgh", "Florence",
    "Geneva", "Helsinki", "Lisbon", "London", "Madrid", "Oslo", "Paris",
    "Prague", "Rome", "Stockholm", "Vienna", "Warsaw", "Zurich", "Budapest"
]

def generate_batch(size):
    """Gera um batch de linhas de forma otimizada"""
    lines = []
    for _ in range(size):
        city = random.choice(CITIES)
        temp = round(random.uniform(-25.0, 45.0), 1)
        lines.append(f"{city};{temp}\n")
    return ''.join(lines)

def main():
    print(f"🔧 Gerando arquivo com {NUM_ROWS:,} linhas...")
    start = time.time()

    with open(OUTPUT_FILE, "w", buffering=8 * 1024 * 1024) as f:  # buffer de 8MB
        total_written = 0
        
        while total_written < NUM_ROWS:
            # Calcula o tamanho do batch atual (menor no final se necessário)
            current_batch_size = min(BATCH_SIZE, NUM_ROWS - total_written)
            
            # Gera e escreve o batch
            batch_data = generate_batch(current_batch_size)
            f.write(batch_data)
            
            total_written += current_batch_size
            
            # Log a cada 1 milhão de linhas (para acompanhar o progresso)
            if total_written % 1_000_000 == 0:
                elapsed_so_far = time.time() - start
                rate = total_written / elapsed_so_far
                print(f"  → {total_written:,} linhas geradas ({rate:,.0f} linhas/s)")

    elapsed = time.time() - start
    print(f"\n✅ Arquivo '{OUTPUT_FILE}' gerado com sucesso!")
    print(f"⏱️ Tempo total: {elapsed:.2f}s")
    print(f"📈 Taxa média: {NUM_ROWS / elapsed:,.0f} linhas/s")
    print(f"📦 Tamanho aproximado: ~{(NUM_ROWS * 15) / 1024**2:.1f} MB")

if __name__ == "__main__":
    main()
