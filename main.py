import turtle
import time
import tkinter as tk
from tkinter import messagebox, ttk, filedialog
import csv
from database import Database
from gui import UnifiedTrafficScene
from traffic_light import TrafficLight
from vehicles import VehicleManager
from scenarios import SCENARIOS

class UnifiedApp:
   
    def __init__(self):
        self.bd = Database()
        
        
        self.etat_sim = "STOPPED" 
        self.cles_scenario = list(SCENARIOS.keys())
        self.index_scenario_actuel = 0
        # On commence par le premier scénario par défaut (souvent "NORMAL")
        self.cle_scenario_actuel = self.cles_scenario[0]

        
       
        self.feu_tricolore = TrafficLight(self.bd)
        # Gestionnaire des véhicules (création, mouvement, collision)
        self.gestionnaire_vehicules = VehicleManager(self.bd)
        
        # Log système du démarrage
        self.logger_etat("SYSTEM", "Démarrage Application Unifiée")
        
       
        # On passe 'gerer_clic' comme callback pour gérer les interactions boutons de l'interface.
        self.scene = UnifiedTrafficScene(self.gerer_clic)
        
        # Suivi de l'état précédent des feux pour ne logger que les changement
        self.prec_ns = None # Nord-Sud
        self.prec_eo = None # Est-Ouest
        
        # Application du scénario initial
        self.appliquer_scenario(self.cle_scenario_actuel)
        
        # 5. Configuration de la Boucle de Jeu
        self.en_cours = True
        self.dernier_temps = time.time()
        
        # Démarrage de la boucle de mise à jour
        self.boucle_principale()
        
        # Démarrage de la boucle principale Turtle 
        turtle.mainloop()

    def logger_etat(self, type_action, action, etat_feu=None, scenario=None):
       
        # Utiliser le scénario actuel si non spécifié
        if scenario is None:
            scenario = self.cle_scenario_actuel
        
        # Récupérer l'état des feux si non spécifié
        if etat_feu is None:
            ns, ew = self.feu_tricolore.obtenir_couleurs()
            etat_feu = f"NS:{ns}|EW:{ew}"

       
        action_id = self.bd.log_action(type_action, action, etat_feu, scenario)
        
       
        self.bd.log_vehicle_snapshot(action_id, self.gestionnaire_vehicules.vehicules)

    def gerer_clic(self, btn_name):
        """
        Gestionnaire des clics sur les boutons de l'interface graphique.
        Appelé depuis gui.py.
        """
        print(f"Action reçue : {btn_name}")
        
        if btn_name == 'play':
            self.demarrer()
        elif btn_name == 'pause':
            self.mettre_en_pause()
        elif btn_name == 'stop':
            self.arreter()
        elif btn_name == 'reset':
            self.reinitialiser()
        elif btn_name.startswith('scen_'):
            # Extraction du nom du scénario (ex: 'scen_NUIT' -> 'NUIT')
            key = btn_name.replace('scen_', '')
            self.appliquer_scenario(key)
        elif btn_name == 'manual_change':
            self.changement_manuel()
        elif btn_name == 'view_logs':
            self.ouvrir_visualiseur_logs()

    def ouvrir_visualiseur_logs(self):
      
        viewer = tk.Toplevel()
        viewer.title("Visualisateur de Logs")
        viewer.geometry("800x600")
        
        # Système d'onglets
        tab_control = ttk.Notebook(viewer)
        
        tab_actions = ttk.Frame(tab_control)
        tab_vehicles = ttk.Frame(tab_control)
        
        tab_control.add(tab_actions, text='Actions')
        tab_control.add(tab_vehicles, text='Véhicules')
        tab_control.pack(expand=1, fill="both")
        
        # --- Onglet Actions ---
        cols_actions = ('ID', 'Timestamp', 'Type', 'Action', 'Etat Feu', 'Scenario')
        tree_actions = ttk.Treeview(tab_actions, columns=cols_actions, show='headings')
        for col in cols_actions:
            tree_actions.heading(col, text=col)
            tree_actions.column(col, width=100)
        
        # Barre de défilement pour Actions
        sb_actions = ttk.Scrollbar(tab_actions, orient="vertical", command=tree_actions.yview)
        tree_actions.configure(yscrollcommand=sb_actions.set)
        sb_actions.pack(side="right", fill="y")
        tree_actions.pack(side="left", fill="both", expand=True)
        
        # Chargement des Données Actions
        actions_data = self.bd.fetch_all_actions()
        for row in actions_data:
            tree_actions.insert("", "end", values=row)
            
        # Cadre bouton pour Actions
        btn_frame_actions = tk.Frame(tab_actions)
        btn_frame_actions.pack(side="bottom", fill="x", pady=10)
        
        # --- Onglet Véhicules ---
        cols_vehicles = ('ID', 'Action ID', 'ID Voiture', 'Pos X', 'Pos Y', 'Vitesse')
        tree_vehicles = ttk.Treeview(tab_vehicles, columns=cols_vehicles, show='headings')
        for col in cols_vehicles:
            tree_vehicles.heading(col, text=col)
            tree_vehicles.column(col, width=80)
            
        # Barre de défilement pour Véhicules
        sb_vehicles = ttk.Scrollbar(tab_vehicles, orient="vertical", command=tree_vehicles.yview)
        tree_vehicles.configure(yscrollcommand=sb_vehicles.set)
        sb_vehicles.pack(side="right", fill="y")
        tree_vehicles.pack(side="left", fill="both", expand=True)
        
        # Chargement des Données Véhicules
        vehicles_data = self.bd.fetch_all_vehicle_logs()
       
        for row in vehicles_data[:2000]: 
            tree_vehicles.insert("", "end", values=row)

        # --- EXPORT GLOBAL ---
        def export_unified_log():
            try:
                filename = self.bd.export_logs_to_csv()
                messagebox.showinfo("Succès", f"Journal unifié exporté avec succès :\n{filename}")
                # Ouvrir automatiquement le dossier contenant le fichier généré
                import os
                folder = os.path.dirname(os.path.abspath(filename))
                os.startfile(folder)
            except Exception as e:
                messagebox.showerror("Erreur", f"Erreur lors de l'export : {e}")

        btn_export = tk.Button(viewer, text="Exporter Journal Unifié (CSV Élégant)", command=export_unified_log, bg="#4ECDC4", font=("Arial", 10, "bold"))
        btn_export.pack(pady=10, fill="x", padx=20)

    def appliquer_scenario(self, key):
        """Applique un nouveau scénario de trafic."""
        self.cle_scenario_actuel = key
        config = SCENARIOS[key]
        self.feu_tricolore.definir_scenario(config)
        self.logger_etat("SCENARIO", f"Activation {key}")
        
        # Mise à jour visuelle des boutons 
        self.scene.definir_scenario_actif(key)

    def passer_au_scenario_suivant(self):
        """Passe au scénario suivant dans la liste (Cycle)."""
        self.index_scenario_actuel = (self.index_scenario_actuel + 1) % len(self.cles_scenario)
        key = self.cles_scenario[self.index_scenario_actuel]
        self.appliquer_scenario(key)

    def demarrer(self):
        """Lance ou reprend la simulation."""
        if self.etat_sim != "RUNNING":
            self.etat_sim = "RUNNING"
            self.logger_etat("SIMULATION", "Play")

    def mettre_en_pause(self):
        """Met la simulation en pause."""
        if self.etat_sim == "RUNNING":
            self.etat_sim = "PAUSED"
            self.logger_etat("SIMULATION", "Pause")

    def arreter(self):
        """Arrête la simulation et réinitialise les données."""
        self.etat_sim = "STOPPED"
        self.logger_etat("SIMULATION", "Stop")
        self.reinitialiser_donnees_simulation()

    def reinitialiser(self):
        """Redémarre complètement la simulation."""
        self.arreter()
        self.demarrer()

    def reinitialiser_donnees_simulation(self):
        """Nettoie les véhicules et réinitialise les feux."""
        # Suppression de toutes les voitures
        for v in self.gestionnaire_vehicules.vehicules:
            # Log de la disparition (Optionnel, sous try/except pour sécurité)
            try:
                self.bd.log_event("VOITURE", f"Disparition (Reset) - {v.desc_type}", id_voiture=v.id, pos_x=v.xcor(), pos_y=v.ycor(), vitesse=v.vitesse_actuelle)
            except:
                pass
            v.hideturtle() # Effacer graphiquement
        self.gestionnaire_vehicules.vehicules.clear()
        
        # Réinitialisation de la logique des feux
        self.feu_tricolore.definir_scenario(SCENARIOS[self.cle_scenario_actuel])
        
        # Mise à jour immédiate des visuels
        ns, ew = self.feu_tricolore.obtenir_couleurs()
        self.scene.mettre_a_jour_feux(ns, ew)

    def changement_manuel(self):
        """Force le changement de feu (Uniquement en mode MANUEL)."""
        if self.cle_scenario_actuel == "MANUEL":
            self.feu_tricolore.changement_manuel()
            self.logger_etat("MANUEL", "Changement de feu")

    def boucle_principale(self):
        """
        Boucle principale de la simulation.
        Appelée environ 30 fois par seconde (33ms).
        """
        if self.etat_sim == "RUNNING":
            # 1. Mise à jour des Feux Tricolores
            self.feu_tricolore.mettre_a_jour()
            
            # Vérification des changements d'état des feux pour logging
            couleur_ns, couleur_eo = self.feu_tricolore.obtenir_couleurs()
            if couleur_ns != self.prec_ns or couleur_eo != self.prec_eo:
                # On évite de logger la première frame si c'est vide
                if self.prec_ns is not None:
                     self.logger_etat("FEU", f"Change: NS={couleur_ns}, EO={couleur_eo}")
                self.prec_ns = couleur_ns
                self.prec_eo = couleur_eo

            
            scenario = SCENARIOS[self.cle_scenario_actuel]
            taux = scenario.get("taux_apparition", 0.02)
            vitesse = scenario.get("vitesse_voiture", 3.0)
            
            self.gestionnaire_vehicules.generer_vehicule(taux, vitesse)
            
            # Mise à jour des Véhicules (Mouvement, Logique, Collisions)
            clignotant = self.feu_tricolore.clignotant
            self.gestionnaire_vehicules.mettre_a_jour_vehicules(couleur_ns, couleur_eo, clignotant)
            
           
            self.scene.mettre_a_jour_feux(couleur_ns, couleur_eo)

        # Rafraîchissement de l'écran Turtle
        self.scene.screen.update()
        
      
        self.scene.screen.ontimer(self.boucle_principale, 30) 

if __name__ == "__main__":
    app = UnifiedApp()
