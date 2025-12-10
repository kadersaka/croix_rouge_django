from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import VolontaireViewSet, PaysViewSet, DepartementViewSet, CommuneViewSet, index

router = DefaultRouter()
router.register(r'pays', PaysViewSet, basename='pays')
router.register(r'departements', DepartementViewSet, basename='departement')
router.register(r'communes', CommuneViewSet, basename='commune')
router.register(r'volontaires', VolontaireViewSet, basename='volontaire')

urlpatterns = [
    path('', index, name='index'),
    path('api/', include(router.urls)),
]
