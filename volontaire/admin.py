from django.contrib import admin
from .models import Volontaire, Pays, Departement, CommuneResidence


@admin.register(Pays)
class PaysAdmin(admin.ModelAdmin):
    list_display = ['nom', 'code']
    search_fields = ['nom', 'code']


@admin.register(Departement)
class DepartementAdmin(admin.ModelAdmin):
    list_display = ['nom', 'pays']
    list_filter = ['pays']
    search_fields = ['nom']


@admin.register(CommuneResidence)
class CommuneAdmin(admin.ModelAdmin):
    list_display = ['nom', 'departement', 'get_pays']
    list_filter = ['departement__pays', 'departement']
    search_fields = ['nom']

    def get_pays(self, obj):
        return obj.departement.pays.nom

    get_pays.short_description = 'Pays'


@admin.register(Volontaire)
class VolontaireAdmin(admin.ModelAdmin):
    list_display = ['nom', 'prenoms', 'sexe', 'contact', 'email', 'commune', 'statut', 'date_creation']
    list_filter = ['statut', 'sexe', 'commune__departement__pays', 'commune__departement', 'commune']
    search_fields = ['nom', 'prenoms', 'email', 'contact']
    list_per_page = 20
