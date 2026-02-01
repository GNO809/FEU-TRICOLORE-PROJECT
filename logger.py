class SimulationLogger:
    def __init__(self, db, traffic_light, vehicle_manager):
        self.db = db
        self.traffic_light = traffic_light
        self.vehicle_manager = vehicle_manager

    def log_state(self, type_action, action, current_scenario_key, etat_feu=None):
        
        scenario = current_scenario_key
        
        # Récupérer l'état des feux si non spécifié
        if etat_feu is None:
            ns, ew = self.traffic_light.obtenir_couleurs()
            etat_feu = f"NS:{ns}|EW:{ew}"

        # 1. Log Action
        action_id = self.db.log_action(type_action, action, etat_feu, scenario)
        
        self.db.log_vehicle_snapshot(action_id, self.vehicle_manager.vehicles)

    def log_vehicle_reset(self, vehicle):
        """Logs the removal of a vehicle during reset."""
        try:
            self.db.log_event(
                "VOITURE", 
                f"Disparition (Reset) - {vehicle.type_desc}", 
                id_voiture=vehicle.id, 
                pos_x=vehicle.xcor(), 
                pos_y=vehicle.ycor(), 
                vitesse=vehicle.current_speed
            )
        except Exception:
            pass
