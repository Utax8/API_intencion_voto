import csv
import matplotlib.pyplot as plt

# --- leer datos
def leer_csv(archivo):
    with open(archivo, newline='', encoding='utf-8') as f:
        lector = csv.reader(f)
        filas = list(lector)
    encabezados = filas[0]
    datos = []
    for fila in filas[1:]:
        if len(fila) != len(encabezados): continue
        reg = {}
        for i, val in enumerate(fila):
            val = val.strip()
            col = encabezados[i]
            if val in ['', 'NA', 'N/A', 'null', '-']:
                reg[col] = None
            else:
                try:
                    reg[col] = float(val) if '.' in val or '-' in val else int(val)
                except:
                    reg[col] = val
        datos.append(reg)
    return encabezados, datos

encabezados, datos = leer_csv('voter_intentions_3000.csv')
print(f"Total encuestados: {len(datos)}")

# --- preparar datos ---

columnas_numericas = ['age', 'tv_news_hours', 'social_media_hours', 'trust_media', 'job_tenure_years']

entrenamiento = []
for d in datos:
    if d['intended_vote'] is None: continue
    valores = [d[col] for col in columnas_numericas]
    if sum(1 for v in valores if v is not None) >= 3:  # filtrar los que tengan por lo menos 3 datos numericos
        entrenamiento.append({
            'valores': valores,
            'voto': d['intended_vote'],
            'id': len(entrenamiento)
        })

print(f"Entrenamiento válido: {len(entrenamiento)}")

# --- calcular distancia (metodo de pearson) ---
def pearson(x, y):
    n = 0
    sum_x = sum_y = sum_xy = sum_x2 = sum_y2 = 0.0
    for a, b in zip(x, y):
        if a is None or b is None: continue
        n += 1
        sum_x += a
        sum_y += b
        sum_xy += a * b
        sum_x2 += a * a
        sum_y2 += b * b
    if n < 2: return 0.0
    num = n * sum_xy - sum_x * sum_y
    den = ((n * sum_x2 - sum_x**2) * (n * sum_y2 - sum_y**2)) ** 0.5
    return num / den if den != 0 else 0.0

# --- modelo KNN hallando los vecinos mas cercanos
def predecir_knn(nuevo, k=5):
    similitudes = []
    nuevo_vals = nuevo['valores']
    
    for vecino in entrenamiento:
        sim = pearson(nuevo_vals, vecino['valores'])
        similitudes.append((sim, vecino['voto']))
    
    # Ordenar por similitud (mayor Pearson = más similar)
    similitudes.sort(key=lambda x: x[0], reverse=True)
    
    # Tomar top k
    top_k = similitudes[:k]
    votos = {}
    for sim, voto in top_k:
        votos[voto] = votos.get(voto, 0) + sim  # Ponderado por similitud
    
    if not votos:
        return "Indeterminado"
    
    # Voto con mayor peso
    return max(votos, key=votos.get)

# --- elección del mejor k para los datos
def metodo_codo(datos_validos, max_k=15):
    nuevo = datos_validos[0]  # Usamos uno como "nuevo"
    resto = datos_validos[1:]
    
    errores = []
    for k in range(1, max_k + 1):
        aciertos = 0
        total = 0
        for i in range(len(resto)):
            nuevo_temp = resto[i]
            prediccion = predecir_knn_con_lista(nuevo_temp, resto[:i] + resto[i+1:], k)
            if prediccion == nuevo_temp['voto']:
                aciertos += 1
            total += 1
        error = 1 - (aciertos / total) if total > 0 else 1
        errores.append(error)
    
    return list(range(1, max_k + 1)), errores

# metodo auxiliar para el metodo del codo
def predecir_knn_con_lista(nuevo, lista_vecinos, k):
    similitudes = []
    nuevo_vals = nuevo['valores']
    for vecino in lista_vecinos:
        sim = pearson(nuevo_vals, vecino['valores'])
        similitudes.append((sim, vecino['voto']))
    similitudes.sort(key=lambda x: x[0], reverse=True)
    top_k = similitudes[:k]
    votos = {}
    for sim, voto in top_k:
        votos[voto] = votos.get(voto, 0) + sim
    return max(votos, key=votos.get) if votos else "Indeterminado"

# ejecutar el metodo del codo
print("\nCalculando método del codo...")
ks, errores = metodo_codo(entrenamiento, max_k=10)

# --- graficación del metodo del kodo
plt.figure(figsize=(10, 6))
plt.plot(ks, errores, marker='o', color='purple', linewidth=2, markersize=8)
plt.title('Método del Codo para KNN (Pearson)', fontsize=16, fontweight='bold')
plt.xlabel('Valor de k')
plt.ylabel('Tasa de error')
plt.xticks(ks)
plt.grid(True, alpha=0.3)
plt.tight_layout()
plt.show()

mejor_k = ks[errores.index(min(errores))]
print(f"\nMejor k según el codo: {mejor_k}")

# --- predicción de nuevos datos ---
nuevo_encuestado = {
    'age': 35,
    'tv_news_hours': 5,
    'social_media_hours': 10,
    'trust_media': 3,
    'job_tenure_years': 8
}
nuevo_encuestado['valores'] = [nuevo_encuestado[col] for col in columnas_numericas]

prediccion = predecir_knn(nuevo_encuestado, k=mejor_k)
print(f"\nPredicción para nuevo encuestado: {prediccion}")