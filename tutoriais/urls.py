from django.urls import path
from . import views # Importa as funções criadas no views.py

urlpatterns = [
    path('', views.index, name='index'),
    path('tutorial/<int:id>/', views.detalhe, name='detalhe'),
    path('upload/', views.upload_tutorial, name='upload'),
    path('editar/<int:id>/', views.editar_tutorial, name='editar'),
    path('excluir/<int:id>/', views.excluir_tutorial, name='excluir'), 
]
