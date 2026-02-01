import turtle

class TrafficScene:
    """
    Classe responsable de l'affichage graphique de la simulation avec le module Turtle.
    Gère le dessin de la route, du décor (maisons, arbres), l'enregistrement des formes
    de véhicules personnalisées et l'affichage des feux tricolores.
    """
    def __init__(self):
        
        self.screen = turtle.Screen()
        self.screen.mode("standard") # Coordonnées standard (0,0 au centre)
        self.screen.title("Simulation Feu Tricolore - Projet POO")
        self.screen.bgcolor("darkgreen") # Fond vert (Herbe)
        self.screen.setup(width=800, height=800)
        
        # Désactivation de la mise à jour automatique (tracer(0))
        # Cela permet de dessiner image par image manuellement avec update(),
        # ce qui est essentiel pour une animation fluide sans clignotement.
        self.screen.tracer(0) 

        # Création du "Crayon" principal pour dessiner le décor statique
        self.dessinateur = turtle.Turtle()
        self.dessinateur.hideturtle()
        self.dessinateur.speed(0) # 
        
        # Liste pour stocker les références graphiques des feux tricolores
        # Chaque élément sera un dictionnaire 
        self.feux_tricolores = [] 
        
        # Étapes de construction de la scène
        self.enregistrer_formes_voitures()
        self.dessiner_routes()         
        self.configurer_feux() 

    def enregistrer_formes_voitures(self):
        
        couleur_pneu = "black"
        
        
        couleurs_berline = {
            "argent": "#C0C0C0", "gris": "gray", "blanc": "white", 
            "noir": "black", "bleu_marine": "navy", "rouge_fonce": "darkred", 
            "or": "gold", "vert_fonce": "darkgreen", "bleu": "blue", "rouge": "red", "jaune": "yellow"
        }
        
        couleurs_bus = {
            "orange": "orange", "blanc": "white", "bleu": "blue", 
            "vert_foret": "forestgreen", "jaune": "yellow"
        }
        
        couleurs_camion = {
            "rouge": "red", "bleu": "blue", "blanc": "white", 
            "noir": "black", "violet": "purple"
        }

        # --- 1. Création des Voitures (Berlines) ---
        # Forme composite : plusieurs polygones assemblés (Carrosserie, Toit, Roues, Phares)
        for nom, couleur in couleurs_berline.items():
            forme = turtle.Shape("compound")
            
            # Roues (Rectangles noirs)
            forme.addcomponent(((9, -15), (21, -15), (21, -9), (9, -9)), couleur_pneu, couleur_pneu)
            forme.addcomponent(((9, 9), (21, 9), (21, 15), (9, 15)), couleur_pneu, couleur_pneu)
            forme.addcomponent(((-21, -15), (-9, -15), (-9, -9), (-21, -9)), couleur_pneu, couleur_pneu)
            forme.addcomponent(((-21, 9), (-9, 9), (-9, 15), (-21, 15)), couleur_pneu, couleur_pneu)
            
            # Carrosserie principale
            poly_corps = ((-22, -12), (22, -12), (27, -6), (27, 6), (22, 12), (-22, 12))
            forme.addcomponent(poly_corps, couleur, "black") 
            
            # Toit / Vitres
            poly_toit = ((-7, -9), (7, -9), (7, 9), (-7, 9))
            forme.addcomponent(poly_toit, "lightblue", "darkblue")
            
            # Phares Avant (Jaune/Orange)
            forme.addcomponent(((22, -9), (28, -6), (22, -6)), "yellow", "orange") # Droit
            forme.addcomponent(((22, 6), (28, 6), (22, 9)), "yellow", "orange")   # Gauche
            
            # Nez (Flèche rose pour débogage directionnel - Aide visuelle subtile)
            forme.addcomponent(((27, -12), (40, 0), (27, 12)), "magenta", "magenta") 
            
            # Feux Arrière (Rouge)
            forme.addcomponent(((-22, -9), (-18, -9), (-18, -6), (-22, -6)), "red", "darkred")
            forme.addcomponent(((-22, 6), (-18, 6), (-18, 9), (-22, 9)), "red", "darkred")
            
            self.screen.register_shape(f"berline_{nom}", forme)

        # --- 2. Création des Bus ---
        # Plus longs et plus larges
        for nom, couleur in couleurs_bus.items():
            forme_bus = turtle.Shape("compound")
            # Roues
            forme_bus.addcomponent(((15, -16), (27, -16), (27, -12), (15, -12)), couleur_pneu, couleur_pneu)
            forme_bus.addcomponent(((15, 12), (27, 12), (27, 16), (15, 16)), couleur_pneu, couleur_pneu)
            forme_bus.addcomponent(((-27, -16), (-15, -16), (-15, -12), (-27, -12)), couleur_pneu, couleur_pneu)
            forme_bus.addcomponent(((-27, 12), (-15, 12), (-15, 16), (-27, 16)), couleur_pneu, couleur_pneu)
            # Corps du bus (Rectangle simple)
            corps_bus = ((-33, -13), (33, -13), (33, 13), (-33, 13))
            forme_bus.addcomponent(corps_bus, couleur, "black")
            # Pare-brise
            forme_bus.addcomponent(((27, -12), (33, -12), (33, 12), (27, 12)), "cyan", "blue") 
            # Vitres latérales (Boucle pour créer plusieurs fenêtres)
            for i in range(-22, 22, 12):
                vitre = ((i, -12), (i+6, -12), (i+6, -6), (i, -6))
                forme_bus.addcomponent(vitre, "lightblue", "blue")
                vitre_l = ((i, 6), (i+6, 6), (i+6, 12), (i, 12))
                forme_bus.addcomponent(vitre_l, "lightblue", "blue")
            # Phares
            forme_bus.addcomponent(((33, -10), (36, -7), (33, -7)), "yellow", "orange")
            forme_bus.addcomponent(((33, 7), (36, 10), (33, 10)), "yellow", "orange")
            
            self.screen.register_shape(f"bus_{nom}", forme_bus)

        # --- 3. Création des Camions  ---
        # Cabine + Remorque
        for nom, couleur in couleurs_camion.items():
            forme_camion = turtle.Shape("compound")
            # Roues Remorque
            forme_camion.addcomponent(((-36, -16), (-24, -16), (-24, -12), (-36, -12)), couleur_pneu, couleur_pneu)
            forme_camion.addcomponent(((-36, 12), (-24, 12), (-24, 16), (-36, 16)), couleur_pneu, couleur_pneu)
            # Roues Cabine
            forme_camion.addcomponent(((12, -16), (24, -16), (24, -12), (12, -12)), couleur_pneu, couleur_pneu)
            forme_camion.addcomponent(((12, 12), (24, 12), (24, 16), (12, 16)), couleur_pneu, couleur_pneu)
            # Remorque (Blanche)
            poly_remorque = ((-39, -13), (3, -13), (3, 13), (-39, 13))
            forme_camion.addcomponent(poly_remorque, "white", "black")
            # Cabine (Couleur variable)
            poly_cabine = ((9, -13), (36, -13), (36, 13), (9, 13))
            forme_camion.addcomponent(poly_cabine, couleur, "black")
            # Pare-brise
            forme_camion.addcomponent(((27, -10), (33, -10), (33, 10), (27, 10)), "cyan", "blue")
            # Phares
            forme_camion.addcomponent(((36, -10), (39, -7), (36, -7)), "yellow", "orange")
            forme_camion.addcomponent(((36, 7), (39, 10), (36, 10)), "yellow", "orange")

            self.screen.register_shape(f"camion_{nom}", forme_camion)
        
        # Forme de repli (Voiture simple)
        poly_voiture = ((-20, -10), (20, -10), (22, -5), (22, 5), (20, 10), (-20, 10), (-22, 5), (-22, -5))
        self.screen.register_shape("voiture_simple", poly_voiture)

    def dessiner_routes(self):
       
        self.dessinateur.clear()
        self.dessinateur.penup()
        
        largeur_route = 160 
        demi_l = largeur_route / 2
        largeur_trottoir = 30
        largeur_totale = demi_l + largeur_trottoir
        
        # 1. Fond Global
        self.dessinateur.color("white") 
        self.dessinateur.goto(-400, -400)
        self.dessinateur.begin_fill()
        for _ in range(4):
            self.dessinateur.forward(800)
            self.dessinateur.left(90)
        self.dessinateur.end_fill()
        
        # 2. Dessin du Décor (Maisons, Arbres) - Couche arrière-plan
        self.dessiner_decor()
        
        # 3. TROTTOIRS 
        self.dessinateur.color("#A9A9A9")
        
        # Trottoir Vertical
        self.dessinateur.goto(-largeur_totale, 400)
        self.dessinateur.begin_fill()
        self.dessinateur.goto(largeur_totale, 400)
        self.dessinateur.goto(largeur_totale, -400)
        self.dessinateur.goto(-largeur_totale, -400)
        self.dessinateur.goto(-largeur_totale, 400)
        self.dessinateur.end_fill()
        
        # Trottoir Horizontal
        self.dessinateur.goto(-400, largeur_totale)
        self.dessinateur.begin_fill()
        self.dessinateur.goto(400, largeur_totale)
        self.dessinateur.goto(400, -largeur_totale)
        self.dessinateur.goto(-400, -largeur_totale)
        self.dessinateur.goto(-400, largeur_totale)
        self.dessinateur.end_fill()
        
        # 4. ASPHALTE (Gris Foncé)
        self.dessinateur.color("#333333") 
        
        # Route Verticale
        self.dessinateur.goto(-demi_l, 400)
        self.dessinateur.begin_fill()
        self.dessinateur.goto(demi_l, 400)
        self.dessinateur.goto(demi_l, -400)
        self.dessinateur.goto(-demi_l, -400)
        self.dessinateur.goto(-demi_l, 400)
        self.dessinateur.end_fill()
        
        # Route Horizontale
        self.dessinateur.goto(-400, demi_l)
        self.dessinateur.begin_fill()
        self.dessinateur.goto(400, demi_l)
        self.dessinateur.goto(400, -demi_l)
        self.dessinateur.goto(-400, -demi_l)
        self.dessinateur.goto(-400, demi_l)
        self.dessinateur.end_fill()
        
        # 5. Lignes blanches pointillées
        self.dessinateur.color("white")
        self.dessinateur.width(3)
        
        # Fonction utilitaire locale pour dessiner des pointillés
        def dessiner_ligne_pointillee(x1, y1, x2, y2, long_tiret=20, long_espace=20):
            self.dessinateur.penup()
            self.dessinateur.goto(x1, y1)
            self.dessinateur.setheading(self.dessinateur.towards(x2, y2))
            
            dist = self.dessinateur.distance(x2, y2)
            couvert = 0
            while couvert < dist:
                self.dessinateur.pendown()
                pas = min(long_tiret, dist - couvert)
                self.dessinateur.forward(pas)
                couvert += pas
                self.dessinateur.penup()
                pas = min(long_espace, dist - couvert)
                self.dessinateur.forward(pas)
                couvert += pas

        # Ligne médiane Verticale
        dessiner_ligne_pointillee(0, 400, 0, demi_l + 25) # Haut
        dessiner_ligne_pointillee(0, -400, 0, -demi_l - 25) # Bas
        
        # Ligne médiane Horizontale
        dessiner_ligne_pointillee(-400, 0, -demi_l - 25, 0) # Gauche
        dessiner_ligne_pointillee(400, 0, demi_l + 25, 0) # Droite
        
        # 6. LIGNES D'ARRÊT (Stop Lines) 
        # Situées avant les passages piétons 
        self.dessinateur.color("white")
        self.dessinateur.width(6)
        
        dist_arret = demi_l + 60 # Position y=140
        
        # Arrêts Verticaux
        # Nord (venant du haut), voie de droite
        self.dessinateur.penup()
        self.dessinateur.goto(0, dist_arret) 
        self.dessinateur.pendown()
        self.dessinateur.goto(-demi_l, dist_arret)
        
        # Sud (venant du bas), voie de droite
        self.dessinateur.penup()
        self.dessinateur.goto(0, -dist_arret)
        self.dessinateur.pendown()
        self.dessinateur.goto(demi_l, -dist_arret)

        # Arrêts Horizontaux
        # Ouest (venant de gauche), voie du bas
        self.dessinateur.penup()
        self.dessinateur.goto(-dist_arret, 0)
        self.dessinateur.pendown()
        self.dessinateur.goto(-dist_arret, -demi_l)
        
        # Est (venant de droite), voie du haut
        self.dessinateur.penup()
        self.dessinateur.goto(dist_arret, 0)
        self.dessinateur.pendown()
        self.dessinateur.goto(dist_arret, demi_l)
        
        # 7. PASSAGES PIÉTONS (Zebra)
        # Dessinés entre la ligne d'arrêt et le carrefour
        self.dessiner_passage_pieton(-demi_l - 25, -demi_l, 20, demi_l*2, "verticale") # Gauche
        self.dessiner_passage_pieton(demi_l + 5, -demi_l, 20, demi_l*2, "verticale") # Droite
        self.dessiner_passage_pieton(-demi_l, demi_l + 5, demi_l*2, 20, "horizontale") # Haut
        self.dessiner_passage_pieton(-demi_l, -demi_l - 25, demi_l*2, 20, "horizontale") # Bas

    def dessiner_passage_pieton(self, x, y, l, h, orientation):
        """Dessine un passage piéton rayé."""
        self.dessinateur.color("white")
        self.dessinateur.width(1)
        self.dessinateur.penup()
        self.dessinateur.goto(x, y)
        
        bandes = 6
        if orientation == "verticale":
            h_bande = h / bandes / 2
            for i in range(bandes):
                self.dessinateur.goto(x, y + i * (h/bandes))
                self.dessinateur.begin_fill()
                for _ in range(2):
                    self.dessinateur.forward(l)
                    self.dessinateur.left(90)
                    self.dessinateur.forward(h_bande)
                    self.dessinateur.left(90)
                self.dessinateur.end_fill()
        else:
            l_bande = l / bandes / 2
            for i in range(bandes):
                self.dessinateur.goto(x + i * (l/bandes), y)
                self.dessinateur.begin_fill()
                for _ in range(2):
                    self.dessinateur.forward(l_bande)
                    self.dessinateur.left(90)
                    self.dessinateur.forward(h)
                    self.dessinateur.left(90)
                self.dessinateur.end_fill()

    def dessiner_decor(self):
        """Dessine des maisons, arbres et parcs pour rendre la scène vivante."""
        # Haut Gauche : Quartier Résidentiel
        self.dessiner_maison(-250, 200, "#E0A080") 
        self.dessiner_maison(-350, 280, "#D0C0A0") 
        self.dessiner_arbre(-180, 180)
        self.dessiner_arbre(-300, 150)
        self.dessiner_arbre(-280, 350)
        
        # Haut Droite : Parc / Aire de jeux
        self.dessiner_parc(200, 200)
        self.dessiner_arbre(320, 160)
        self.dessiner_arbre(150, 320)
        self.dessiner_arbre(350, 350)
        
        # Bas Gauche : Commerces
        self.dessiner_maison(-220, -220, "#CD5C5C") 
        self.dessiner_arbre(-320, -180)
        self.dessiner_arbre(-150, -300)
        
        # Bas Droite : quartier verte
        self.dessiner_maison(220, -250, "#8FBC8F") 
        self.dessiner_arbre(280, -150)
        self.dessiner_arbre(180, -350)
        
    def dessiner_maison(self, x, y, couleur):
        """Dessine une maison simple avec toit, cheminée, porte et fenêtres."""
        # Corps principal
        self.dessinateur.penup()
        self.dessinateur.goto(x, y)
        self.dessinateur.color(couleur)
        self.dessinateur.begin_fill()
        for _ in range(4):
            self.dessinateur.forward(70)
            self.dessinateur.left(90)
        self.dessinateur.end_fill()
        
        # Toit (Triangle avec débord)
        self.dessinateur.goto(x - 10, y + 70)
        self.dessinateur.color("#8B0000") 
        self.dessinateur.begin_fill()
        self.dessinateur.goto(x + 35, y + 115) 
        self.dessinateur.goto(x + 80, y + 70)
        self.dessinateur.goto(x - 10, y + 70)
        self.dessinateur.end_fill()
        
        # Cheminée
        self.dessinateur.goto(x + 55, y + 80)
        self.dessinateur.color("#696969") 
        self.dessinateur.begin_fill()
        self.dessinateur.goto(x + 55, y + 100)
        self.dessinateur.goto(x + 70, y + 100)
        self.dessinateur.goto(x + 70, y + 80)
        self.dessinateur.goto(x + 55, y + 80)
        self.dessinateur.end_fill()
        
        # Porte avec poignée
        self.dessinateur.goto(x + 25, y)
        self.dessinateur.color("#8B4513") 
        self.dessinateur.begin_fill()
        for _ in range(2):
            self.dessinateur.forward(20)
            self.dessinateur.left(90)
            self.dessinateur.forward(35)
            self.dessinateur.left(90)
        self.dessinateur.end_fill()
        
        # Poignée de porte
        self.dessinateur.goto(x + 40, y + 17)
        self.dessinateur.color("gold")
        self.dessinateur.begin_fill()
        self.dessinateur.circle(2)
        self.dessinateur.end_fill()
        
        # Fenêtres
        self.dessinateur.color("lightblue")
        self.dessiner_fenetre(x + 10, y + 40)
        self.dessiner_fenetre(x + 45, y + 40)

    def dessiner_fenetre(self, x, y):
        """Dessine une fenêtre avec cadre blanc."""
        # Cadre
        self.dessinateur.penup()
        self.dessinateur.goto(x, y)
        self.dessinateur.color("white")
        self.dessinateur.begin_fill()
        for _ in range(4):
            self.dessinateur.forward(19)
            self.dessinateur.left(90)
        self.dessinateur.end_fill()
        
        # Vitre
        self.dessinateur.goto(x+2, y+2)
        self.dessinateur.color("lightblue")
        self.dessinateur.begin_fill()
        for _ in range(4):
            self.dessinateur.forward(15)
            self.dessinateur.left(90)
        self.dessinateur.end_fill()

    def dessiner_arbre(self, x, y):
        """Dessine un arbre stylisé."""
        # Tronc
        self.dessinateur.penup()
        self.dessinateur.goto(x, y)
        self.dessinateur.color("#8B4513")
        self.dessinateur.begin_fill()
        self.dessinateur.goto(x + 15, y)
        self.dessinateur.goto(x + 15, y + 25)
        self.dessinateur.goto(x, y + 25)
        self.dessinateur.goto(x, y)
        self.dessinateur.end_fill()
        
        # Feuillage (3 cercles pour effet buisson)
        self.dessinateur.color("#228B22")
        
        # Cercle bas gauche
        self.dessinateur.goto(x + 0, y + 20)
        self.dessinateur.begin_fill()
        self.dessinateur.circle(15)
        self.dessinateur.end_fill()
        
        # Cercle bas droit
        self.dessinateur.goto(x + 25, y + 25)
        self.dessinateur.begin_fill()
        self.dessinateur.circle(15)
        self.dessinateur.end_fill()
        
        # Cercle haut
        self.dessinateur.goto(x + 12, y + 35)
        self.dessinateur.begin_fill()
        self.dessinateur.circle(18)
        self.dessinateur.end_fill()

    def dessiner_parc(self, x, y):
        
        # Bac à sable
        self.dessinateur.penup()
        self.dessinateur.goto(x, y)
        self.dessinateur.color("khaki")
        self.dessinateur.begin_fill()
        for _ in range(2):
            self.dessinateur.forward(100)
            self.dessinateur.circle(10, 90)
            self.dessinateur.forward(60)
            self.dessinateur.circle(10, 90)
        self.dessinateur.end_fill()
        
        # Toboggan (Rouge)
        # Échelle
        self.dessinateur.color("gray")
        self.dessinateur.width(3)
        self.dessinateur.goto(x + 20, y + 20)
        self.dessinateur.pendown()
        self.dessinateur.goto(x + 20, y + 80)
        self.dessinateur.penup()
        
        # Glissière
        self.dessinateur.color("red")
        self.dessinateur.width(5)
        self.dessinateur.goto(x + 20, y + 80)
        self.dessinateur.pendown()
        self.dessinateur.goto(x + 80, y + 20)
        self.dessinateur.penup()
        
        # Balançoire
        self.dessinateur.color("#8B4513")
        self.dessinateur.width(3)
        
        # Pied gauche
        self.dessinateur.goto(x + 60, y + 80)
        self.dessinateur.pendown()
        self.dessinateur.goto(x + 50, y + 130)
        self.dessinateur.goto(x + 40, y + 80)
        
        # Barre supérieure
        self.dessinateur.goto(x + 50, y + 130)
        self.dessinateur.goto(x + 100, y + 130)
        
        # Pied droit
        self.dessinateur.goto(x + 110, y + 80)
        self.dessinateur.goto(x + 100, y + 130)
        self.dessinateur.penup()
        
        # Cordes et Siège
        self.dessinateur.width(1)
        self.dessinateur.color("black")
        self.dessinateur.goto(x + 65, y + 130)
        self.dessinateur.pendown()
        self.dessinateur.goto(x + 65, y + 100)
        self.dessinateur.penup()
        self.dessinateur.goto(x + 75, y + 130)
        self.dessinateur.pendown()
        self.dessinateur.goto(x + 75, y + 100)
        self.dessinateur.penup()
        self.dessinateur.goto(x + 60, y + 100)
        self.dessinateur.pendown()
        self.dessinateur.goto(x + 80, y + 100)
        self.dessinateur.penup()

    def configurer_feux(self):
        """
        Calcule les positions et initialise les 4 feux tricolores.
        """
        # Configuration des feux : Position (x, y), Orientation, Échelle
        # Les feux sont placés aux 4 coins du carrefour.
        configurations = [
            # Feu 1: Pour voie Verticale MONTANTE (Coin bas droit)
            {"pos": (120, -140), "type": "VERTICAL", "echelle": 0.8},
            # Feu 2: Pour voie Verticale DESCENDANTE (Coin haut gauche)
            {"pos": (-120, 140), "type": "VERTICAL", "echelle": 0.8},
            # Feu 3: Pour voie Horizontale VERS DROITE (Coin bas gauche)
            {"pos": (-140, -120), "type": "HORIZONTAL", "echelle": 0.8},
            # Feu 4: Pour voie Horizontale VERS GAUCHE (Coin haut droit)
            {"pos": (140, 120), "type": "HORIZONTAL", "echelle": 0.8}
        ]
        
        for conf in configurations:
            self.creer_assemblage_feu(conf["pos"], conf["type"], conf["echelle"])

    def creer_assemblage_feu(self, pos, orientation, echelle=1.0):
        """Crée graphiquement un feu tricolore à la position donnée."""
        x, y = pos
        
        # Boîtier (Noir)
        cadre = turtle.Turtle()
        cadre.hideturtle()
        cadre.speed(0)
        cadre.penup()
        cadre.goto(x, y)
        cadre.color("black")
        
        # Dessin du rectangle du boîtier
        l, h = 20 * echelle, 50 * echelle
        if orientation == "HORIZONTAL":
           
            pass

        # Dessin centré
        cadre.begin_fill()
        for _ in range(2):
            cadre.forward(l)
            cadre.left(90)
            cadre.forward(h)
            cadre.left(90)
        cadre.end_fill()
        
        # Création des ampoules (Red, Orange, Green)
        # Ce sont des tortues indépendantes pour pouvoir changer leur couleur individuellement.
        rayon_lumiere = 6 * echelle
        
        # Rouge (Haut)
        feu_rouge = turtle.Turtle()
        feu_rouge.hideturtle()
        feu_rouge.speed(0)
        feu_rouge.penup()
        feu_rouge.shape("circle")
        feu_rouge.shapesize(echelle * 0.4)
        feu_rouge.color("#330000") 
        feu_rouge.goto(x + l/2, y + h - (h/6))
        feu_rouge.showturtle()
        
        # Orange (Milieu)
        feu_orange = turtle.Turtle()
        feu_orange.hideturtle()
        feu_orange.speed(0)
        feu_orange.penup()
        feu_orange.shape("circle")
        feu_orange.shapesize(echelle * 0.4)
        feu_orange.color("#332200") 
        feu_orange.goto(x + l/2, y + h/2)
        feu_orange.showturtle()
        
        # Vert (Bas)
        feu_vert = turtle.Turtle()
        feu_vert.hideturtle()
        feu_vert.speed(0)
        feu_vert.penup()
        feu_vert.shape("circle")
        feu_vert.shapesize(echelle * 0.4)
        feu_vert.color("#003300") 
        feu_vert.goto(x + l/2, y + (h/6))
        feu_vert.showturtle()
        
        # Stockage pour mise à jour ultérieure
        # On garde une référence pour pouvoir changer la couleur avec .color()
        self.feux_tricolores.append({
            'type': 'VOIE_VERTICALE' if orientation == 'VERTICAL' else 'VOIE_HORIZONTALE',
            'rouge': feu_rouge,
            'orange': feu_orange,
            'vert': feu_vert
        })

    def mettre_a_jour_feux(self, couleur_ns, couleur_ew):
        """Met à jour les 4 feux avec des couleurs explicites pour NS et EW."""
        
        couleur_verticale = couleur_ns
        couleur_horizontale = couleur_ew
        
        # Appliquer à tous les feux
        for ensemble_feu in self.feux_tricolores:
            # Réinitialiser
            ensemble_feu['rouge'].color("#330000")
            ensemble_feu['orange'].color("#332200")
            ensemble_feu['vert'].color("#003300")
            
            # Déterminer la couleur cible selon l'orientation du feu
            couleur_cible = couleur_verticale if ensemble_feu['type'] == 'VOIE_VERTICALE' else couleur_horizontale
            
            # Allumer la bonne ampoule
            if couleur_cible == "rouge":
                ensemble_feu['rouge'].color("red")
            elif couleur_cible == "orange":
                ensemble_feu['orange'].color("orange")
            elif couleur_cible == "vert":
                ensemble_feu['vert'].color("green")
            elif couleur_cible == "gris":
                pass # Tout éteint 
