def _dossier_donnees(self):
        app = App.get_running_app()
        if app and getattr(app, "user_data_dir", None):
            os.makedirs(app.user_data_dir, exist_ok=True)
            return app.user_data_dir
        return os.getcwd()

    def _sauvegarder_fichier(self, *_):
        nom_fic = self.inp_fichier.text.strip() or "devoirs_classe"
        chemin = os.path.join(self._dossier_donnees(), nom_fic)
        try:
            sauvegarde = sauvegarder_dv1_json(
                chemin,
                self.inp_classe.text or "Classe",
                self.eleves_classe,
                nb_devoirs_defaut=self.nb_devoirs_session,
            )
        except OSError as err:
            afficher_message("Erreur sauvegarde", str(err))
            return
        afficher_message("Enregistre", f"Fichier sauvegarde :\n{sauvegarde}")

    def _charger_fichier(self, *_):
        nom_fic = self.inp_fichier.text.strip() or "devoirs_classe"
        if not nom_fic.endswith(".dv1.json"):
            nom_fic = f"{nom_fic}.dv1.json"
        chemin = os.path.join(self._dossier_donnees(), nom_fic)
        try:
            titre_classe, eleves, nb_defaut = charger_dv1_json(chemin)
        except (OSError, ValueError) as err:
            afficher_message("Erreur chargement", str(err))
            return

        self.inp_classe.text = titre_classe
        self.nb_devoirs_session = nb_defaut
        self.inp_nb_devoirs.text = str(nb_defaut)
        self.eleves_classe = eleves
        self._preparer_nouvel_eleve()
        self._rafraichir_classement()
        afficher_message("Charge", f"{len(eleves)} eleve(s) charge(s) depuis :\n{chemin}")