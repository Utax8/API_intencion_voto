import csv

#Leer los datos
def read_data(archivo):
    with open(archivo, newline='', encoding='utf-8') as f:
        lector = csv.reader(f)
        filas = list(lector)
    
    if len(filas) < 2:
        print("Error: archivo vacío o sin datos")
        return [], []
    
    encabezados = filas[0]
    datos = []
    
    for fila in filas[1:]:
        if len(fila) != len(encabezados):
            continue  # Saltar filas corruptas
        
        registro = {}
        for i, valor in enumerate(fila):
            col = encabezados[i]
            valor = valor.strip()  # Eliminar espacios
            
            if valor == '' or valor in ['NA', 'N/A', 'null', '-']:
                registro[col] = None
            else:
                # Intentar convertir a número
                try:
                    if '.' in valor or '-' in valor:
                        registro[col] = float(valor)
                    else:
                        registro[col] = int(valor)
                except ValueError:
                    registro[col] = valor  # Dejar como texto si no es número
        datos.append(registro)
    
    return encabezados, datos

headers, datos = read_data("voter_intentions_3000.csv")
print (len(datos))

edad = [d['age'] for d in datos if d['age'] is not None]
genero = [d['gender'] for d in datos if d['gender'] is not None]
educacion = [d['education'] for d in datos if d['education'] is not None]
ingresos = [d['income_bracket'] for d in datos if d['income_bracket'] is not None]
voto_intencion = [d['intended_vote'] for d in datos if d['intended_vote'] is not None]
partido = [d['primary_choice'] for d in datos if d['primary_choice'] is not None]
horas_tv = [d['tv_news_hours'] for d in datos if d['tv_news_hours'] is not None]
horas_redes = [d['social_media_hours'] for d in datos if d['social_media_hours'] is not None]
confianza_medios = [d['trust_media'] for d in datos if d['trust_media'] is not None]

#--- inicio de los calculos---

def promedio(lista):
    suma=0
    for i in lista:
        suma += i
    return suma/len(lista)

def conteo(lista):
    conteo = {}
    for i in lista:
        if i not in conteo:
            conteo[i] = 0
        conteo[i] += 1
    return conteo

def correlacion(list1, list2):
    n = 0 
    sum_x = sum_y = sum_xy = sum_x2 = sum_y2 = 0
    for i, j in zip(list1, list2):
        if i is None or j is None: continue
        n += 1
        sum_x += i
        sum_y += j
        sum_xy += i * j
        sum_x2 += i * i
        sum_y2 += j * j
    if n < 2: return 0
    numerador = n * sum_xy
    denominador = ((n * sum_x2 - sum_x ** 2) * (n * sum_y2 - sum_y ** 2)) ** 0.05
    return numerador / denominador

edad_promedio = promedio(edad)
print(f"Edad promedio: {edad_promedio:.1f} años")

# Género
conteo_genero = conteo(genero)
print("\nGénero:")
for g, n in conteo_genero.items():
    porc = n / len(genero) * 100
    print(f"  {g}: {n} ({porc:.1f}%)")

# Intención de voto
conteo_voto = conteo(voto_intencion)
print("\nIntención de voto:")
for v, n in sorted(conteo_voto.items(), key=lambda x: x[1], reverse=True):
    porc = n / len(voto_intencion) * 100
    print(f"  {v}: {n} ({porc:.1f}%)")

pares = [(e, c) for e, c in zip(edad, confianza_medios) if e is not None and c is not None]
if pares:
    edades_pares, confianza_pares = zip(*pares)
    r = correlacion(edades_pares, confianza_pares)
    print(f"\nCorrelación edad-confianza: {r:.3f}")

#--- graficación de los datos---
import matplotlib.pyplot as plt
# --- 1. Histograma de edad ---
plt.figure(figsize=(10, 6))
plt.hist(edad, bins=15, color='lightblue', edgecolor='black')
plt.title('Distribución de Edad', fontsize=16, fontweight='bold')
plt.xlabel('Edad (años)')
plt.ylabel('Frecuencia')
plt.axvline(edad_promedio, color='red', linestyle='--', linewidth=2, label=f'Promedio: {edad_promedio:.1f}')
plt.legend()
plt.grid(axis='y', alpha=0.3)
plt.tight_layout()
plt.show()

# --- 2. Gráfico de barras: intención de voto ---
candidatos = list(conteo_voto.keys())
votos = list(conteo_voto.values())

plt.figure(figsize=(10, 6))
barras = plt.bar(candidatos, votos, color='salmon', edgecolor='black')

for barra in barras:
    altura = barra.get_height()
    plt.text(barra.get_x() + barra.get_width()/2, altura + 0.5,
             f'{int(altura)}', ha='center', fontweight='bold')

plt.title('Intención de Voto', fontsize=16, fontweight='bold')
plt.ylabel('Número de votantes')
plt.xticks(rotation=45)
plt.tight_layout()
plt.show()

# --- 3. Dispersión: edad vs confianza ---
if pares:
    x_vals, y_vals = zip(*pares)
    plt.figure(figsize=(10, 6))
    plt.scatter(x_vals, y_vals, alpha=0.6, color='purple', edgecolor='black')
    plt.title(f'Edad vs Confianza en Medios (r = {r:.3f})')
    plt.xlabel('Edad')
    plt.ylabel('Confianza en medios')
    plt.grid(alpha=0.3)
    plt.tight_layout()
    plt.show()

# --- 4. Gráfico de barras: género ---
generos = list(conteo_genero.keys())
conteos = list(conteo_genero.values())

plt.figure(figsize=(8, 6))
colores = ['lightblue', 'lightpink', 'lightgray'][:len(generos)]
barras = plt.bar(generos, conteos, color=colores, edgecolor='black')

for i, barra in enumerate(barras):
    plt.text(barra.get_x() + barra.get_width()/2, barra.get_height() + 1,
             f'{conteos[i]}', ha='center', fontweight='bold')

plt.title('Distribución por Género')
plt.ylabel('Frecuencia')
plt.tight_layout()
plt.show()
        