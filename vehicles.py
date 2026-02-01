import turtle
import random
import uuid
import math


DECALAGE_ORIENTATION_FORME = 90

TICKS_CLIGNOTEMENT_ARRET = 12

RAYON_INTERSECTION_LIBRE = 80

def _orientation_pour_ecran(angle):
    
    angle = (angle + DECALAGE_ORIENTATION_FORME) % 360
    ecran = turtle.getscreen()
    try:
        mode = ecran.mode()
    except turtle.TurtleGraphicsError:
        return angle
    if mode == "logo":
        return (90 - angle) % 360
    return angle

class Vehicle(turtle.Turtle):
    """
    Classe représentant un véhicule individuel.
    Hérite de turtle.Turtle pour la gestion graphique (position, rotation, sprite).
    """
    def __init__(self, direction, vitesse, x_apparition, y_apparition):
        
        super().__init__()
        self.hideturtle()
        
        # --- Choix aléatoire de l'apparence du véhicule ---
        val_alea = random.random()
        self.desc_type = "Inconnu"

        if val_alea < 0.6:
             # Voiture standard 
             couleurs = ["argent", "gris", "blanc", "noir", "bleu_marine", "rouge_fonce", "or", "vert_fonce", "bleu", "rouge", "jaune"]
             c = random.choice(couleurs)
             self.shape(f"berline_{c}")
             self.desc_type = f"Voiture ({c})"
        elif val_alea < 0.8:
             # Autobus
             couleurs = ["orange", "blanc", "bleu", "vert_foret", "jaune"]
             c = random.choice(couleurs)
             self.shape(f"bus_{c}")
             self.desc_type = f"Bus ({c})"
        else:
             # Camion
             couleurs = ["rouge", "bleu", "blanc", "noir", "violet"]
             c = random.choice(couleurs)
             self.shape(f"camion_{c}")
             self.desc_type = f"Camion ({c})"
         
        self.penup()
        self.resizemode("user") 
        self.shapesize(1, 1, 1) 
        self.setheading(_orientation_pour_ecran(direction))
        self.tiltangle(0)
        self.goto(x_apparition, y_apparition)
        self.showturtle()
        
        # Identifiant unique pour le suivi/logging
        self.id = str(uuid.uuid4())[:8]
        
        # Propriétés de mouvement
        self.vitesse_base = vitesse
        self.vitesse_actuelle = vitesse
        self.angle_direction = direction # 0=Est, 90=Nord, 180=Ouest, 270=Sud
        self.etat = "EN_MOUVEMENT" # États possibles: EN_MOUVEMENT, ARRETE, DECELERATION
        
        # --- Gestion de la patience et du mode nuit ---
        self.attente_priorite = 0 
        self.engage_intersection = False #  une fois décidé à entrer, on ne s'arrête plus 
        
        # --- Détermination de l'intention  ---
        r = random.random()
        if r < 0.6:
            self.intention = "TOUT_DROIT" # Tout droit
        elif r < 0.8:
            self.intention = "DROITE"    # Tourner à droite
        else:
            self.intention = "GAUCHE"     # Tourner à gauche
            
        self.a_tourne = False
        
        # --- Gestion des trajectoires courbes (Virages fluides) ---
        self.chemin = []          # Liste des points (x,y) de la courbe de Bézier
        self.index_chemin = 0     # Point actuel visé
        self.en_virage = False # En train de tourner ,par defaut False
        self.angle_cible_virage = None # Angle final après le virage

        # Gestion de l'arrêt au feu clignotant
        self.arret_clignotant_fait = False
        self.compteur_arret_clignotant = 0

        # --- Définition de la longueur logique du véhicule ---
        # Utilisé pour les calculs de collision 
        # Berline ~50, Bus ~70, Camion ~80
        self.longueur = 50
        if "bus" in self.shape():
            self.longueur = 70
        elif "camion" in self.shape():
            self.longueur = 80
        
    def deplacer_vehicule(self):
       
        # Si le véhicule suit un chemin 
        if self.chemin and self.index_chemin < len(self.chemin):
            
            dist_restante = self.vitesse_actuelle
            
            while dist_restante > 0 and self.chemin and self.index_chemin < len(self.chemin):
                cible = self.chemin[self.index_chemin]
                dx = cible[0] - self.xcor()
                dy = cible[1] - self.ycor()
                dist = math.hypot(dx, dy)
                
                if dist <= dist_restante:
                    # Point atteint, on passe au suivant
                    self.goto(cible)
                    dist_restante -= dist
                    self.index_chemin += 1
                    
                    # Mise à jour de l'orientation pour suivre la courbe
                    if self.index_chemin < len(self.chemin):
                        prochaine_cible = self.chemin[self.index_chemin]
                        ndx = prochaine_cible[0] - self.xcor()
                        ndy = prochaine_cible[1] - self.ycor()
                        if ndx != 0 or ndy != 0:
                            angle = math.degrees(math.atan2(ndy, ndx))
                            self.setheading(_orientation_pour_ecran(angle))
                    else:
                        # Fin du chemin 
                        self.en_virage = False
                        self.a_tourne = True
                        angle_final = self.angle_direction
                        if self.angle_cible_virage is not None:
                            angle_final = self.angle_cible_virage
                            self.angle_cible_virage = None
                        self.angle_direction = angle_final
                        self.setheading(_orientation_pour_ecran(self.angle_direction))
                        self.chemin = []
                else:
                    # Avance vers le point sans l'atteindre
                    pas = dist_restante
                    self.goto(
                        self.xcor() + (dx / dist) * pas,
                        self.ycor() + (dy / dist) * pas
                    )
                    angle = math.degrees(math.atan2(dy, dx))
                    self.setheading(_orientation_pour_ecran(angle))
                    dist_restante = 0
        else:
            
            rad = math.radians(self.angle_direction)
            self.setheading(_orientation_pour_ecran(self.angle_direction))
            self.goto(
                self.xcor() + math.cos(rad) * self.vitesse_actuelle,
                self.ycor() + math.sin(rad) * self.vitesse_actuelle
            )
        
    def obtenir_position(self):
        """Retourne la position (x, y) actuelle."""
        return self.xcor(), self.ycor()

class VehicleManager:
   
    def __init__(self, enregistreur_bd):
        self.vehicules = []
        self.enregistreur_bd = enregistreur_bd
        
        # --- Configuration de la Route . il doit correspondre à turtle_scene.py ---
        # Largeur de route ~160. Le centre de la voie est à +/- 40 de l'axe central.
        self.decalage_voie = 40 
        self.distance_apparition = 420 # Distance d'apparition 
        
        # Points d'apparition : (x, y, heading)
        self.points_apparition = [
            (-self.distance_apparition, -self.decalage_voie, 0),   # De Gauche vers Droite (Voie y = -40)
            (self.distance_apparition, self.decalage_voie, 180),   # De Droite vers Gauche (Voie y = 40)
            (self.decalage_voie, -self.distance_apparition, 90),   # Du Bas vers Haut (Voie x = 40)
            (-self.decalage_voie, self.distance_apparition, 270)   # Du Haut vers Bas (Voie x = -40)
        ]
        
        # Les lignes d'arrêt sont définies à +/- 140 pour laisser de la place aux passages piétons.
        self.lignes_arret = {
            0: -140,   # Ligne X pour direction 0 (Approche par la gauche)
            180: 140,  # Ligne X pour direction 180 (Approche par la droite)
            90: -140,  # Ligne Y pour direction 90 (Approche par le bas)
            270: 140   # Ligne Y pour direction 270 (Approche par le haut)
        }
        
        # Distance de sécurité de base entre les voitures
        self.distance_securite = 80

    def aligner_ligne_arret(self, vehicule):
       
        angle = vehicule.angle_direction
        valeur_arret = self.lignes_arret[angle]
        
        # Arrêt AVANT la ligne 
       
        decalage = (vehicule.longueur / 2) + 5
        
        if angle == 0: 
            vehicule.setx(valeur_arret - decalage)
        elif angle == 180: 
            vehicule.setx(valeur_arret + decalage)
        elif angle == 90: 
            vehicule.sety(valeur_arret - decalage)
        elif angle == 270: 
            vehicule.sety(valeur_arret + decalage)

    def intersection_bloquee(self, vehicule, rayon=RAYON_INTERSECTION_LIBRE):
        
        for autre in self.vehicules:
            if autre == vehicule:
                continue
            
            # Ignorer les véhicules très éloignés
            if autre.distance(0, 0) > 250:
                continue

            if autre.vitesse_actuelle < 0.5:
                 dist_arret = self.obtenir_distance_ligne_arret(autre)
                 dist_arret_prevue = (autre.longueur / 2) + 5
                
                 if abs(dist_arret - dist_arret_prevue) < 20:
                     continue

            
            if autre.distance(0, 0) < rayon:
               
                rad = math.radians((autre.heading() - 90) % 360)
                vx, vy = math.cos(rad), math.sin(rad)
                px, py = autre.xcor(), autre.ycor()
                s_eloigne = (px * vx + py * vy) > 0
                
                if s_eloigne:
                   
                     if autre.vitesse_actuelle > 0.01:
                         continue
                
               
                angle_autre = (autre.heading() - 90) % 360
                diff_angle = abs(vehicule.angle_direction - angle_autre) % 360
                
                
                if abs(diff_angle - 180) < 20:
                    
                    # Si les deux vont TOUT DROIT, c'est sûr.
                    if vehicule.intention == "TOUT_DROIT" and autre.intention == "TOUT_DROIT":
                        continue
                    # Si l'un tourne à Droite et l'autre tout droit (Tourner à droite est serré, donc sûr).
                    if vehicule.intention == "DROITE" and autre.intention == "TOUT_DROIT":
                        continue
                    if vehicule.intention == "TOUT_DROIT" and autre.intention == "DROITE":
                        continue
                    # Les virages à Gauche sont conflictuels (croisement), donc on ne continue pas ici.
                
                # Si on est vraiment très proche physiquement, c'est bloqué quoi qu'il arrive
                if vehicule.distance(autre) < (vehicule.longueur/2 + autre.longueur/2 + 10):
                    return True
                
                return True
        return False

    def generer_vehicule(self, taux, facteur_vitesse):
       
        if random.random() < taux:
            point_apparition = random.choice(self.points_apparition)
            
           
            est_libre = True
            for vehicule in self.vehicules:
               
                if vehicule.distance(point_apparition[0], point_apparition[1]) < 120:
                    est_libre = False
                    break
            
            if est_libre:
                # Création du véhicule
                vehicule = Vehicle(point_apparition[2], facteur_vitesse, point_apparition[0], point_apparition[1])
                self.vehicules.append(vehicule)
                self.enregistreur_bd.log_event("VOITURE", f"Apparition - {vehicule.desc_type}", id_voiture=vehicule.id, pos_x=vehicule.xcor(), pos_y=vehicule.ycor(), vitesse=vehicule.vitesse_actuelle)

    def verifier_conditions_entree(self, vehicule, mode_clignotant=False):
       
        # Ne jamais s'engager si on va rester coincé au milieu
       
        if self.intersection_bloquee(vehicule, rayon=90):
            return False

        #  Logique de priorité pour tourner à GAUCHE 
        if vehicule.intention == "GAUCHE":
            angle_oppose = (vehicule.angle_direction + 180) % 360
            for autre in self.vehicules:
                if autre == vehicule: continue
                # Vérifier le trafic venant d'en face
                if abs(autre.angle_direction - angle_oppose) < 10: 
                
                    if autre.distance(0,0) < 200:
                       
                        if autre.intention in ["TOUT_DROIT", "DROITE"]:
                            return False
        
        #  Priorité à Droite :Active uniquement en mode clignotant / Nuit
        if mode_clignotant:
           
            angle_priorite = (vehicule.angle_direction + 90) % 360
            
            for autre in self.vehicules:
                if autre == vehicule: continue
                #  Ignorer les voitures lointaines
                if autre.distance(0, 0) > 300: continue

                if autre.angle_direction == angle_priorite:
                    
                     if autre.distance(0,0) < 220: 
                         return False
        return True

    def mettre_a_jour_vehicules(self, couleur_ns, couleur_ew, mode_clignotant):
       
        for v in self.vehicules:
            # Réinitialisation des indicateurs si on sort du mode clignotant
            if not mode_clignotant:
                v.arret_clignotant_fait = False
                v.compteur_arret_clignotant = 0
                v.engage_intersection = False

            if not v.a_tourne and v.intention != "TOUT_DROIT":
                self.traiter_virage(v)

            doit_sarreter = False
            arret_cause_feu = False
            
            # --- VÉRIFICATION DU STATUT (Position) ---
            dist_ligne_arret = self.obtenir_distance_ligne_arret(v)
            dist_centre = v.distance(0,0)
            
           
            est_engage = (dist_ligne_arret < 5) and (dist_centre < 130)

            
            
            if est_engage:
                # --- DÉJÀ ENGAGÉ ---
                # Règle utilisateur : "Une fois engagée... ne s’arrête plus." On ignore les feux et les priorités standards pour dégager l'intersection.
                
                doit_sarreter = False 
                
                # Boost de vitesse dans l'intersection (Pour dégager vite)
                vitesse_cible = v.vitesse_base * 2.0
                if v.vitesse_actuelle < vitesse_cible:
                    v.vitesse_actuelle += 0.8 
                
            else:
                
                est_vertical = v.angle_direction in [90, 270]
                ma_couleur_feu = couleur_ns if est_vertical else couleur_ew
                
                if mode_clignotant:
                    # --- MODE NUIT (Feu Orange Clignotant) ---
                    if 0 < dist_ligne_arret < 120:
                        
                        peut_entrer = False
                        
                        if v.engage_intersection:
                            peut_entrer = True
                        else:
                            peut_entrer = self.verifier_conditions_entree(v, mode_clignotant=True)
                        
                        # Si on attend trop longtemps à la ligne (ex: Stop 4 voies), on force le passage.
                        if not peut_entrer:
                           
                            physiquement_bloque = self.intersection_bloquee(v, rayon=95)
                            
                            if not physiquement_bloque:
                                # On attend juste la priorité. Si on est arrêté ou très lent, on s'impatiente.
                                if v.vitesse_actuelle < 1.0:
                                    v.attente_priorite += 1
                                
                              
                                if v.attente_priorite > (15 + random.randint(0, 15)): 
                                    peut_entrer = True 
                                    v.vitesse_actuelle = max(v.vitesse_actuelle, 2.0)
                            else:
                                
                                v.attente_priorite = 0
                        else:
                           
                            v.attente_priorite = 0
                        
                        if peut_entrer:
                            
                            v.engage_intersection = True
                           
                            v.vitesse_actuelle = max(v.vitesse_actuelle, v.vitesse_base * 1.2)
                            
                        else:
                          
                            seuil_arret = (v.longueur / 2) + 5
                            
                            if dist_ligne_arret < seuil_arret + 5:
                                doit_sarreter = True
                                arret_cause_feu = True
                            else:
                               
                                dist_freinage = dist_ligne_arret - seuil_arret
                                if dist_freinage < 0: dist_freinage = 0
                                vitesse_cible = v.vitesse_base * (dist_freinage / 100)
                                v.vitesse_actuelle = min(v.vitesse_actuelle, vitesse_cible)

                else:
                    # --- MODE NORMAL (Feux Tricolores) ---
                    
                    # Seuil d'arrêt (Juste avant la ligne)
                    seuil_arret = (v.longueur / 2) + 5
                    
                    if ma_couleur_feu == "rouge":
                        # FEU ROUGE
                        if 0 < dist_ligne_arret < 120:
                            if dist_ligne_arret < seuil_arret + 5: # Au point d'arrêt
                                doit_sarreter = True
                                arret_cause_feu = True
                            else:
                                # Décélération
                                dist_freinage = dist_ligne_arret - seuil_arret
                                if dist_freinage < 0: dist_freinage = 0
                                vitesse_cible = v.vitesse_base * (dist_freinage / 100)
                                v.vitesse_actuelle = min(v.vitesse_actuelle, vitesse_cible)
                                
                    elif ma_couleur_feu == "orange":
                        # FEU ORANGE
                        if 0 < dist_ligne_arret < 120:
                            if dist_ligne_arret < seuil_arret + 15: # Trop près pour s'arrêter -> On passe
                                pass 
                            else:
                                # On s'arrête
                                dist_freinage = dist_ligne_arret - seuil_arret
                                if dist_freinage < 0: dist_freinage = 0
                                vitesse_cible = v.vitesse_base * (dist_freinage / 80)
                                v.vitesse_actuelle = min(v.vitesse_actuelle, vitesse_cible)
                                if dist_ligne_arret < seuil_arret + 5:
                                    doit_sarreter = True
                                    arret_cause_feu = True

                    elif ma_couleur_feu == "vert":
                        # FEU VERT
                        if 0 < dist_ligne_arret < 150:
                            # Accélération à l'approche du vert
                            v.vitesse_actuelle = max(v.vitesse_actuelle, v.vitesse_base * 1.3)
                            
                            # VÉRIFICATION D'ENTRÉE 
                            # Même au vert, on ne s'engage pas si l'intersection est bouchée.
                            if dist_ligne_arret < seuil_arret + 10: 
                                # Si on est déjà engagé mentalement, on fonce.
                                if v.engage_intersection:
                                    pass
                                else:
                                    if self.verifier_conditions_entree(v, mode_clignotant=False):
                                        # Voie libre -> On s'engage
                                        v.engage_intersection = True
                                    else:
                                        doit_sarreter = True
                                        arret_cause_feu = True
                                        v.vitesse_actuelle = 0
            
            # 2. ÉVITER LES COLLISION 
            
            dist_min_devant = 9999
            voiture_proche = None
            
           
            dans_le_flux = (dist_ligne_arret < 5) and (dist_centre < 350)
            
            for autre in self.vehicules:
                if autre == v: continue
                
                dist = v.distance(autre)
                if dist > 200: continue 
                
                if v.en_virage and dist > 100: continue

                
                
                
                angle_effectif = v.angle_direction
                if v.en_virage:
                     angle_effectif = (v.heading() - 90) % 360
                
                rad = math.radians(angle_effectif)
                dx_dir = math.cos(rad)
                dy_dir = math.sin(rad)
                rel_x = autre.xcor() - v.xcor()
                rel_y = autre.ycor() - v.ycor()
                
                
                dist_projetee = rel_x * dx_dir + rel_y * dy_dir
               
                dist_laterale = abs(-rel_x * dy_dir + rel_y * dx_dir)
                
                
                seuil_lateral = 40 if v.en_virage else 30
                
               
                if dist_projetee > -15 and dist_laterale < seuil_lateral:
                     if dist_projetee < dist_min_devant:
                         dist_min_devant = dist_projetee
                         voiture_proche = autre

               
                if v.en_virage and dist < 70 and dist_projetee > -30:
                    if dist < dist_min_devant:
                        dist_min_devant = dist
                        voiture_proche = autre
            
            # --- Calcul Dynamique de la Distance de Sécurité ---
            
            securite_requise = self.distance_securite

            if voiture_proche:
                
                ecart_physique = (v.longueur / 2) + (voiture_proche.longueur / 2) + 20
                
               
                marge_vitesse = v.vitesse_actuelle * 10 
                
                securite_requise = ecart_physique + marge_vitesse
                
                if dans_le_flux:
                    
                     securite_requise = ecart_physique + (v.vitesse_actuelle * 8)
                     
                     # Si la voiture de devant avance, on suit.
                     if voiture_proche.vitesse_actuelle > 0.5:
                         pass
                
            if dist_min_devant < securite_requise:
                doit_sarreter = True
                # FREINAGE D'URGENCE
                # Si on est trop près (dans l'espace physique), arrêt immédiat.
                if dist_min_devant < ecart_physique - 2: 
                    v.vitesse_actuelle = 0
                    
            elif dist_min_devant < securite_requise + 60:
               
                if not dans_le_flux:
                    facteur = (dist_min_devant - securite_requise) / 60
                    v.vitesse_actuelle = min(v.vitesse_actuelle, v.vitesse_base * facteur)

           
            seuil_arret = (v.longueur / 2) + 5
            if doit_sarreter and arret_cause_feu and 0 < dist_ligne_arret < seuil_arret + 10:
                self.aligner_ligne_arret(v)

           
            if doit_sarreter:
                v.vitesse_actuelle = 0
                if v.etat != "STOPPED":
                    v.etat = "STOPPED"
            else:
                if v.vitesse_actuelle < 0.1:
                    v.vitesse_actuelle = 1.0
                
                
                if not est_engage and v.vitesse_actuelle < v.vitesse_base:
                     v.vitesse_actuelle += 0.6 
                
                
                if est_engage and dist_min_devant > 150:
                     v.vitesse_actuelle = max(v.vitesse_actuelle, v.vitesse_base * 2.0)
                
               
                if not est_engage and 80 <= dist_centre < 450:
                     if dist_min_devant > 60: 
                         vitesse_cible_sortie = v.vitesse_base * 3.0
                         if v.vitesse_actuelle < vitesse_cible_sortie:
                             v.vitesse_actuelle += 1.0 

                v.deplacer_vehicule()

       
        
        for i, v1 in enumerate(self.vehicules):
            for v2 in self.vehicules[i+1:]:
               
                if v1.distance(v2) < (v1.longueur/2 + v2.longueur/2 + 15): 
                    
                    
                    h1 = (v1.heading() - 90) % 360
                    h2 = (v2.heading() - 90) % 360
                    
                    diff_angle = abs(h1 - h2) % 360
                    
                   
                    if abs(diff_angle - 180) < 20:
                       
                        rad = math.radians(h1)
                        dx_dir = math.cos(rad)
                        dy_dir = math.sin(rad)
                        rel_x = v2.xcor() - v1.xcor()
                        rel_y = v2.ycor() - v1.ycor()
                        
                        dist_lat = abs(-rel_x * dy_dir + rel_y * dx_dir)
                        
                       
                        if dist_lat > 25:
                            continue

                    
                    if diff_angle < 10:
                        continue

                   
                    if True: 
                       
                        
                        def s_eloigne(v):
                            rad = math.radians((v.heading() - 90) % 360)
                            vx, vy = math.cos(rad), math.sin(rad)
                            px, py = v.xcor(), v.ycor()
                            return (px * vx + py * vy) > 0

                        s_eloigne1 = s_eloigne(v1)
                        s_eloigne2 = s_eloigne(v2)
                        
                        # Règle 1 : Celui qui sort a priorité sur celui qui entre
                        if s_eloigne1 and not s_eloigne2:
                            v2.vitesse_actuelle = 0
                            continue
                        if s_eloigne2 and not s_eloigne1:
                            v1.vitesse_actuelle = 0
                            continue
                            
                        # Règle 2 : Si les deux sortent, on laisse faire (ils s'éloignent l'un de l'autre)
                        if s_eloigne1 and s_eloigne2:
                            continue
                            
                        # Règle 3 : Si les deux entrent/approchent, on arrête le plus loin.
                        d1 = v1.distance(0,0)
                        d2 = v2.distance(0,0)
                        
                        
                        engage1 = d1 < 130 or v1.en_virage
                        engage2 = d2 < 130 or v2.en_virage
                        
                        if engage1 and engage2:
                            continue 
                        
                        # Priorité à celui qui est engagé 
                        prio1 = engage1 or v1.engage_intersection
                        prio2 = engage2 or v2.engage_intersection
                        
                        if prio1 and not prio2:
                            v2.vitesse_actuelle = 0
                            continue
                        if prio2 and not prio1:
                            v1.vitesse_actuelle = 0
                            continue

                      
                        if d1 < d2:
                             v2.vitesse_actuelle = 0
                             v1.vitesse_actuelle = max(v1.vitesse_actuelle, 2.0)
                        else:
                             v1.vitesse_actuelle = 0
                             v2.vitesse_actuelle = max(v2.vitesse_actuelle, 2.0)
                        
                        continue

        # Suppression des véhicules hors limites
        for v in self.vehicules[:]:
            if abs(v.xcor()) > 450 or abs(v.ycor()) > 450:
                self.enregistreur_bd.log_event("VOITURE", f"Disparition - {v.desc_type}", id_voiture=v.id, pos_x=v.xcor(), pos_y=v.ycor(), vitesse=v.vitesse_actuelle)
                v.hideturtle()
                self.vehicules.remove(v)

    def obtenir_distance_ligne_arret(self, vehicule):
        """Calcule la distance signée jusqu'à la ligne d'arrêt. Positif = En approche."""
        angle = vehicule.angle_direction
        x, y = vehicule.xcor(), vehicule.ycor()
        valeur_arret = self.lignes_arret[angle]
        
        if angle == 0: # Vers la Droite, Ligne à x = -140
            return valeur_arret - x 
        elif angle == 180: # Vers la Gauche, Ligne à x = 140
            return x - valeur_arret 
        elif angle == 90: # Vers le Haut, Ligne à y = -140
            return valeur_arret - y
        elif angle == 270: # Vers le Bas, Ligne à y = 140
            return y - valeur_arret
        return 9999

    def generer_courbe_bezier(self, depart, controle, fin, etapes=20):
        
        chemin = []
        for t_step in range(1, etapes + 1):
            t = t_step / etapes
            # Formule de Bézier quadratique : B(t) = (1-t)^2 * P0 + 2(1-t)t * P1 + t^2 * P2
            x = (1-t)**2 * depart[0] + 2*(1-t)*t * controle[0] + t**2 * fin[0]
            y = (1-t)**2 * depart[1] + 2*(1-t)*t * controle[1] + t**2 * fin[1]
            chemin.append((x, y))
        return chemin

    def traiter_virage(self, v):
     
        # Si déjà en train de tourner, on ne fait rien
        if v.en_virage: return
        
        x, y = v.xcor(), v.ycor()
        angle = v.angle_direction
        
        debut_virage = False
        nouvel_angle = angle
        chemin = []
        
        # Logique de déclenchement des virages
        # On définit des points de contrôle pour que la courbe reste dans les voies.
        
        if angle == 0: # Vers l'Est
            # Virage Droite (Vers le Sud)
            if v.intention == "DROITE" and x >= -60: 
                nouvel_angle = 270
                pt_depart = (x, y)
                pt_controle = (-40, -40) 
                pt_fin = (-40, -100) 
                chemin = self.generer_courbe_bezier(pt_depart, pt_controle, pt_fin, etapes=15)
                debut_virage = True
                
            # Virage Gauche (Vers le Nord)
            elif v.intention == "GAUCHE" and x >= 0: 
                nouvel_angle = 90
                pt_depart = (x, y)
                # Point de contrôle ajusté pour virage serré (évite de croiser trop large)
                pt_controle = (20, -10)
                pt_fin = (40, 100)
                chemin = self.generer_courbe_bezier(pt_depart, pt_controle, pt_fin, etapes=25)
                debut_virage = True
                
        elif angle == 180: # Vers l'Ouest
            # Virage Droite (Vers le Nord)
            if v.intention == "DROITE" and x <= 60:
                nouvel_angle = 90
                pt_depart = (x, y)
                pt_controle = (40, 40)
                pt_fin = (40, 100)
                chemin = self.generer_courbe_bezier(pt_depart, pt_controle, pt_fin, etapes=15)
                debut_virage = True
                
            # Virage Gauche (Vers le Sud)
            elif v.intention == "GAUCHE" and x <= 0:
                nouvel_angle = 270
                pt_depart = (x, y)
                pt_controle = (-60, 40)
                pt_fin = (-40, -100)
                chemin = self.generer_courbe_bezier(pt_depart, pt_controle, pt_fin, etapes=25)
                debut_virage = True
                
        elif angle == 90: # Vers le Nord
            # Virage Droite (Vers l'Est)
            if v.intention == "DROITE" and y >= -60:
                nouvel_angle = 0
                pt_depart = (x, y)
                pt_controle = (40, -40)
                pt_fin = (100, -40)
                chemin = self.generer_courbe_bezier(pt_depart, pt_controle, pt_fin, etapes=15)
                debut_virage = True
                
            # Virage Gauche (Vers l'Ouest)
            elif v.intention == "GAUCHE" and y >= 0:
                nouvel_angle = 180
                pt_depart = (x, y)
                pt_controle = (40, 60)
                pt_fin = (-100, 40)
                chemin = self.generer_courbe_bezier(pt_depart, pt_controle, pt_fin, etapes=25)
                debut_virage = True
                
        elif angle == 270: # Vers le Sud
            # Virage Droite (Vers l'Ouest)
            if v.intention == "DROITE" and y <= 60:
                nouvel_angle = 180
                pt_depart = (x, y)
                pt_controle = (-40, 40)
                pt_fin = (-100, 40)
                chemin = self.generer_courbe_bezier(pt_depart, pt_controle, pt_fin, etapes=15)
                debut_virage = True
                
            # Virage Gauche (Vers l'Est)
            elif v.intention == "GAUCHE" and y <= 0:
                nouvel_angle = 0
                pt_depart = (x, y)
                pt_controle = (-40, -60)
                pt_fin = (100, -40)
                chemin = self.generer_courbe_bezier(pt_depart, pt_controle, pt_fin, etapes=25)
                debut_virage = True
                
        if debut_virage:
            v.en_virage = True
            v.chemin = chemin
            v.index_chemin = 0
            v.angle_cible_virage = nouvel_angle
            # v.a_tourne sera mis à True quand le chemin sera terminé dans deplacer_vehicule()
