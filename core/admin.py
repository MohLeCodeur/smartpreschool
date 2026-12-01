from django.contrib import admin
from django.http import HttpResponse
from django.shortcuts import get_object_or_404
from django.urls import path, reverse
from django.utils.html import format_html

from .models import AnneeScolaire, Enseignant, Classe, Eleve, Inscription, Matiere, Note
from .pdf_utils import generate_attestations_pdf

@admin.register(AnneeScolaire)
class AnneeScolaireAdmin(admin.ModelAdmin):
    list_display = ('libelle', 'date_debut', 'date_fin')

@admin.register(Enseignant)
class EnseignantAdmin(admin.ModelAdmin):
    list_display = ('matricule', 'nom', 'prenom', 'telephone')

@admin.register(Classe)
class ClasseAdmin(admin.ModelAdmin):
    list_display = ('nom', 'niveau', 'annee_scolaire', 'enseignant')

@admin.register(Eleve)
class EleveAdmin(admin.ModelAdmin):
    list_display = ('matricule', 'nom', 'prenom', 'date_naissance', 'sexe')

@admin.register(Inscription)
class InscriptionAdmin(admin.ModelAdmin):
    list_display = ('eleve', 'classe', 'date_inscription', 'statut', 'attestation_button')
    list_filter = ('statut', 'classe', 'classe__annee_scolaire')
    search_fields = ('eleve__nom', 'eleve__prenom', 'eleve__matricule')
    actions = ['generer_attestations_pdf']

    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path(
                '<int:inscription_id>/attestation/',
                self.admin_site.admin_view(self.attestation_pdf_view),
                name='core_inscription_attestation',
            ),
        ]
        return custom_urls + urls

    def attestation_pdf_view(self, request, inscription_id):
        """Génère et retourne l'attestation d'inscription PDF pour une inscription."""
        inscription = get_object_or_404(
            Inscription.objects.select_related('eleve', 'classe', 'classe__annee_scolaire'),
            pk=inscription_id,
        )
        pdf_bytes = generate_attestations_pdf([inscription])
        filename = f"attestation_{inscription.eleve.matricule}.pdf"
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = f'inline; filename="{filename}"'
        return response

    @admin.display(description="Attestation")
    def attestation_button(self, obj):
        url = reverse('admin:core_inscription_attestation', args=[obj.pk])
        return format_html(
            '<a class="button btn btn-sm btn-primary" href="{}" target="_blank">Attestation PDF</a>',
            url,
        )

    @admin.action(description="Générer les attestations d'inscription (PDF)")
    def generer_attestations_pdf(self, request, queryset):
        """Génère un seul PDF contenant une attestation par page pour les inscriptions sélectionnées."""
        inscriptions = queryset.select_related('eleve', 'classe', 'classe__annee_scolaire')
        pdf_bytes = generate_attestations_pdf(inscriptions)
        response = HttpResponse(pdf_bytes, content_type='application/pdf')
        response['Content-Disposition'] = 'attachment; filename="attestations_inscription.pdf"'
        return response

@admin.register(Matiere)
class MatiereAdmin(admin.ModelAdmin):
    list_display = ('code', 'libelle')

@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ('inscription', 'matiere', 'valeur', 'evaluation', 'date_evaluation')
