import time

class TrafficLight:
    def __init__(self, enregistreur_bd):
        self.etat = "NS_VERT"  # État initial : NS Vert, EO Rouge
        self.dernier_changement = time.time()
        self.enregistreur_bd = enregistreur_bd
        self.scenario = None
        self.mode = "AUTO" # 
        self.clignotant = False # Pour le mode nuit
        self.etat_clignotant = False 
        
    def definir_scenario(self, config_scenario):
        self.scenario = config_scenario
        self.mode = self.scenario.get("mode", "AUTO")
       
        if self.scenario.get("type") == "NUIT":
            self.etat = "MODE_NUIT"
            self.clignotant = True
        else:
            self.clignotant = False
            self.etat = "NS_VERT"
            self.dernier_changement = time.time()
            
        self.enregistreur_bd.log_event("FEU", "Changement Scénario", self.etat, self.scenario["name"])

    def mettre_a_jour(self):
        """Mise à jour de l'état du feu en fonction du temps et du scénario."""
        temps_actuel = time.time()
        
        if self.mode == "MANUEL":
            return 
            
        if self.clignotant:
            # Mode Nuit: Clignotement Orange
            if temps_actuel - self.dernier_changement >= 0.5: # Clignote toutes les 0.5s
                self.etat_clignotant = not self.etat_clignotant
                self.dernier_changement = temps_actuel
            return

        # Mode Automatique Cycle Complet
        ecoule = temps_actuel - self.dernier_changement
        
        duree_vert = self.scenario["duree_vert"]
        duree_orange = self.scenario["duree_orange"]
        duree_rouge = 2.0 
        
        # Cycle: NS_VERT -> NS_ORANGE -> TOUT_ROUGE_1 -> EO_VERT -> EO_ORANGE -> TOUT_ROUGE_2
        
        if self.etat == "NS_VERT":
            if ecoule >= duree_vert:
                self.changer_etat("NS_ORANGE")
        elif self.etat == "NS_ORANGE":
            if ecoule >= duree_orange:
                self.changer_etat("TOUT_ROUGE_1")
        elif self.etat == "TOUT_ROUGE_1":
            if ecoule >= duree_rouge:
                self.changer_etat("EO_VERT")
        elif self.etat == "EO_VERT":
            if ecoule >= duree_vert:
                self.changer_etat("EO_ORANGE")
        elif self.etat == "EO_ORANGE":
            if ecoule >= duree_orange:
                self.changer_etat("TOUT_ROUGE_2")
        elif self.etat == "TOUT_ROUGE_2":
            if ecoule >= duree_rouge:
                self.changer_etat("NS_VERT")
        
        elif self.etat == "ROUGE":
             self.changer_etat("NS_VERT")
        elif self.etat == "VERT":
             self.changer_etat("NS_VERT")

    def changer_etat(self, nouvel_etat):
        self.etat = nouvel_etat
        self.dernier_changement = time.time()
        self.enregistreur_bd.log_event("FEU", f"Passage à {self.etat}", self.etat, self.scenario["name"])

    def changement_manuel(self):
        """Force le changement d'état en mode manuel."""
        if self.mode != "MANUEL":
            return
            
        # Cycle simple pour le mode manuel
        if self.etat == "NS_VERT":
            self.changer_etat("NS_ORANGE")
        elif self.etat == "NS_ORANGE":
            self.changer_etat("EO_VERT") # Sauter le rouge pour la vitesse en manuel ,On saute.
        elif self.etat == "EO_VERT":
            self.changer_etat("EO_ORANGE")
        elif self.etat == "EO_ORANGE":
            self.changer_etat("NS_VERT")
        else:
            self.changer_etat("NS_VERT")
            
    def obtenir_couleurs(self):
        """Retourne (couleur_ns, couleur_eo)"""
        if self.clignotant:
            c = "orange" if self.etat_clignotant else "gris"
            return c, c
            
        if self.etat == "NS_VERT":
            return "vert", "rouge"
        elif self.etat == "NS_ORANGE":
            return "orange", "rouge"
        elif self.etat == "TOUT_ROUGE_1":
            return "rouge", "rouge"
        elif self.etat == "EO_VERT":
            return "rouge", "vert"
        elif self.etat == "EO_ORANGE":
            return "rouge", "orange"
        elif self.etat == "TOUT_ROUGE_2":
            return "rouge", "rouge"
        return "rouge", "rouge" # Sécurité par défaut
