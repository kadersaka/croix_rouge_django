from rest_framework import serializers
from .models import Volontaire, Pays, Departement, CommuneResidence


class PaysSerializer(serializers.ModelSerializer):
    class Meta:
        model = Pays
        fields = '__all__'


class DepartementSerializer(serializers.ModelSerializer):
    pays_nom = serializers.CharField(source='pays.nom', read_only=True)

    class Meta:
        model = Departement
        fields = '__all__'


class CommuneSerializer(serializers.ModelSerializer):
    departement_nom = serializers.CharField(source='departement.nom', read_only=True)
    pays_nom = serializers.CharField(source='departement.pays.nom', read_only=True)

    class Meta:
        model = CommuneResidence
        fields = '__all__'


class VolontaireSerializer(serializers.ModelSerializer):
    commune_nom = serializers.CharField(source='commune.nom', read_only=True)
    departement_nom = serializers.CharField(source='commune.departement.nom', read_only=True)
    pays_nom = serializers.CharField(source='commune.departement.pays.nom', read_only=True)

    class Meta:
        model = Volontaire
        fields = '__all__'
        read_only_fields = ['date_creation', 'date_modification']

    def validate_contact(self, value):
        if not value.replace('+', '').replace(' ', '').isdigit():
            raise serializers.ValidationError("Le contact doit contenir uniquement des chiffres")
        return value

    def validate_email(self, value):
        if Volontaire.objects.filter(email=value).exclude(pk=self.instance.pk if self.instance else None).exists():
            raise serializers.ValidationError("Cet email existe déjà")
        return value