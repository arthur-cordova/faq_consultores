"""
URL configuration for setup project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.0/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
from django.contrib import admin
from django.urls import path, include
from django.conf import settings
from django.views.static import serve                            
from ranged_fileresponse import RangedFileResponse
from django.conf.urls.static import static           

def serve_video_streaming(request, path, document_root=None):
    # 1. Usamos o serve padrão para obter as informações do cabeçalho (como content_type)
    response = serve(request, path, document_root=document_root)
    
    # 2. Descobrimos o caminho absoluto do arquivo no computador
    import os
    caminho_completo = os.path.join(document_root, path)
    
    # 3. Abrimos o arquivo de vídeo em modo de leitura binária ('rb')
    arquivo_aberto = open(caminho_completo, 'rb')
    
    # 4. Passamos o objeto do arquivo real aberto para o gerenciador de streaming
    ranged_response = RangedFileResponse(request, arquivo_aberto, content_type=response['Content-Type'])
    return ranged_response

urlpatterns = [
    path('admin/', admin.site.urls),
    path('accounts/', include('django.contrib.auth.urls')),  # 🔥 NOVO - login/logout
    path('', include('tutoriais.urls')),
]

if settings.DEBUG:
    urlpatterns += [
        path('media/<path:path>', serve_video_streaming, {'document_root': settings.MEDIA_ROOT}),
    ]