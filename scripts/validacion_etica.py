import matplotlib.pyplot as plt
import seaborn as sns

# 1. Datos del portafolio
meses = ['Ene', 'Feb', 'Mar', 'Abr', 'May', 'Jun']
saldos = [4.2, 4.5, 4.3, 4.8, 5.2, 6.1] # Millones de USD
max_saldo = max(saldos)

# 2. Lienzo base
sns.set_theme(style="white")
fig, ax = plt.subplots(figsize=(8, 4.5))

# 3. Colores y Gráfico
colores = ['#1F77B4' if s == max_saldo else '#D3D3D3' for s in saldos]
barras = ax.bar(meses, saldos, color=colores, width=0.6)

# 4. Limpieza Gestalt
ax.spines['top'].set_visible(False)
ax.spines['right'].set_visible(False)
ax.spines['left'].set_visible(False)
ax.spines['bottom'].set_color('#CCCCCC')
ax.set_ylim(0, max_saldo * 1.25) # Eje Y ético desde 0
ax.get_yaxis().set_visible(False)

# 5. Etiquetas directas
for b in barras:
    val = b.get_height()
    ax.annotate(f'${val}M', xy=(b.get_x() + b.get_width()/2, val),
                xytext=(0, 5), textcoords="offset points",
                ha='center', va='bottom', fontsize=10, fontweight='bold', color='#333333')

# 6. Títulos Narrativos
ax.set_title("El portafolio de captación consolidó su máximo histórico en Junio", 
             fontsize=13, fontweight='bold', pad=15, loc='left', color='#111111')
ax.text(x=-0.5, y=max_saldo * 1.15, s="Saldos mensuales comerciales. Fuente: Data Lake Core Bancario.", 
        fontsize=10, color='#666666')

plt.tight_layout()
plt.show()
plt.savefig('../reportes/validacion_etica.png', dpi=300, bbox_inches='tight')