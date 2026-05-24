from model import UniversityModel
import matplotlib.pyplot as plt
import matplotlib.animation as animation
from matplotlib.colors import LinearSegmentedColormap
import numpy as np


WIDTH = 100
HEIGHT = 100
N_STUDENTS = 50
N_TEACHERS = 10
N_STAFF = 5
N_CLEANERS = 10

print("=" * 60)
print(" SIMULATION PROPRETÉ UNIVERSITÉ")
print("=" * 60)
print("\n Initialisation du modèle...")
model = UniversityModel(
    width=WIDTH, 
    height=HEIGHT, 
    n_students=N_STUDENTS, 
    n_teachers=N_TEACHERS,
    n_staff=N_STAFF, 
    n_cleaners=N_CLEANERS
)
print(" Modèle initialisé avec succès!")
print(f"   • {N_STUDENTS} étudiants")
print(f"   • {N_TEACHERS} enseignants")
print(f"   • {N_STAFF} administratifs")
print(f"   • {N_CLEANERS} nettoyeurs")

fig = plt.figure(figsize=(16, 5))
fig.suptitle('Simulation Propreté Université', fontsize=16, fontweight='bold')

gs = fig.add_gridspec(1, 3, width_ratios=[2, 1, 1], hspace=0.3)
ax1 = fig.add_subplot(gs[0])
ax2 = fig.add_subplot(gs[1])
ax3 = fig.add_subplot(gs[2])

colors = ['#FF0000', '#FF6347', '#FFD700', '#FFFFE0', '#90EE90', '#00FF00']
n_bins = 100
cmap = LinearSegmentedColormap.from_list('cleanliness', colors, N=n_bins)

def update(frame):
    model.step()
    
    ax1.clear()
    ax2.clear()
    ax3.clear()
    
    ax1.set_title(f'Carte de l\'université - Étape {frame}', fontsize=12, fontweight='bold')
    ax1.set_xlim(-0.5, model.width - 0.5)
    ax1.set_ylim(-0.5, model.height - 0.5)
    ax1.set_aspect('equal')
    
    im = ax1.imshow(model.grid_cleanliness.T, 
                    cmap=cmap, 
                    origin='lower', 
                    vmin=0, vmax=1,
                    extent=[-0.5, model.width - 0.5, -0.5, model.height - 0.5],
                    interpolation='nearest',
                    alpha=0.8)
    
    students_x, students_y = [], []
    teachers_x, teachers_y = [], []
    staff_x, staff_y = [], []
    cleaners_x, cleaners_y = [], []
    
    for agent in model.agents:
        x, y = agent.pos
        if hasattr(agent, 'agent_type'):
            if agent.agent_type == 'student':
                students_x.append(x)
                students_y.append(y)
            elif agent.agent_type == 'teacher':
                teachers_x.append(x)
                teachers_y.append(y)
            elif agent.agent_type == 'staff':
                staff_x.append(x)
                staff_y.append(y)
            elif agent.agent_type == 'cleaner':
                cleaners_x.append(x)
                cleaners_y.append(y)
    
    if students_x:
        ax1.scatter(students_x, students_y, c='green', s=80, alpha=0.9, 
                   edgecolors='black', linewidth=1, label='Étudiants', marker='o')
    if teachers_x:
        ax1.scatter(teachers_x, teachers_y, c='purple', s=80, alpha=0.9,
                   edgecolors='black', linewidth=1, label='Enseignants', marker='s')
    if staff_x:
        ax1.scatter(staff_x, staff_y, c='orange', s=80, alpha=0.9,
                   edgecolors='black', linewidth=1, label='Administratifs', marker='^')
    if cleaners_x:
        ax1.scatter(cleaners_x, cleaners_y, c='blue', s=120, alpha=0.9,
                   edgecolors='black', linewidth=2, label='Nettoyeurs', marker='*')
    
    ax1.grid(True, alpha=0.2, linewidth=0.5)
    ax1.set_xlabel('X', fontsize=10)
    ax1.set_ylabel('Y', fontsize=10)
    ax1.legend(loc='upper right', fontsize=8, framealpha=0.9)
    
    if frame == 0:
        cbar = plt.colorbar(im, ax=ax1, fraction=0.046, pad=0.04)
        cbar.set_label('Propreté (Sale → Propre)', rotation=270, labelpad=20, fontsize=9)
    
    ax2.set_title('Évolution de la propreté', fontsize=11, fontweight='bold')
    
    data = model.datacollector.get_model_vars_dataframe()
    
    if len(data) > 0:
        ax2.plot(data.index, data["Average Cleanliness"], 
                color="green", linewidth=2.5, label="Propreté moyenne")
        ax2.axhline(y=0.5, color='orange', linestyle='--', alpha=0.6, 
                   linewidth=1.5, label="Seuil moyen (50%)")
        ax2.fill_between(data.index, 0, data["Average Cleanliness"], 
                        alpha=0.3, color='green')
        ax2.set_xlabel("Étapes", fontsize=9)
        ax2.set_ylabel("Propreté", fontsize=9)
        ax2.set_ylim(0, 1)
        ax2.legend(fontsize=8, loc='best')
        ax2.grid(True, alpha=0.3, linestyle=':', linewidth=0.8)
        
        avg_clean = model.compute_average_cleanliness()
        stats_text = f'Actuel: {avg_clean:.1%}'
        ax2.text(0.98, 0.02, stats_text,
                transform=ax2.transAxes,
                verticalalignment='bottom',
                horizontalalignment='right',
                bbox=dict(boxstyle='round', facecolor='white', alpha=0.8, edgecolor='green'),
                fontsize=9, fontweight='bold')
    
    ax3.set_title('Distribution de propreté', fontsize=11, fontweight='bold')
    
    if len(data) > 0:
        ax3.plot(data.index, data["Dirty Cells"], 
                color="red", linewidth=2, label="Cellules sales", marker='')
        ax3.plot(data.index, data["Very Clean Cells"], 
                color="blue", linewidth=2, label="Cellules propres", marker='')
        ax3.fill_between(data.index, 0, data["Dirty Cells"], 
                        alpha=0.3, color='red')
        ax3.fill_between(data.index, 0, data["Very Clean Cells"], 
                        alpha=0.3, color='blue')
        ax3.set_xlabel("Étapes", fontsize=9)
        ax3.set_ylabel("Nombre de cellules", fontsize=9)
        ax3.legend(fontsize=8, loc='best')
        ax3.grid(True, alpha=0.3, linestyle=':', linewidth=0.8)
        
        dirty = model.count_dirty_cells()
        clean = model.count_very_clean_cells()
        total = model.width * model.height
        
        stats_text = f'Sales: {dirty}\nPropres: {clean}\nTotal: {total}'
        ax3.text(0.98, 0.98, stats_text,
                transform=ax3.transAxes,
                verticalalignment='top',
                horizontalalignment='right',
                bbox=dict(boxstyle='round', facecolor='white', alpha=0.8),
                fontsize=8)
    
    plt.tight_layout()

print("\nLancement de l'animation...")
print("\nLégende:")
print("   Vert   = Étudiant (cercle)")
print("   Violet = Enseignant (carré)")
print("   Orange = Administratif (triangle)")
print("   Bleu   = Nettoyeur (étoile)")
print("\nFond de couleur:")
print("   Vert   = Très propre (> 80%)")
print("   Jaune  = Propre (60-80%)")
print("   Orange = Sale (40-60%)")
print("   Rouge  = Très sale (< 40%)")
print("\nFermez la fenêtre pour arrêter")
print("=" * 60)
print()

ani = animation.FuncAnimation(fig, update, frames=500, interval=100, repeat=True)

plt.show()

print("\nSimulation terminée!")