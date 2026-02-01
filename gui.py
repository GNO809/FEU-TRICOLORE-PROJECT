import turtle
from turtle_scene import TrafficScene

class Bouton:
    def __init__(self, nom, etiquette, x, y, l, h, rappel):
        self.nom = nom
        self.etiquette = etiquette
        self.x = x
        self.y = y
        self.l = l
        self.h = h
        self.rappel = rappel
        self.actif = True

    def dessiner(self, dessinateur):
        # Dessiner le corps du bouton
        dessinateur.penup()
        dessinateur.goto(self.x - self.l/2, self.y + self.h/2)
        dessinateur.pendown()

       
        if self.nom == 'stop':
            couleur_remplissage = "#FF6B6B" 
        elif self.nom == 'play':
            couleur_remplissage = "#4ECDC4"
        elif self.nom == 'pause':
            couleur_remplissage = "#FFE66D"
        else:
            couleur_remplissage = "#DDDDDD" 

        dessinateur.color("black", couleur_remplissage)
        dessinateur.begin_fill()
        for _ in range(2):
            dessinateur.forward(self.l)
            dessinateur.right(90)
            dessinateur.forward(self.h)
            dessinateur.right(90)
        dessinateur.end_fill()

        # Dessiner le texte
        dessinateur.penup()
        dessinateur.goto(self.x, self.y - 10) 
        dessinateur.color("black")
        dessinateur.write(self.etiquette, align="center", font=("Arial", 10, "bold"))

    def est_clique(self, x, y):
       

        gauche = self.x - self.l/2
        droite = self.x + self.l/2
        haut = self.y + self.h/2
        bas = self.y - self.h/2

        return gauche <= x <= droite and bas <= y <= haut

class UnifiedTrafficScene(TrafficScene):
    def __init__(self, click_callback):
        self.texte_statut = "Prêt"

        
        super().__init__()

      
        self.screen.setup(width=1200, height=800)

        self.rappel_clic = click_callback
        self.boutons = []
        self.scenario_actuel = "NORMAL" 

       
        self.dessinateur_ui = turtle.Turtle()
        self.dessinateur_ui.hideturtle()
        self.dessinateur_ui.speed(0)
        self.dessinateur_ui.penup()

        
        self.screen.onclick(self.sur_clic_ecran)

        self.dessiner_panneau_controle()

    def dessiner_panneau_controle(self):
       
        self.dessinateur_ui.clear()

        
        self.dessinateur_ui.goto(410, 400)
        self.dessinateur_ui.color("black", "#EEEEEE") 
        self.dessinateur_ui.begin_fill()
        self.dessinateur_ui.goto(600, 400)
        self.dessinateur_ui.goto(600, -400)
        self.dessinateur_ui.goto(410, -400)
        self.dessinateur_ui.goto(410, 400)
        self.dessinateur_ui.end_fill()

       
        x_c = 505
        btn_w = 140
        btn_h = 40

        self.dessinateur_ui.penup()
        self.dessinateur_ui.goto(505, -360)
        self.dessinateur_ui.color("black")
        self.dessinateur_ui.write(
            f"État : {self.texte_statut}",
            align="center",
            font=("Arial", 10, "italic")
        )

        # Dessiner les en-têtes
        def dessiner_entete(text, y):
            self.dessinateur_ui.penup()
            self.dessinateur_ui.goto(x_c, y)
            self.dessinateur_ui.color("#333333")
            self.dessinateur_ui.write(text, align="center", font=("Arial", 12, "bold", "underline"))

       
        dessiner_entete("SIMULATION", 360)

        self.boutons = [
            Bouton("play", "▶ PLAY", x_c, 320, btn_w, btn_h, lambda: self.rappel_clic("play")),
            Bouton("pause", "⏸ PAUSE", x_c, 270, btn_w, btn_h, lambda: self.rappel_clic("pause")),
            Bouton("stop", "⏹ STOP", x_c, 220, btn_w, btn_h, lambda: self.rappel_clic("stop")),
            Bouton("reset", "🔄 RESET", x_c, 170, btn_w, btn_h, lambda: self.rappel_clic("reset"))
        ]

        # Section 2: Scenarios
        dessiner_entete("SCÉNARIOS", 120)

      
        scens = [
            ("NORMAL", "NORMAL"),
            ("POINTE", "HEURE POINTE"),
            ("NUIT", "MODE NUIT"),
            ("MANUEL", "MODE MANUEL")
        ]

        y_start = 80
        for key, label in scens:
            
            b = Bouton(f"scen_{key}", label, x_c, y_start, btn_w, btn_h, lambda k=key: self.rappel_clic(f"scen_{k}"))
            self.boutons.append(b)
            y_start -= 50

       
        dessiner_entete("MANUEL", -150)

        self.boutons.append(
            Bouton("manual_change", "CHANGER FEU", x_c, -190, btn_w, btn_h, lambda: self.rappel_clic("manual_change"))
        )

       
        dessiner_entete("LOGS", -250)

        self.boutons.append(
            Bouton("view_logs", "VOIR LOGS", x_c, -290, btn_w, btn_h, lambda: self.rappel_clic("view_logs"))
        )

        # Dessiner tous les boutons
        for btn in self.boutons:
           
            if btn.nom == f"scen_{self.scenario_actuel}":
               
                self.dessinateur_ui.goto(btn.x - btn.l/2 - 2, btn.y + btn.h/2 + 2)
                self.dessinateur_ui.color("blue")
                self.dessinateur_ui.width(3)
                self.dessinateur_ui.pendown()
                for _ in range(2):
                    self.dessinateur_ui.forward(btn.l + 4)
                    self.dessinateur_ui.right(90)
                    self.dessinateur_ui.forward(btn.h + 4)
                    self.dessinateur_ui.right(90)
                self.dessinateur_ui.penup()
                self.dessinateur_ui.width(1)

            btn.dessiner(self.dessinateur_ui)

    def definir_scenario_actif(self, key):
        self.scenario_actuel = key
        self.dessiner_panneau_controle()

    def mettre_a_jour_bouton_scenario(self, text):
        pass 
    def redessiner_boutons(self):
       
        self.dessiner_panneau_controle()

    def sur_clic_ecran(self, x, y):
        
        for btn in self.boutons:
            if btn.est_clique(x, y):
                
                print(f"Clicked {btn.nom}")
                if btn.rappel:
                    btn.rappel()
                return

    def mettre_a_jour_statut(self, text):
        self.texte_statut = text
        self.dessiner_panneau_controle()
