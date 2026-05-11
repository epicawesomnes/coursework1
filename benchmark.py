import time
import math
import random
import matplotlib.pyplot as plt
from tabulate import tabulate
import numpy as np
from numba import njit

@njit
def fw_exact_counts(V, matrix):
    dist = np.copy(matrix)
    iters = 0
    updates = 0
    for k in range(V):
        for i in range(V):
            for j in range(V):
                iters += 1
                if dist[i, k] + dist[k, j] < dist[i, j]:
                    dist[i, j] = dist[i, k] + dist[k, j]
                    updates += 1
    return iters, updates

@njit
def dantzig_exact_counts(V, matrix):
    dist = np.full((V, V), np.inf)
    dist[0, 0] = 0.0
    iters = 0
    updates = 0
    for k in range(1, V):
        for i in range(k):
            min_to_k = matrix[i, k]
            for j in range(k):
                iters += 1
                if dist[i, j] + matrix[j, k] < min_to_k:
                    min_to_k = dist[i, j] + matrix[j, k]
                    updates += 1
            dist[i, k] = min_to_k
            
            min_from_k = matrix[k, i]
            for j in range(k):
                iters += 1
                if matrix[k, j] + dist[j, i] < min_from_k:
                    min_from_k = matrix[k, j] + dist[j, i]
                    updates += 1
            dist[k, i] = min_from_k
            
        dist[k, k] = 0.0
        
        for i in range(k):
            for j in range(k):
                iters += 1
                if dist[i, k] + dist[k, j] < dist[i, j]:
                    dist[i, j] = dist[i, k] + dist[k, j]
                    updates += 1
    return iters, updates

def generate_random_matrix_np(V):
    
    matrix = np.full((V, V), float('inf'))
    for i in range(V):
        matrix[i, i] = 0.0
        for j in range(V):
            if i != j:
                if random.random() < 0.8:                        
                    matrix[i, j] = float(random.randint(1, 1000))
    return matrix

def measure_time_pure_python():
    
    print("Калібрування чистого Python (для розрахунку часу)...")
    test_Vs = [50, 75, 100]
    
    fw_iters_total = 0
    fw_time_total = 0.0
    
    d_iters_total = 0
    d_time_total = 0.0
    
    for V in test_Vs:
        matrix = generate_random_matrix_np(V).tolist()
        
        dist = [row[:] for row in matrix]
        start = time.perf_counter()
        for k in range(V):
            for i in range(V):
                for j in range(V):
                    if dist[i][k] + dist[k][j] < dist[i][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]
        fw_time = time.perf_counter() - start
        fw_iters_total += (V ** 3)
        fw_time_total += fw_time
        
        dist = [[float('inf')] * V for _ in range(V)]
        dist[0][0] = 0.0
        start = time.perf_counter()
        for k in range(1, V):
            for i in range(k):
                min_to_k = matrix[i][k]
                for j in range(k):
                    if dist[i][j] + matrix[j][k] < min_to_k:
                        min_to_k = dist[i][j] + matrix[j][k]
                dist[i][k] = min_to_k
                
                min_from_k = matrix[k][i]
                for j in range(k):
                    if matrix[k][j] + dist[j][i] < min_from_k:
                        min_from_k = matrix[k][j] + dist[j][i]
                dist[k][i] = min_from_k
            dist[k][k] = 0.0
            
            for i in range(k):
                for j in range(k):
                    if dist[i][k] + dist[k][j] < dist[i][j]:
                        dist[i][j] = dist[i][k] + dist[k][j]
        d_time = time.perf_counter() - start
        d_iters_total += (V * (V - 1) * (2 * V - 1) // 2)
        d_time_total += d_time
        
    fw_time_per_iter = fw_time_total / fw_iters_total
    d_time_per_iter = d_time_total / d_iters_total
    return fw_time_per_iter, d_time_per_iter

def format_time(seconds):
    if seconds < 60:
        return f"{seconds:.2f} сек"
    elif seconds < 3600:
        return f"{seconds/60:.2f} хв"
    elif seconds < 86400:
        return f"{seconds/3600:.2f} год"
    else:
        return f"{seconds/86400:.2f} днів"

def main():
                                          
    fw_tpi, d_tpi = measure_time_pure_python()
    
    sizes = [100, 250, 500, 1000, 1500]
    
    table_data = []
    
    fw_iters_list, fw_updates_list, fw_times_list = [], [], []
    d_iters_list, d_updates_list, d_times_list = [], [], []
    
    print("Виконання точних розрахунків за допомогою Numba...")
    
    dummy_m = generate_random_matrix_np(10)
    fw_exact_counts(10, dummy_m)
    dantzig_exact_counts(10, dummy_m)
    
    for V in sizes:
        print(f"Обробка V = {V}...")
        matrix = generate_random_matrix_np(V)
        
        fw_i, fw_u = fw_exact_counts(V, matrix)
        d_i, d_u = dantzig_exact_counts(V, matrix)
        
        fw_t = fw_i * fw_tpi
        d_t = d_i * d_tpi
        
        fw_iters_list.append(fw_i)
        fw_updates_list.append(fw_u)
        fw_times_list.append(fw_t)
        
        d_iters_list.append(d_i)
        d_updates_list.append(d_u)
        d_times_list.append(d_t)
        
        table_data.append([V, "Кількість ітерацій", f"{fw_i:,}".replace(",", " "), f"{d_i:,}".replace(",", " ")])
        table_data.append(["", "Кількість оновлень шляхів", f"{fw_u:,}".replace(",", " "), f"{d_u:,}".replace(",", " ")])
        table_data.append(["", "Орієнтовний час виконання", format_time(fw_t), format_time(d_t)])
        
    headers = ["Розмірність графу", "Параметри тестування", "Метод Флойда-Воршелла", "Метод Данцига"]
    md_table = tabulate(table_data, headers=headers, tablefmt="github")
    
    with open("benchmark_results.md", "w", encoding="utf-8") as f:
        f.write("# Результати тестування алгоритмів\n\n")
        f.write(md_table)
        
    print("\nТаблицю згенеровано у файл benchmark_results.md")

    plt.style.use('bmh')
    
    def save_combined_plot(x, iters, updates, times, alg_name, filename, color_base):
        fig, (ax1, ax2, ax3) = plt.subplots(1, 3, figsize=(18, 5))
        
        colors = {
            'blue': ('blue', 'cyan', 'darkblue'),
            'red': ('red', 'magenta', 'darkred')
        }
        c1, c2, c3 = colors[color_base]
        
        ax1.plot(x, iters, marker='o', color=c1, linewidth=2, markersize=6)
        ax1.set_title("Кількість ітерацій")
        ax1.set_xlabel("Розмірність графу (V)")
        ax1.set_ylabel("Ітерації")
        ax1.grid(True, linestyle='--', alpha=0.7)
        
        ax2.plot(x, updates, marker='o', color=c2, linewidth=2, markersize=6)
        ax2.set_title("Кількість оновлень шляхів")
        ax2.set_xlabel("Розмірність графу (V)")
        ax2.set_ylabel("Оновлення")
        ax2.grid(True, linestyle='--', alpha=0.7)
        
        ax3.plot(x, times, marker='o', color=c3, linewidth=2, markersize=6)
        ax3.set_title("Час виконання")
        ax3.set_xlabel("Розмірність графу (V)")
        ax3.set_ylabel("Час (секунди)")
        ax3.grid(True, linestyle='--', alpha=0.7)
        
        fig.suptitle(f"Аналіз продуктивності: {alg_name}", fontsize=16, y=1.05)
        plt.tight_layout()
        plt.savefig(filename, dpi=300, bbox_inches='tight')
        plt.close()

    save_combined_plot(sizes, fw_iters_list, fw_updates_list, fw_times_list, "Метод Флойда-Воршелла", "fw_combined.png", "blue")
    save_combined_plot(sizes, d_iters_list, d_updates_list, d_times_list, "Метод Данцига", "dantzig_combined.png", "red")

    print("Об'єднані графіки успішно згенеровано та збережено як PNG файли.")

if __name__ == "__main__":
    main()
