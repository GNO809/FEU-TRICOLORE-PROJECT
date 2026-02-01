import sqlite3
import datetime
import os
import csv

class Database:
    """
    Classe responsable de la gestion de la base de données SQLite pour l'enregistrement des logs de simulation.
    Elle gère la création des tables, l'insertion des événements et l'exportation vers CSV.
    """

    def __init__(self, db_name="simulation_log.db"):
       
        # --- Localisation du fichier de base de données ---
        # __file__ est une variable magique contenant le chemin du script actuel.
        # os.path.abspath(__file__) donne le chemin absolu.
        # os.path.dirname(...) extrait le dossier contenant ce fichier.
        # Cela garantit que la DB est créée dans le même dossier que le script, peu importe d'où on lance le programme.
        base_dir = os.path.dirname(os.path.abspath(__file__))
        
        # os.path.join construit un chemin de fichier valide selon le système d'exploitation (Windows/Linux)
        self.db_name = os.path.join(base_dir, db_name)
        
        self.conn = None   
        self.cursor = None 
        
        # Initialisation immédiate de la structure de la base
        self.init_db()

    def init_db(self):
      
        # Connexion au fichier SQLite. Si le fichier n'existe pas, il est créé automatiquement.
        self.conn = sqlite3.connect(self.db_name)
        
       
        self.cursor = self.conn.cursor()
        
      
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS logs_actions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,  -- Identifiant unique auto-incrémenté
            timestamp TEXT NOT NULL,               -- Date et heure de l'événement
            type_action TEXT NOT NULL,             -- Catégorie (ex: 'FEU', 'VOITURE')
            action TEXT NOT NULL,                  -- Description détaillée
            etat_feu TEXT,                         -- État des feux à cet instant (Optionnel)
            scenario TEXT                          -- Nom du scénario en cours
        )
        """)
        
       
        self.cursor.execute("""
        CREATE TABLE IF NOT EXISTS logs_voitures (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            action_id INTEGER,                     -- ID de l'action parente
            id_voiture TEXT,                       -- Identifiant unique du véhicule
            position_x REAL,                       -- Position X (flottant)
            position_y REAL,                       -- Position Y (flottant)
            vitesse REAL,                          -- Vitesse instantanée
            FOREIGN KEY(action_id) REFERENCES logs_actions(id)
        )
        """)
        
        #  écriture sur le disque
        self.conn.commit()

    def log_action(self, type_action, action, etat_feu=None, scenario=None):
       

        timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S.%f")[:-3]
        
        # Requête SQL paramétrée (les ? sont des placeholders pour éviter les injections SQL)
        insert_query = """
        INSERT INTO logs_actions (timestamp, type_action, action, etat_feu, scenario)
        VALUES (?, ?, ?, ?, ?)
        """
        
        self.cursor.execute(insert_query, (
            timestamp, type_action, action, etat_feu, scenario
        ))
        
        # Validation immédiate
        self.conn.commit()
        
        # Retourne l'ID généré par la base de données pour cette nouvelle ligne
        return self.cursor.lastrowid

    def log_vehicle_snapshot(self, action_id, vehicles):
        
        if not vehicles:
            return

        data = []
        for v in vehicles:
            # Récupération des données du véhicule
            # v.pos() est une méthode Turtle qui retourne un tuple (x, y)
            x, y = v.pos()
            
           
            s = getattr(v, 'vitesse_actuelle', 0)
            
           
            v_id = getattr(v, 'id', str(id(v))) 
            
            # On prépare un tuple de données pour l'insertion
            data.append((action_id, v_id, x, y, s))

        
        insert_query = """
        INSERT INTO logs_voitures (action_id, id_voiture, position_x, position_y, vitesse)
        VALUES (?, ?, ?, ?, ?)
        """
        self.cursor.executemany(insert_query, data)
        self.conn.commit()

    # Alias pour la rétrocompatibilité (si d'ancien code appelle encore log_event)
    def log_event(self, type_action, action, etat_feu=None, scenario=None, id_voiture=None, pos_x=None, pos_y=None, vitesse=None):
   
     
        action_id = self.log_action(type_action, action, etat_feu, scenario)
        
        
        if id_voiture is not None:
            query = """
            INSERT INTO logs_voitures (action_id, id_voiture, position_x, position_y, vitesse)
            VALUES (?, ?, ?, ?, ?)
            """
            self.cursor.execute(query, (action_id, id_voiture, pos_x, pos_y, vitesse))
            self.conn.commit()

    def fetch_all_actions(self):
        
        self.cursor.execute("SELECT * FROM logs_actions ORDER BY id DESC")
        return self.cursor.fetchall()

    def fetch_all_vehicle_logs(self):
        
        self.cursor.execute("SELECT * FROM logs_voitures ORDER BY id DESC")
        return self.cursor.fetchall()

    def export_logs_to_csv(self):
      
        # Répertoire de destination 
        base_dir = os.path.dirname(self.db_name)
        
        # Génération d'un nom de fichier unique avec horodatage
        timestamp_str = datetime.datetime.now().strftime("%Y-%m-%d_%Hh%Mm%Ss")
        filename_unified = os.path.join(base_dir, f"Rapport_Simulation_{timestamp_str}.csv")
        
        # Requête SQL complexe (Jointure)
        # On prend TOUTES les actions (logs_actions) et on y colle les infos véhicules (logs_voitures) si elles existent.
        query = """
        SELECT 
            a.timestamp, 
            a.scenario, 
            a.type_action, 
            a.action, 
            a.etat_feu,
            v.id_voiture,
            v.position_x,
            v.position_y,
            v.vitesse
        FROM logs_actions a
        LEFT JOIN logs_voitures v ON a.id = v.action_id
        ORDER BY a.id ASC
        """
        
        self.cursor.execute(query)
        rows = self.cursor.fetchall()
        
       
        with open(filename_unified, 'w', newline='', encoding='utf-8-sig') as f:
           
            writer = csv.writer(f, delimiter=';')
            
            # Écriture de la ligne d'en-tête
            headers = [
                'Heure', 
                'Mode Trafic', 
                'Catégorie', 
                'Description Événement', 
                'État Feux (NS|EW)', 
                'ID Véhicule', 
                'Position X', 
                'Position Y', 
                'Vitesse'
            ]
            writer.writerow(headers)
            
            # Boucle sur chaque résultat de la requête
            for row in rows:
                
                ts, scen, type_act, act, feux, v_id, px, py, vit = row
                
                
                # On remplace le point décimal (12.5) par une virgule (12,5) pour que ce soit reconnu comme nombre.
                px_str = f"{px:.2f}".replace('.', ',') if px is not None else ""
                py_str = f"{py:.2f}".replace('.', ',') if py is not None else ""
                vit_str = f"{vit:.2f}".replace('.', ',') if vit is not None else ""
                
                # Gestion des valeurs nulles (None) transformées en chaînes vides
                v_id_str = v_id if v_id else ""
                feux_str = feux if feux else ""
                
                # Écriture de la ligne dans le fichier
                writer.writerow([ts, scen, type_act, act, feux_str, v_id_str, px_str, py_str, vit_str])
            
        return filename_unified

    def close(self):
        """
        Ferme proprement la connexion à la base de données.
        Important pour libérer le fichier et s'assurer que toutes les données sont bien écrites.
        """
        if self.conn:
            self.conn.close()
