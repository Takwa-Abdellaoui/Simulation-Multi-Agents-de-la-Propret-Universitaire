import solara
from mesa.visualization import SolaraViz, make_space_component
from model import UniversityModel
from agents import PersonAgent, CleanerAgent
import matplotlib.pyplot as plt
from matplotlib.figure import Figure

def agent_portrayal(agent):
    if isinstance(agent, CleanerAgent):
        return {
            "color": "tab:blue",
            "size": 50,
        }
    elif isinstance(agent, PersonAgent):
        colors = {
            "student": "tab:green",
            "teacher": "tab:purple",
            "staff": "tab:orange"
        }
        return {
            "color": colors.get(agent.agent_type, "tab:gray"),
            "size": 30,
        }
    return {}

def make_cleanliness_plot(model):
    if isinstance(model, type):
        return solara.Markdown("En attente du modèle...")
    
    fig = Figure(figsize=(5, 3))
    ax = fig.subplots()
    
    try:
        data = model.datacollector.get_model_vars_dataframe()
        if len(data) > 0:
            ax.plot(data.index, data["Average Cleanliness"], 
                    color="green", linewidth=2, label="Propreté moyenne")
            ax.axhline(y=0.5, color='orange', linestyle='--', alpha=0.5)
            ax.set_xlabel("Étapes")
            ax.set_ylabel("Propreté")
            ax.set_ylim(0, 1)
            ax.legend()
            ax.grid(True, alpha=0.3)
            ax.set_title("Évolution de la propreté")
    except Exception as e:
        ax.text(0.5, 0.5, f"Erreur: {e}", ha='center', va='center')
    
    return solara.FigureMatplotlib(fig)

def make_cells_plot(model):
    if isinstance(model, type):
        return solara.Markdown("En attente du modèle...")
    
    fig = Figure(figsize=(5, 3))
    ax = fig.subplots()
    
    try:
        data = model.datacollector.get_model_vars_dataframe()
        if len(data) > 0:
            ax.plot(data.index, data["Dirty Cells"], 
                    color="red", linewidth=2, label="Cellules sales")
            ax.plot(data.index, data["Very Clean Cells"], 
                    color="blue", linewidth=2, label="Cellules propres")
            ax.set_xlabel("Étapes")
            ax.set_ylabel("Nombre")
            ax.legend()
            ax.grid(True, alpha=0.3)
            ax.set_title("Distribution de la propreté")
    except Exception as e:
        ax.text(0.5, 0.5, f"Erreur: {e}", ha='center', va='center')
    
    return solara.FigureMatplotlib(fig)

def make_heatmap(model):
    if isinstance(model, type):
        return solara.Markdown("En attente du modèle...")
    
    fig = Figure(figsize=(6, 5))
    ax = fig.subplots()
    
    try:
        im = ax.imshow(model.grid_cleanliness.T, 
                       cmap='RdYlGn', 
                       origin='lower', 
                       vmin=0, vmax=1,
                       interpolation='nearest')
        
        ax.set_xlabel("X")
        ax.set_ylabel("Y")
        ax.set_title("Carte de propreté")
        fig.colorbar(im, ax=ax, label='Propreté (0=sale, 1=propre)')
    except Exception as e:
        ax.text(0.5, 0.5, f"Erreur: {e}", ha='center', va='center')
    
    return solara.FigureMatplotlib(fig)

def InfoPanel(model):
    with solara.Card("Guide de la simulation"):
        solara.Markdown("""
        ### Légende des agents:
        - **Vert** = Étudiant
        - **Violet** = Enseignant  
        - **Orange** = Administratif
        - **Bleu** = Nettoyeur
        
        ### Comment utiliser:
        1. Ajustez les paramètres avec les sliders ci-dessous
        2. Cliquez sur **Start** pour lancer
        3. Cliquez sur **Pause** pour arrêter
        4. Utilisez **Step** pour avancer pas à pas
        5. Cliquez sur **Reset** pour recommencer
        
        ### Observations possibles:
        - Les agents préfèrent les zones propres
        - L'influence sociale modifie les comportements
        - Les nettoyeurs ciblent les zones sales
        - Émergence de zones critiques (cafétéria, couloirs)
        """)

def StatsPanel(model):
    if isinstance(model, type):
        return solara.Markdown("En attente...")
    
    try:
        avg_clean = model.compute_average_cleanliness()
        dirty = model.count_dirty_cells()
        clean = model.count_very_clean_cells()
        total_cells = model.width * model.height
        
        with solara.Card("Statistiques en temps réel"):
            with solara.Column():
                solara.Markdown(f"**Propreté moyenne:** {avg_clean:.1%}")
                solara.Markdown(f"**Cellules sales (< 40%):** {dirty} / {total_cells}")
                solara.Markdown(f"**Cellules propres (> 80%):** {clean} / {total_cells}")
                solara.Markdown(f"**Agents actifs:** {len(list(model.agents))}")
    except Exception as e:
        return solara.Markdown(f"Erreur: {e}")

model_params = {
    "width": 30,
    "height": 30,
    "n_students": {
        "type": "SliderInt",
        "value": 50,
        "label": "Nombre d'étudiants",
        "min": 10,
        "max": 100,
        "step": 5,
    },
    "n_teachers": {
        "type": "SliderInt",
        "value": 10,
        "label": "Nombre d'enseignants",
        "min": 5,
        "max": 30,
        "step": 5,
    },
    "n_staff": {
        "type": "SliderInt",
        "value": 5,
        "label": "Nombre d'administratifs",
        "min": 2,
        "max": 20,
        "step": 2,
    },
    "n_cleaners": {
        "type": "SliderInt",
        "value": 3,
        "label": "Nombre de nettoyeurs",
        "min": 1,
        "max": 10,
        "step": 1,
    },
}

page = SolaraViz(
    UniversityModel,
    components=[
        InfoPanel,
        StatsPanel,
        make_space_component(agent_portrayal, draw_grid=True),
        make_heatmap,
        make_cleanliness_plot,
        make_cells_plot
    ],
    model_params=model_params,
    name="Simulation Propreté Université"
)