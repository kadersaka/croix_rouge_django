from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from django.db.models import Q, Count
from django.shortcuts import render
import pandas as pd
import io
from .models import Volontaire, Pays, Departement, CommuneResidence
from .serializers import VolontaireSerializer, PaysSerializer, DepartementSerializer, CommuneSerializer


def index(request):
    return render(request, 'volontaire/index.html')


class PaysViewSet(viewsets.ModelViewSet):
    queryset = Pays.objects.all()
    serializer_class = PaysSerializer


class DepartementViewSet(viewsets.ModelViewSet):
    queryset = Departement.objects.all()
    serializer_class = DepartementSerializer

    def get_queryset(self):
        queryset = Departement.objects.all()
        pays_id = self.request.query_params.get('pays', None)
        if pays_id:
            queryset = queryset.filter(pays_id=pays_id)
        return queryset


class CommuneViewSet(viewsets.ModelViewSet):
    queryset = CommuneResidence.objects.all()
    serializer_class = CommuneSerializer

    def get_queryset(self):
        queryset = CommuneResidence.objects.all()
        departement_id = self.request.query_params.get('departement', None)
        if departement_id:
            queryset = queryset.filter(departement_id=departement_id)
        return queryset


class VolontaireViewSet(viewsets.ModelViewSet):
    queryset = Volontaire.objects.select_related('commune__departement__pays').all()
    serializer_class = VolontaireSerializer

    def get_queryset(self):
        queryset = Volontaire.objects.select_related('commune__departement__pays').all()

        commune_id = self.request.query_params.get('commune', None)
        statut = self.request.query_params.get('statut', None)
        sexe = self.request.query_params.get('sexe', None)
        search = self.request.query_params.get('search', None)

        if commune_id:
            queryset = queryset.filter(commune_id=commune_id)

        if statut:
            queryset = queryset.filter(statut=statut)

        if sexe:
            queryset = queryset.filter(sexe=sexe)

        if search:
            queryset = queryset.filter(
                Q(nom__icontains=search) |
                Q(prenoms__icontains=search) |
                Q(email__icontains=search) |
                Q(contact__icontains=search)
            )

        return queryset

    @action(detail=False, methods=['post'])
    def importer(self, request):
        file = request.FILES.get('fichier')

        if not file:
            return Response(
                {'erreur': 'Aucun fichier fourni'},
                status=status.HTTP_400_BAD_REQUEST
            )

        try:
            if file.name.endswith('.csv'):
                df = pd.read_csv(file)
            elif file.name.endswith(('.xls', '.xlsx')):
                df = pd.read_excel(file)
            else:
                return Response(
                    {'erreur': 'Format de fichier non supporté. Utilisez CSV ou Excel'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            colonnes_requises = ['nom', 'prenoms', 'sexe', 'contact', 'email', 'commune_id', 'statut']
            colonnes_manquantes = [col for col in colonnes_requises if col not in df.columns]

            if colonnes_manquantes:
                return Response(
                    {'erreur': f'Colonnes manquantes: {", ".join(colonnes_manquantes)}'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            succes = 0
            erreurs = []

            for index, row in df.iterrows():
                try:
                    commune = CommuneResidence.objects.get(id=row['commune_id'])

                    volontaire = Volontaire(
                        nom=row['nom'],
                        prenoms=row['prenoms'],
                        sexe=row['sexe'],
                        contact=str(row['contact']),
                        email=row['email'],
                        commune=commune,
                        statut=row['statut']
                    )
                    volontaire.full_clean()
                    volontaire.save()
                    succes += 1

                except CommuneResidence.DoesNotExist:
                    erreurs.append(f"Ligne {index + 2}: Commune ID {row['commune_id']} n'existe pas")
                except Exception as e:
                    erreurs.append(f"Ligne {index + 2}: {str(e)}")

            return Response({
                'message': f'{succes} volontaires importés avec succès',
                'succes': succes,
                'erreurs': erreurs
            }, status=status.HTTP_201_CREATED)

        except Exception as e:
            return Response(
                {'erreur': f'Erreur lors de la lecture du fichier: {str(e)}'},
                status=status.HTTP_400_BAD_REQUEST
            )

    @action(detail=False, methods=['get'])
    def template(self, request):
        data = {
            'nom': ['DUPONT', 'MARTIN'],
            'prenoms': ['Jean Pierre', 'Marie Claire'],
            'sexe': ['M', 'F'],
            'contact': ['+22997123456', '+22997654321'],
            'email': ['jean@example.com', 'marie@example.com'],
            'commune_id': [1, 1],
            'statut': ['ACTIF', 'ACTIF']
        }

        df = pd.DataFrame(data)

        format_type = request.query_params.get('format', 'csv')

        if format_type == 'excel':
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Volontaires')
            output.seek(0)

            from django.http import HttpResponse
            response = HttpResponse(
                output.read(),
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = 'attachment; filename=template_volontaires.xlsx'
            return response
        else:
            output = io.StringIO()
            df.to_csv(output, index=False)
            output.seek(0)

            from django.http import HttpResponse
            response = HttpResponse(output.read(), content_type='text/csv')
            response['Content-Disposition'] = 'attachment; filename=template_volontaires.csv'
            return response

    @action(detail=False, methods=['get'])
    def statistiques(self, request):
        total = Volontaire.objects.count()
        actifs = Volontaire.objects.filter(statut='ACTIF').count()
        inactifs = Volontaire.objects.filter(statut='INACTIF').count()

        par_sexe = Volontaire.objects.values('sexe').annotate(total=Count('id'))
        par_commune = Volontaire.objects.values('commune__nom').annotate(total=Count('id')).order_by('-total')

        stats = {
            'total_volontaires': total,
            'actifs': actifs,
            'inactifs': inactifs,
            'par_sexe': list(par_sexe),
            'par_commune': list(par_commune)
        }

        return Response(stats)

    @action(detail=False, methods=['get'])
    def exporter(self, request):
        format_type = request.query_params.get('format', 'excel')

        commune_id = request.query_params.get('commune', None)
        statut = request.query_params.get('statut', None)
        sexe = request.query_params.get('sexe', None)
        search = request.query_params.get('search', None)

        queryset = Volontaire.objects.select_related('commune__departement__pays').all()

        if commune_id:
            queryset = queryset.filter(commune_id=commune_id)
        if statut:
            queryset = queryset.filter(statut=statut)
        if sexe:
            queryset = queryset.filter(sexe=sexe)
        if search:
            queryset = queryset.filter(
                Q(nom__icontains=search) |
                Q(prenoms__icontains=search) |
                Q(email__icontains=search) |
                Q(contact__icontains=search)
            )

        data = []
        for v in queryset:
            data.append({
                'ID': v.id,
                'Nom': v.nom,
                'Prénoms': v.prenoms,
                'Sexe': 'Masculin' if v.sexe == 'M' else 'Féminin',
                'Contact': v.contact,
                'Email': v.email,
                'Commune': v.commune.nom,
                'Département': v.commune.departement.nom,
                'Pays': v.commune.departement.pays.nom,
                'Statut': v.statut,
                'Date création': v.date_creation.strftime('%d/%m/%Y %H:%M')
            })

        df = pd.DataFrame(data)

        if format_type == 'excel':
            output = io.BytesIO()
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                df.to_excel(writer, index=False, sheet_name='Volontaires')

                worksheet = writer.sheets['Volontaires']
                for column in worksheet.columns:
                    max_length = 0
                    column_letter = column[0].column_letter
                    for cell in column:
                        try:
                            if len(str(cell.value)) > max_length:
                                max_length = len(cell.value)
                        except:
                            pass
                    adjusted_width = min(max_length + 2, 50)
                    worksheet.column_dimensions[column_letter].width = adjusted_width

            output.seek(0)

            from django.http import HttpResponse
            from datetime import datetime
            filename = f"volontaires_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"
            response = HttpResponse(
                output.read(),
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename={filename}'
            return response
        else:
            output = io.StringIO()
            df.to_csv(output, index=False)
            output.seek(0)

            from django.http import HttpResponse
            from datetime import datetime
            filename = f"volontaires_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            response = HttpResponse(output.read(), content_type='text/csv; charset=utf-8')
            response['Content-Disposition'] = f'attachment; filename={filename}'
            return response

