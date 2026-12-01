import os
import openpyxl
from datetime import datetime, date
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from core.models import AnneeScolaire, Enseignant, Classe, Eleve, Inscription, Matiere, Note

class Command(BaseCommand):
    help = "Importe les données historiques depuis le fichier Excel du professeur vers la base Django"

    def add_arguments(self, parser):
        parser.add_argument('excel_file', type=str, help="Chemin vers le fichier Excel (.xlsx)")

    def handle(self, *args, **options):
        excel_path = options['excel_file']

        if not os.path.exists(excel_path):
            raise CommandError(f"Le fichier '{excel_path}' est introuvable.")

        self.stdout.write(self.style.NOTICE(f"Lecture du fichier : {excel_path}..."))

        try:
            wb = openpyxl.load_workbook(excel_path, data_only=True)
        except Exception as e:
            raise CommandError(f"Erreur d'ouverture du fichier Excel : {e}")

        # Dictionnaires pour mapper les ID d'origine du fichier Excel vers les objets Django créés
        id_map_annee = {}       # excel_id -> AnneeScolaire instance
        id_map_enseignant = {}  # excel_id -> Enseignant instance
        id_map_classe = {}      # excel_id -> Classe instance
        id_map_eleve = {}       # excel_id -> Eleve instance
        id_map_inscription = {} # excel_id -> Inscription instance
        id_map_matiere = {}     # excel_id -> Matiere instance

        stats = {
            'AnneeScolaire': {'excel': 0, 'created': 0, 'existing': 0},
            'Enseignant': {'excel': 0, 'created': 0, 'existing': 0},
            'Classe': {'excel': 0, 'created': 0, 'existing': 0},
            'Eleve': {'excel': 0, 'created': 0, 'existing': 0},
            'Inscription': {'excel': 0, 'created': 0, 'existing': 0},
            'Matiere': {'excel': 0, 'created': 0, 'existing': 0},
            'Note': {'excel': 0, 'created': 0, 'existing': 0},
        }

        # ---------------------------------------------------------------------
        # 1. Années Scolaires (Sheet: AnneesScolaires ou AnneeScolaire)
        # ---------------------------------------------------------------------
        sheet_annee = self.find_sheet(wb, ['AnneesScolaires', 'AnneeScolaire'])
        if sheet_annee:
            self.stdout.write("-> Importation des Années Scolaires...")
            for r in self.get_rows(sheet_annee):
                stats['AnneeScolaire']['excel'] += 1
                orig_id = r.get('id')
                libelle = str(r.get('libelle')).strip()
                date_debut = self.parse_date(r.get('date_debut'))
                date_fin = self.parse_date(r.get('date_fin'))

                obj, created = AnneeScolaire.objects.get_or_create(
                    libelle=libelle,
                    defaults={'date_debut': date_debut, 'date_fin': date_fin}
                )
                if created:
                    stats['AnneeScolaire']['created'] += 1
                else:
                    stats['AnneeScolaire']['existing'] += 1

                if orig_id is not None:
                    id_map_annee[orig_id] = obj

        # ---------------------------------------------------------------------
        # 2. Enseignants (Sheet: Enseignants ou Enseignant)
        # ---------------------------------------------------------------------
        sheet_ens = self.find_sheet(wb, ['Enseignants', 'Enseignant'])
        if sheet_ens:
            self.stdout.write("-> Importation des Enseignants...")
            for r in self.get_rows(sheet_ens):
                stats['Enseignant']['excel'] += 1
                orig_id = r.get('id')
                matricule = str(r.get('matricule')).strip()
                nom = str(r.get('nom', '')).strip()
                prenom = str(r.get('prenom', '')).strip()
                telephone = str(r.get('telephone', '')).strip() if r.get('telephone') else None

                obj, created = Enseignant.objects.get_or_create(
                    matricule=matricule,
                    defaults={'nom': nom, 'prenom': prenom, 'telephone': telephone}
                )
                if created:
                    stats['Enseignant']['created'] += 1
                else:
                    stats['Enseignant']['existing'] += 1

                if orig_id is not None:
                    id_map_enseignant[orig_id] = obj

        # ---------------------------------------------------------------------
        # 3. Classes (Sheet: Classes ou Classe)
        # ---------------------------------------------------------------------
        sheet_classes = self.find_sheet(wb, ['Classes', 'Classe'])
        if sheet_classes:
            self.stdout.write("-> Importation des Classes...")
            for r in self.get_rows(sheet_classes):
                stats['Classe']['excel'] += 1
                orig_id = r.get('id')
                nom = str(r.get('nom')).strip()
                niveau = int(r.get('niveau', 1))

                annee_id = r.get('annee_scolaire_id')
                annee_obj = id_map_annee.get(annee_id)
                if not annee_obj:
                    # Recherche alternative par libelle
                    annee_obj = AnneeScolaire.objects.filter(id=annee_id).first()

                ens_id = r.get('enseignant_id')
                ens_obj = id_map_enseignant.get(ens_id)

                obj, created = Classe.objects.get_or_create(
                    nom=nom,
                    annee_scolaire=annee_obj,
                    defaults={'niveau': niveau, 'enseignant': ens_obj}
                )
                if created:
                    stats['Classe']['created'] += 1
                else:
                    stats['Classe']['existing'] += 1

                if orig_id is not None:
                    id_map_classe[orig_id] = obj

        # ---------------------------------------------------------------------
        # 4. Élèves (Sheet: Eleves ou Eleve)
        # ---------------------------------------------------------------------
        sheet_eleves = self.find_sheet(wb, ['Eleves', 'Eleve'])
        if sheet_eleves:
            self.stdout.write("-> Importation des Élèves...")
            for r in self.get_rows(sheet_eleves):
                stats['Eleve']['excel'] += 1
                orig_id = r.get('id')
                matricule = str(r.get('matricule')).strip()
                nom = str(r.get('nom', '')).strip()
                prenom = str(r.get('prenom', '')).strip()
                date_naiss = self.parse_date(r.get('date_naissance'))
                sexe = str(r.get('sexe', 'M')).strip()

                obj, created = Eleve.objects.get_or_create(
                    matricule=matricule,
                    defaults={
                        'nom': nom,
                        'prenom': prenom,
                        'date_naissance': date_naiss,
                        'sexe': sexe
                    }
                )
                if created:
                    stats['Eleve']['created'] += 1
                else:
                    stats['Eleve']['existing'] += 1

                if orig_id is not None:
                    id_map_eleve[orig_id] = obj

        # ---------------------------------------------------------------------
        # 5. Inscriptions (Sheet: Inscriptions ou Inscription)
        # ---------------------------------------------------------------------
        sheet_inscriptions = self.find_sheet(wb, ['Inscriptions', 'Inscription'])
        if sheet_inscriptions:
            self.stdout.write("-> Importation des Inscriptions...")
            for r in self.get_rows(sheet_inscriptions):
                stats['Inscription']['excel'] += 1
                orig_id = r.get('id')

                eleve_id = r.get('eleve_id')
                classe_id = r.get('classe_id')

                eleve_obj = id_map_eleve.get(eleve_id)
                classe_obj = id_map_classe.get(classe_id)

                if not eleve_obj or not classe_obj:
                    continue

                date_insc = self.parse_date(r.get('date_inscription'))
                statut = str(r.get('statut', 'Validée')).strip()

                obj, created = Inscription.objects.get_or_create(
                    eleve=eleve_obj,
                    classe=classe_obj,
                    defaults={'date_inscription': date_insc, 'statut': statut}
                )
                if created:
                    stats['Inscription']['created'] += 1
                else:
                    stats['Inscription']['existing'] += 1

                if orig_id is not None:
                    id_map_inscription[orig_id] = obj

        # ---------------------------------------------------------------------
        # 6. Matières (Sheet: Matieres ou Matiere)
        # ---------------------------------------------------------------------
        sheet_matieres = self.find_sheet(wb, ['Matieres', 'Matiere'])
        if sheet_matieres:
            self.stdout.write("-> Importation des Matières...")
            for r in self.get_rows(sheet_matieres):
                stats['Matiere']['excel'] += 1
                orig_id = r.get('id')
                code = str(r.get('code')).strip()
                libelle = str(r.get('libelle', '')).strip()

                obj, created = Matiere.objects.get_or_create(
                    code=code,
                    defaults={'libelle': libelle}
                )
                if created:
                    stats['Matiere']['created'] += 1
                else:
                    stats['Matiere']['existing'] += 1

                if orig_id is not None:
                    id_map_matiere[orig_id] = obj

        # ---------------------------------------------------------------------
        # 7. Notes (Sheet: Notes ou Note - Utilisation de bulk_create optimisé)
        # ---------------------------------------------------------------------
        sheet_notes = self.find_sheet(wb, ['Notes', 'Note'])
        if sheet_notes:
            self.stdout.write("-> Importation des Notes (chargement optimisé)...")
            rows_notes = self.get_rows(sheet_notes)
            stats['Note']['excel'] = len(rows_notes)

            # Vérifier si des notes existent déjà pour éviter les doublons
            existing_count = Note.objects.count()
            if existing_count == 0:
                notes_to_create = []
                for r in rows_notes:
                    insc_id = r.get('inscription_id')
                    mat_id = r.get('matiere_id')

                    insc_obj = id_map_inscription.get(insc_id)
                    mat_obj = id_map_matiere.get(mat_id)

                    if not insc_obj or not mat_obj:
                        continue

                    valeur = float(r.get('valeur', 0))
                    evaluation = str(r.get('evaluation', '')).strip()
                    date_eval = self.parse_date(r.get('date_evaluation'))

                    notes_to_create.append(Note(
                        inscription=insc_obj,
                        matiere=mat_obj,
                        valeur=valeur,
                        evaluation=evaluation,
                        date_evaluation=date_eval
                    ))

                # Insertion par paquets de 2000 pour une vitesse maximale
                with transaction.atomic():
                    Note.objects.bulk_create(notes_to_create, batch_size=2000)
                stats['Note']['created'] = len(notes_to_create)
            else:
                # Les notes existent déjà
                stats['Note']['existing'] = stats['Note']['excel']

        # ---------------------------------------------------------------------
        # Rapport de contrôle d'intégrité (Question 3)
        # ---------------------------------------------------------------------
        self.stdout.write("\n" + "=" * 68)
        self.stdout.write(self.style.SUCCESS("RAPPORT DE CONTRÔLE D'INTÉGRITÉ DES DONNÉES (EXCEL vs DJANGO)"))
        self.stdout.write("=" * 68)
        self.stdout.write(f"{'Table':<18} | {'Lignes Excel':<14} | {'Créés':<10} | {'Existants/Ignorés':<18}")
        self.stdout.write("-" * 68)
        for model_name, s in stats.items():
            self.stdout.write(f"{model_name:<18} | {s['excel']:<14} | {s['created']:<10} | {s['existing']:<18}")
        self.stdout.write("=" * 68)
        self.stdout.write(self.style.SUCCESS("Importation terminée avec succès !"))

    def find_sheet(self, wb, possible_names):
        for name in possible_names:
            if name in wb.sheetnames:
                return wb[name]
        return None

    def get_rows(self, ws):
        all_rows = list(ws.iter_rows(values_only=True))
        if not all_rows or len(all_rows) < 2:
            return []
        headers = [str(h).strip().lower() for h in all_rows[0] if h is not None]
        data = []
        for row in all_rows[1:]:
            if any(cell is not None for cell in row):
                row_dict = dict(zip(headers, row[:len(headers)]))
                data.append(row_dict)
        return data

    def parse_date(self, val):
        if val is None:
            return date.today()
        if isinstance(val, (datetime, date)):
            return val.date() if isinstance(val, datetime) else val
        val_str = str(val).strip()
        for fmt in ('%Y-%m-%d', '%d/%m/%Y', '%d-%m-%Y'):
            try:
                return datetime.strptime(val_str, fmt).date()
            except ValueError:
                pass
        return date.today()
