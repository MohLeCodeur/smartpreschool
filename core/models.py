from django.db import models

class AnneeScolaire(models.Model):
    libelle = models.CharField(max_length=100, unique=True)
    date_debut = models.DateField()
    date_fin = models.DateField()

    class Meta:
        verbose_name = "Année Scolaire"
        verbose_name_plural = "Années Scolaires"

    def __str__(self):
        return self.libelle


class Enseignant(models.Model):
    matricule = models.CharField(max_length=50, unique=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    telephone = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        verbose_name = "Enseignant"
        verbose_name_plural = "Enseignants"

    def __str__(self):
        return f"{self.prenom} {self.nom} ({self.matricule})"


class Classe(models.Model):
    niveau = models.IntegerField()
    nom = models.CharField(max_length=100)
    annee_scolaire = models.ForeignKey(
        AnneeScolaire, on_delete=models.CASCADE, related_name='classes'
    )
    enseignant = models.ForeignKey(
        Enseignant, on_delete=models.SET_NULL, null=True, blank=True, related_name='classes'
    )

    class Meta:
        verbose_name = "Classe"
        verbose_name_plural = "Classes"
        unique_together = ('nom', 'annee_scolaire')

    def __str__(self):
        return f"{self.nom} (Niveau {self.niveau}) - {self.annee_scolaire.libelle}"


class Eleve(models.Model):
    matricule = models.CharField(max_length=50, unique=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    date_naissance = models.DateField()
    sexe = models.CharField(max_length=10)

    class Meta:
        verbose_name = "Élève"
        verbose_name_plural = "Élèves"

    def __str__(self):
        return f"{self.prenom} {self.nom} ({self.matricule})"


class Inscription(models.Model):
    date_inscription = models.DateField()
    statut = models.CharField(max_length=50, default='inscrit')
    classe = models.ForeignKey(
        Classe, on_delete=models.CASCADE, related_name='inscriptions'
    )
    eleve = models.ForeignKey(
        Eleve, on_delete=models.CASCADE, related_name='inscriptions'
    )

    class Meta:
        verbose_name = "Inscription"
        verbose_name_plural = "Inscriptions"
        unique_together = ('classe', 'eleve')

    def __str__(self):
        return f"{self.eleve} inscrit(e) en {self.classe.nom}"


class Matiere(models.Model):
    code = models.CharField(max_length=50, unique=True)
    libelle = models.CharField(max_length=100)

    class Meta:
        verbose_name = "Matière"
        verbose_name_plural = "Matières"

    def __str__(self):
        return f"{self.libelle} ({self.code})"


class Note(models.Model):
    valeur = models.DecimalField(max_digits=5, decimal_places=2)
    evaluation = models.CharField(max_length=100)
    date_evaluation = models.DateField()
    inscription = models.ForeignKey(
        Inscription, on_delete=models.CASCADE, related_name='notes'
    )
    matiere = models.ForeignKey(
        Matiere, on_delete=models.CASCADE, related_name='notes'
    )

    class Meta:
        verbose_name = "Note"
        verbose_name_plural = "Notes"

    def __str__(self):
        return f"{self.valeur}/20 - {self.matiere.libelle} ({self.inscription.eleve.nom})"
