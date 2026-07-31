import matplotlib.pyplot as plt
import seaborn as sns

# 1. Datos reales del Índice de Morosidad (IMOR)
trimestres = ['Q1', 'Q2', 'Q3', 'Q4', 'Q5']
imor = [2.1, 2.2, 2.4, 3.8, 4.1]

# 2. Configuración de estilo ético y corporativo
sns.set_theme(style="whitegrid")
fig, ax = plt.subplots(figsize=(8, 5))

# Limitar líneas de cuadrícula para evitar ruido visual (Principio Gestalt)
ax.grid(True, axis='y', linestyle='--', alpha=0.5)
ax.grid(False, axis='x')

# 3. Gráfico de líneas honesto (Muestra la pendiente real del riesgo)
# Usamos un color gris para el pasado y rojo para alertar la crisis actual
linea = ax.plot(trimestres, imor, color='#A9A9A9', linewidth=3, marker='o', markersize=8)

# Resaltar en rojo los trimestres que superan el umbral de alerta del banco (3.0%)
for i in range(len(trimestres)):
    if imor[i] > 3.0:
        ax.plot(trimestres[i], imor[i], color='#D9534F', marker='o', markersize=10)

# 4. Línea de referencia ética: Umbral regulatorio/institucional
ax.axhline(y=3.0, color='#D9534F', linestyle=':', linewidth=1.5, label='Umbral de Alerta (3.0%)')

# 5. Eje Y ético: Inicia estrictamente en 0% para ver la proporción real
ax.set_ylim(0, 6.0)

# 6. Remover bordes innecesarios
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_visible(False)

# 7. Etiquetas de datos directas para evitar ambigüedad
for i, txt in enumerate(imor):
    color_texto = '#D9534F' if txt > 3.0 else '#444444'
    peso_texto = 'bold' if txt > 3.0 else 'normal'
    ax.annotate(f"{txt}%", (trimestres[i], imor[i]), textcoords="offset points", 
                xytext=(0,10), ha='center', fontweight=peso_texto, color=color_texto)

# 8. Títulos con jerarquía y enfoque de Gobierno del CoE
ax.set_title("Evolución del Índice de Morosidad (IMOR)", fontsize=14, fontweight='bold', pad=15, loc='left')
ax.text(x=-0.2, y=5.5, s="Alerta de Riesgo: Los trimestres Q4 y Q5 superan el umbral regulatorio del 3.0%.", 
        fontsize=11, color='#555555')

plt.tight_layout()
plt.savefig('refactorizacion.png', dpi=300, bbox_inches='tight')
plt.show()
