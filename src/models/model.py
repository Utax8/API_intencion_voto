# app/model/knn_model.py
import csv
import matplotlib.pyplot as plt

# --- leer datos ---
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

# --- cargar y preparar datos ---
encabezados, datos = leer_csv('src/models/voter_intentions_3000.csv')
columnas_numericas = ['age', 'tv_news_hours', 'social_media_hours', 'trust_media', 'job_tenure_years']

entrenamiento = []
for d in datos:
    if d['intended_vote'] is None:
        continue
    valores = [d[col] for col in columnas_numericas]
    if sum(1 for v in valores if v is not None) >= 3:
        entrenamiento.append({
            'valores': valores,
            'voto': d['intended_vote'],
            'id': len(entrenamiento)
        })

# --- función Pearson ---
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

# --- KNN ---
def predecir_knn(nuevo, k=5):
    similitudes = []
    nuevo_vals = nuevo['valores']
    for vecino in entrenamiento:
        sim = pearson(nuevo_vals, vecino['valores'])
        similitudes.append((sim, vecino['voto']))
    similitudes.sort(key=lambda x: x[0], reverse=True)
    top_k = similitudes[:k]
    votos = {}
    for sim, voto in top_k:
        votos[voto] = votos.get(voto, 0) + sim
    return max(votos, key=votos.get) if votos else "Indeterminado"

# --- API callable ---
def predecir_nuevo(datos_nuevos: dict, k: int = 5):
    """Predice el voto para un nuevo encuestado."""
    nuevo = {**datos_nuevos}
    nuevo['valores'] = [nuevo[col] for col in columnas_numericas]
    return predecir_knn(nuevo, k)
