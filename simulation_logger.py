"""
Système de logging détaillé pour la simulation
Enregistre chaque action de chaque agent
"""
from model import UniversityModel
from datetime import datetime
import json

class SimulationLogger:
    """Logger qui enregistre toutes les actions des agents"""
    
    def __init__(self):
        self.logs = []
        self.step_number = 0
        self.agent_stats = {}
        
    def log_action(self, step, agent_id, agent_type, action, position, cleanliness_before, cleanliness_after, details=""):
        """Enregistre une action d'agent"""
        log_entry = {
            'step': step,
            'agent_id': agent_id,
            'agent_type': agent_type,
            'action': action,
            'position': position,
            'cleanliness_before': cleanliness_before,
            'cleanliness_after': cleanliness_after,
            'impact': cleanliness_after - cleanliness_before,
            'details': details
        }
        self.logs.append(log_entry)
        
        # Statistiques par agent
        if agent_id not in self.agent_stats:
            self.agent_stats[agent_id] = {
                'type': agent_type,
                'move': 0,
                'litter': 0,
                'clean': 0,
                'unknown': 0,  # 🔧 CORRECTION: Ajout de la clé 'unknown'
                'total_impact': 0.0
            }
        
        # 🔧 CORRECTION: Vérifier si l'action existe avant de l'incrémenter
        if action in self.agent_stats[agent_id]:
            self.agent_stats[agent_id][action] += 1
        else:
            # Si l'action n'est pas reconnue, la compter comme 'unknown'
            self.agent_stats[agent_id]['unknown'] += 1
            
        self.agent_stats[agent_id]['total_impact'] += (cleanliness_after - cleanliness_before)

def run_logged_simulation(n_steps=50, n_students=10, n_teachers=3, n_staff=2, n_cleaners=2):
    """Exécute une simulation avec logging détaillé"""
    
    print("=" * 80)
    print("🎬 SIMULATION AVEC LOGGING DÉTAILLÉ")
    print("=" * 80)
    print(f"\n📋 Configuration:")
    print(f"   • Étapes: {n_steps}")
    print(f"   • Étudiants: {n_students}")
    print(f"   • Enseignants: {n_teachers}")
    print(f"   • Administratifs: {n_staff}")
    print(f"   • Nettoyeurs: {n_cleaners}")
    print(f"   • Total agents: {n_students + n_teachers + n_staff + n_cleaners}")
    
    # Créer le logger
    logger = SimulationLogger()
    
    # Créer le modèle (grille plus petite pour plus de lisibilité)
    print("\n🚀 Initialisation du modèle...")
    model = UniversityModel(
        width=10, 
        height=10,
        n_students=n_students,
        n_teachers=n_teachers,
        n_staff=n_staff,
        n_cleaners=n_cleaners
    )
    
    # Mapper les agents avec leurs IDs
    agent_map = {}
    for agent in model.agents:
        agent_map[agent.unique_id] = agent
    
    print("✅ Modèle initialisé!\n")
    print("🎬 Démarrage de la simulation...\n")
    
    # Exécuter la simulation avec logging
    for step in range(n_steps):
        print(f"⏱️  Étape {step + 1}/{n_steps}...")
        
        # Sauvegarder l'état avant
        cleanliness_before = model.grid_cleanliness.copy()
        
        # Obtenir la liste des agents et leurs positions avant
        agents_before_state = {}
        for agent in model.agents:
            agents_before_state[agent.unique_id] = {
                'pos': agent.pos,
                'type': agent.agent_type
            }
        
        # Exécuter un pas de simulation
        agents_list = list(model.agents)
        model.random.shuffle(agents_list)
        
        for agent in agents_list:
            agent_id = agent.unique_id
            agent_type = agent.agent_type
            pos_before = agent.pos
            cleanliness_cell_before = cleanliness_before[pos_before]
            
            # L'agent agit
            agent.step()
            
            pos_after = agent.pos
            cleanliness_cell_after = model.grid_cleanliness[pos_after]
            
            # Déterminer l'action effectuée
            action = getattr(agent, 'last_action', 'move')  # 🔧 CORRECTION: Par défaut 'move' au lieu de 'unknown'
            
            # Détails supplémentaires
            details = ""
            if action == "move":
                if pos_before != pos_after:
                    details = f"Déplacement de {pos_before} → {pos_after}"
                else:
                    details = f"Reste à {pos_before}"
            elif action == "litter":
                details = f"A jeté des ordures à {pos_after}"
            elif action == "clean":
                details = f"A nettoyé à {pos_after}"
            else:
                details = f"Action: {action} à {pos_after}"
            
            # Logger l'action
            logger.log_action(
                step=step + 1,
                agent_id=agent_id,
                agent_type=agent_type,
                action=action,
                position=pos_after,
                cleanliness_before=cleanliness_cell_before,
                cleanliness_after=cleanliness_cell_after,
                details=details
            )
        
        # Dégradation naturelle
        model.natural_degradation()
        model.datacollector.collect(model)
    
    print("\n✅ Simulation terminée!")
    return logger, model

def generate_detailed_markdown_report(logger, model):
    """Génère un rapport markdown ultra-détaillé"""
    
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    
    report = f"""# 📊 RAPPORT DÉTAILLÉ DE SIMULATION - Actions par Agent

**Date:** {timestamp}

**Configuration:**
- Grille: {model.width}×{model.height} cellules
- Total agents: {len(logger.agent_stats)}
- Total actions enregistrées: {len(logger.logs)}

---

## 📋 JOURNAL COMPLET DES ACTIONS

### Format du tableau:
- **Étape**: Numéro de l'étape de simulation
- **Agent ID**: Identifiant unique de l'agent
- **Type**: Type d'agent (student/teacher/staff/cleaner)
- **Action**: Ce que l'agent a fait (move/litter/clean)
- **Position**: Coordonnées (x, y)
- **Propreté Avant**: État de la cellule avant l'action
- **Propreté Après**: État de la cellule après l'action
- **Impact**: Changement causé par l'action
- **Détails**: Description de l'action

---

"""
    
    # Tableau des actions (limité aux 500 premières pour la lisibilité)
    report += "### 📝 Tableau des Actions (chronologique)\n\n"
    report += "| Étape | Agent ID | Type | Action | Position | Prop. Avant | Prop. Après | Impact | Détails |\n"
    report += "|-------|----------|------|--------|----------|-------------|-------------|--------|----------|\n"
    
    max_logs = min(500, len(logger.logs))  # Limiter pour ne pas avoir un fichier trop gros
    
    for log in logger.logs[:max_logs]:
        report += f"| {log['step']} | "
        report += f"Agent-{log['agent_id']} | "
        report += f"{log['agent_type']} | "
        report += f"**{log['action']}** | "
        report += f"{log['position']} | "
        report += f"{log['cleanliness_before']:.2%} | "
        report += f"{log['cleanliness_after']:.2%} | "
        
        # Colorier l'impact
        impact = log['impact']
        if impact > 0:
            report += f"🟢 +{impact:.2%} | "
        elif impact < 0:
            report += f"🔴 {impact:.2%} | "
        else:
            report += f"⚪ 0% | "
        
        report += f"{log['details']} |\n"
    
    if len(logger.logs) > max_logs:
        report += f"\n*Note: Seules les {max_logs} premières actions sont affichées. Total: {len(logger.logs)} actions.*\n"
    
    # Statistiques par agent
    report += f"\n---\n\n## 📊 STATISTIQUES PAR AGENT\n\n"
    report += "### Tableau récapitulatif des actions\n\n"
    report += "| Agent ID | Type | Déplacements | Jeter Ordures | Nettoyages | Actions Inconnues | Impact Total | Impact Moyen |\n"
    report += "|----------|------|--------------|---------------|------------|-------------------|--------------|---------------|\n"
    
    for agent_id, stats in sorted(logger.agent_stats.items()):
        total_actions = stats['move'] + stats['litter'] + stats['clean'] + stats.get('unknown', 0)
        avg_impact = stats['total_impact'] / total_actions if total_actions > 0 else 0
        
        report += f"| Agent-{agent_id} | "
        report += f"{stats['type']} | "
        report += f"{stats['move']} | "
        report += f"{stats['litter']} | "
        report += f"{stats['clean']} | "
        report += f"{stats.get('unknown', 0)} | "
        
        # Colorier l'impact total
        if stats['total_impact'] > 0:
            report += f"🟢 +{stats['total_impact']:.3f} | "
        elif stats['total_impact'] < 0:
            report += f"🔴 {stats['total_impact']:.3f} | "
        else:
            report += f"⚪ 0.000 | "
        
        report += f"{avg_impact:.3f} |\n"
    
    # Agrégation par type d'agent
    report += f"\n---\n\n## 📈 AGRÉGATION PAR TYPE D'AGENT\n\n"
    
    type_stats = {}
    for agent_id, stats in logger.agent_stats.items():
        agent_type = stats['type']
        if agent_type not in type_stats:
            type_stats[agent_type] = {
                'count': 0,
                'move': 0,
                'litter': 0,
                'clean': 0,
                'unknown': 0,
                'total_impact': 0.0
            }
        
        type_stats[agent_type]['count'] += 1
        type_stats[agent_type]['move'] += stats['move']
        type_stats[agent_type]['litter'] += stats['litter']
        type_stats[agent_type]['clean'] += stats['clean']
        type_stats[agent_type]['unknown'] += stats.get('unknown', 0)
        type_stats[agent_type]['total_impact'] += stats['total_impact']
    
    report += "| Type Agent | Nombre | Total Dépl. | Total Jeter | Total Nettoyer | Actions Inconnues | Impact Moyen/Agent |\n"
    report += "|------------|--------|-------------|-------------|----------------|-------------------|-----------------|\n"
    
    for agent_type, stats in sorted(type_stats.items()):
        avg_impact = stats['total_impact'] / stats['count'] if stats['count'] > 0 else 0
        
        report += f"| {agent_type} | "
        report += f"{stats['count']} | "
        report += f"{stats['move']} | "
        report += f"{stats['litter']} | "
        report += f"{stats['clean']} | "
        report += f"{stats['unknown']} | "
        report += f"{avg_impact:.3f} |\n"
    
    # Actions par étape
    report += f"\n---\n\n## ⏱️ ANALYSE TEMPORELLE\n\n"
    report += "### Actions par étape\n\n"
    
    step_analysis = {}
    for log in logger.logs:
        step = log['step']
        if step not in step_analysis:
            step_analysis[step] = {'move': 0, 'litter': 0, 'clean': 0, 'unknown': 0, 'total_impact': 0.0}
        
        action = log['action']
        if action in step_analysis[step]:
            step_analysis[step][action] += 1
        else:
            step_analysis[step]['unknown'] += 1
        step_analysis[step]['total_impact'] += log['impact']
    
    report += "| Étape | Déplacements | Jeter | Nettoyer | Impact Total | Prop. Moyenne |\n"
    report += "|-------|--------------|-------|----------|--------------|---------------|\n"
    
    # Obtenir les données de propreté
    data = model.datacollector.get_model_vars_dataframe()
    
    for step in sorted(step_analysis.keys())[:50]:  # Limiter à 50 étapes
        stats = step_analysis[step]
        avg_cleanliness = data.loc[step - 1, 'Average Cleanliness'] if step - 1 < len(data) else 0
        
        report += f"| {step} | "
        report += f"{stats['move']} | "
        report += f"{stats['litter']} | "
        report += f"{stats['clean']} | "
        report += f"{stats['total_impact']:.3f} | "
        report += f"{avg_cleanliness:.2%} |\n"
    
    # Événements remarquables
    report += f"\n---\n\n## 🎯 ÉVÉNEMENTS REMARQUABLES\n\n"
    
    # Plus grand nettoyage
    clean_logs = [log for log in logger.logs if log['action'] == 'clean']
    if clean_logs:
        max_clean = max(clean_logs, key=lambda x: x['impact'])
        report += f"### 🧹 Plus grand nettoyage\n"
        report += f"- **Agent:** Agent-{max_clean['agent_id']} ({max_clean['agent_type']})\n"
        report += f"- **Étape:** {max_clean['step']}\n"
        report += f"- **Position:** {max_clean['position']}\n"
        report += f"- **Impact:** +{max_clean['impact']:.2%}\n\n"
    
    # Pire salissage
    litter_logs = [log for log in logger.logs if log['action'] == 'litter']
    if litter_logs:
        max_litter = min(litter_logs, key=lambda x: x['impact'])
        report += f"### 🗑️ Pire salissage\n"
        report += f"- **Agent:** Agent-{max_litter['agent_id']} ({max_litter['agent_type']})\n"
        report += f"- **Étape:** {max_litter['step']}\n"
        report += f"- **Position:** {max_litter['position']}\n"
        report += f"- **Impact:** {max_litter['impact']:.2%}\n\n"
    
    # Agent le plus actif en nettoyage
    if logger.agent_stats:
        most_cleaning = max(logger.agent_stats.items(), key=lambda x: x[1]['clean'])
        report += f"### ⭐ Agent le plus nettoyeur\n"
        report += f"- **Agent:** Agent-{most_cleaning[0]} ({most_cleaning[1]['type']})\n"
        report += f"- **Nettoyages:** {most_cleaning[1]['clean']}\n"
        report += f"- **Impact total:** +{most_cleaning[1]['total_impact']:.3f}\n\n"
        
        # Agent le plus salissant
        most_littering = max(logger.agent_stats.items(), key=lambda x: x[1]['litter'])
        report += f"### 💩 Agent le plus salissant\n"
        report += f"- **Agent:** Agent-{most_littering[0]} ({most_littering[1]['type']})\n"
        report += f"- **Salissages:** {most_littering[1]['litter']}\n"
        report += f"- **Impact total:** {most_littering[1]['total_impact']:.3f}\n\n"
    
    # Résumé final
    report += f"\n---\n\n## 📌 RÉSUMÉ GLOBAL\n\n"
    
    total_moves = sum(s['move'] for s in logger.agent_stats.values())
    total_litters = sum(s['litter'] for s in logger.agent_stats.values())
    total_cleans = sum(s['clean'] for s in logger.agent_stats.values())
    total_unknowns = sum(s.get('unknown', 0) for s in logger.agent_stats.values())
    total_impact = sum(s['total_impact'] for s in logger.agent_stats.values())
    
    report += f"| Métrique | Valeur |\n"
    report += f"|----------|--------|\n"
    report += f"| Total déplacements | {total_moves} |\n"
    report += f"| Total salissages | {total_litters} |\n"
    report += f"| Total nettoyages | {total_cleans} |\n"
    report += f"| Actions inconnues | {total_unknowns} |\n"
    report += f"| Impact net total | {total_impact:.3f} |\n"
    report += f"| Propreté initiale | {data['Average Cleanliness'].iloc[0]:.2%} |\n"
    report += f"| Propreté finale | {data['Average Cleanliness'].iloc[-1]:.2%} |\n"
    report += f"| Variation | {(data['Average Cleanliness'].iloc[-1] - data['Average Cleanliness'].iloc[0]):.2%} |\n"
    
    report += f"\n---\n\n*Rapport généré automatiquement - Simulation Multi-Agents*\n"
    
    return report

def main():
    """Fonction principale"""
    
    # Exécuter la simulation avec logging
    logger, model = run_logged_simulation(
        n_steps=50,  # 50 étapes pour avoir un rapport lisible
        n_students=10,
        n_teachers=3,
        n_staff=2,
        n_cleaners=2
    )
    
    print("\n" + "=" * 80)
    print("📝 Génération du rapport détaillé...")
    print("=" * 80)
    
    # Générer le rapport
    report = generate_detailed_markdown_report(logger, model)
    
    # Sauvegarder
    filename = f"rapport_detaille_{datetime.now().strftime('%Y%m%d_%H%M%S')}.md"
    with open(filename, 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n✅ Rapport généré!")
    print(f"📄 Fichier: {filename}")
    print(f"📊 Actions enregistrées: {len(logger.logs)}")
    print(f"👥 Agents suivis: {len(logger.agent_stats)}")
    
    # Afficher un aperçu
    print("\n" + "=" * 80)
    print("📋 APERÇU (100 premières lignes)")
    print("=" * 80)
    lines = report.split('\n')
    print('\n'.join(lines[:100]))
    if len(lines) > 100:
        print(f"\n... ({len(lines) - 100} lignes restantes)")
    
    return filename

if __name__ == "__main__":
    filename = main()
    print(f"\n🎉 Rapport détaillé généré: {filename}")
    print("📖 Ouvrez ce fichier avec un lecteur markdown pour une belle présentation!")