# Configuration des différents scénarios

SCENARIOS = {
    "NORMAL": {
        "name": "Circulation Normale",
        "type": "NORMAL",
        "mode": "AUTO",
        "duree_vert": 5.0,
        "duree_orange": 2.0,
        "duree_rouge": 5.0,
        "taux_apparition": 0.02, # Probabilité d'apparition par tick
        "vitesse_voiture": 4.5
    },
    "POINTE": {
        "name": "Heure de Pointe",
        "type": "POINTE",
        "mode": "AUTO",
        "duree_vert": 8.0,
        "duree_orange": 1.0,
        "duree_rouge": 3.0,
        "taux_apparition": 0.08, # Beaucoup de voitures
        "vitesse_voiture": 4.0 # Plus rapide pour la fluidité
    },
    "NUIT": {
        "name": "Faible Circulation (Nuit)",
        "type": "NUIT",
        "mode": "AUTO", # Mais comportement spécial
        "duree_vert": 0,
        "duree_orange": 0,
        "duree_rouge": 0,
        "taux_apparition": 0.01, # Un peu plus de traffic pour tester la fluidité
        "vitesse_voiture": 7.0 # Vitesse très élevée (Nuit)
    },
    "MANUEL": {
        "name": "Mode Manuel",
        "type": "MANUEL",
        "mode": "MANUEL",
        "duree_vert": 0,
        "duree_orange": 0,
        "duree_rouge": 0,
        "taux_apparition": 0.03,
        "vitesse_voiture": 4.5
    }
}
