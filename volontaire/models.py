from django.db import models


class Pays(models.Model):
    nom = models.CharField(max_length=100)
    code = models.CharField(max_length=3, unique=True)

    class Meta:
        verbose_name = 'Pays'
        verbose_name_plural = 'Pays'
        ordering = ['nom']

    def __str__(self):
        return self.nom


class Departement(models.Model):
    nom = models.CharField(max_length=100)
    pays = models.ForeignKey(Pays, on_delete=models.CASCADE, related_name='departements')

    class Meta:
        verbose_name = 'Département'
        verbose_name_plural = 'Départements'
        ordering = ['nom']

    def __str__(self):
        return f"{self.nom} ({self.pays.nom})"


class CommuneResidence(models.Model):
    nom = models.CharField(max_length=100)
    departement = models.ForeignKey(Departement, on_delete=models.CASCADE, related_name='communes')

    class Meta:
        verbose_name = 'Commune'
        verbose_name_plural = 'Communes'
        ordering = ['nom']

    def __str__(self):
        return f"{self.nom} ({self.departement.nom})"


class Volontaire(models.Model):
    SEXE_CHOICES = [
        ('M', 'Masculin'),
        ('F', 'Féminin'),
    ]

    STATUT_CHOICES = [
        ('ACTIF', 'Actif'),
        ('INACTIF', 'Inactif'),
    ]

    nom = models.CharField(max_length=100)
    prenoms = models.CharField(max_length=200)
    sexe = models.CharField(max_length=1, choices=SEXE_CHOICES)
    contact = models.CharField(max_length=20)
    email = models.EmailField()
    commune = models.ForeignKey(CommuneResidence, on_delete=models.PROTECT, related_name='volontaires')
    statut = models.CharField(max_length=10, choices=STATUT_CHOICES, default='ACTIF')
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-date_creation']
        verbose_name = 'Volontaire'
        verbose_name_plural = 'Volontaires'

    def __str__(self):
        return f"{self.nom} {self.prenoms}"