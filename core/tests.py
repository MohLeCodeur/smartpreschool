from datetime import date
from django.contrib.auth.models import User
from django.test import Client, TestCase
from django.urls import reverse

from .models import AnneeScolaire, Classe, Eleve, Inscription
from .pdf_utils import generate_attestations_pdf


class SmartPreschoolTestCase(TestCase):
    """Tests unitaires et d'intégration pour SmartPreschool."""

    def setUp(self):
        self.annee = AnneeScolaire.objects.create(
            libelle="2025-2026",
            date_debut=date(2025, 9, 15),
            date_fin=date(2026, 6, 30),
        )
        self.classe = Classe.objects.create(
            niveau=1,
            nom="Petite Section A",
            annee_scolaire=self.annee,
        )
        self.eleve = Eleve.objects.create(
            matricule="ELV-001",
            nom="Kouassi",
            prenom="Aya",
            date_naissance=date(2021, 5, 12),
            sexe="F",
        )
        self.inscription = Inscription.objects.create(
            date_inscription=date(2025, 9, 10),
            statut="inscrit",
            classe=self.classe,
            eleve=self.eleve,
        )
        self.admin_user = User.objects.create_superuser(
            username="admin_test",
            email="admin@example.com",
            password="password123",
        )

    def test_inscription_str(self):
        """Vérifie la représentation textuelle d'une inscription."""
        self.assertIn("Aya Kouassi", str(self.inscription))
        self.assertIn("Petite Section A", str(self.inscription))

    def test_generate_attestation_pdf_bytes(self):
        """Vérifie que generate_attestations_pdf produit un PDF valide."""
        pdf_bytes = generate_attestations_pdf([self.inscription])
        self.assertTrue(pdf_bytes.startswith(b"%PDF-"))
        self.assertGreater(len(pdf_bytes), 1000)

    def test_admin_attestation_pdf_view(self):
        """Vérifie la route admin de génération d'attestation PDF."""
        client = Client()
        client.force_login(self.admin_user)
        url = reverse("admin:core_inscription_attestation", args=[self.inscription.pk])
        response = client.get(url)
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response["Content-Type"], "application/pdf")
        self.assertTrue(response.content.startswith(b"%PDF-"))
