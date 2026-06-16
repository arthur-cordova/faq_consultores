from django.shortcuts import render, redirect, get_object_or_404
from .models import Tutorial
from .forms import TutorialForm 
from django.db.models import Q
from .processador import processar_arquivo
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.mixins import LoginRequiredMixin  # se usar classes, mas vamos usar decorators

# Função para verificar se o usuário é gerente
def is_manager(user):
    return user.is_authenticated and user.is_staff  # is_staff = gerente/superusuário

@login_required
def index(request):
    lista_tutoriais = Tutorial.objects.all()
    termo_busca = request.GET.get('busca')

    if termo_busca:
        # Busca nos campos: título, descrição E TEXTO EXTRAÍDO PELA IA
        lista_tutoriais = lista_tutoriais.filter(
            Q(titulo__icontains=termo_busca) | 
            Q(descricao__icontains=termo_busca) |
            Q(texto_extraido__icontains=termo_busca)  # 🔥 NOVO: busca semântica no conteúdo processado
        )
        
        # Opcional: mostrar quantos resultados encontrou
        print(f"🔍 Busca por '{termo_busca}' encontrou {lista_tutoriais.count()} resultados")
    
    contexto = {
        'tutoriais': lista_tutoriais,
        'termo_busca': termo_busca,  # Mantém o termo no input
    }
    return render(request, 'index.html', contexto)

@login_required
def detalhe(request, id):
    # Busca o tutorial pelo ID. Se não existir, joga um erro 404
    tutorial = get_object_or_404(Tutorial, id=id)
    
    contexto = {
        'tutorial': tutorial
    }
    return render(request, 'detalhe.html', contexto)


# NOVA FUNÇÃO PARA UPLOAD
@login_required
@user_passes_test(is_manager)
def upload_tutorial(request):
    if request.method == 'POST':
        form = TutorialForm(request.POST, request.FILES)
        if form.is_valid():
            tutorial = form.save(commit=False)
            if request.user.is_authenticated:
                tutorial.usuario = request.user
            tutorial.save()  # Salva primeiro (o arquivo é salvo no disco)
            
            # 🔥 PROCESSAMENTO COM IA
            try:
                print("🤖 Iniciando processamento com IA...")
                texto_processado = processar_arquivo(tutorial)
                tutorial.texto_extraido = texto_processado
                tutorial.save()  # Salva o texto extraído
                print("✅ IA processou o arquivo com sucesso!")
            except Exception as e:
                print(f"❌ Erro no processamento da IA: {e}")
                tutorial.texto_extraido = f"[Erro no processamento: {str(e)}]"
                tutorial.save()
            
            return redirect('index')
    else:
        form = TutorialForm()
    
    return render(request, 'upload.html', {'form': form})

@login_required
@user_passes_test(is_manager)
def editar_tutorial(request, id):
    tutorial = get_object_or_404(Tutorial, id=id)
    
    if request.method == 'POST':
        form = TutorialForm(request.POST, request.FILES, instance=tutorial)
        if form.is_valid():
            # Verifica se um novo arquivo foi enviado
            novo_arquivo = 'video' in request.FILES
            
            if novo_arquivo:
                # Pega o caminho do arquivo antigo para deletar depois
                caminho_antigo = tutorial.video.path if tutorial.video else None
                
                # Salva o tutorial com o novo arquivo
                tutorial = form.save()
                
                # Agora processa o novo arquivo (já está salvo no disco)
                try:
                    texto_processado = processar_arquivo(tutorial)
                    tutorial.texto_extraido = texto_processado
                    tutorial.save()
                    print("✅ Novo arquivo processado com sucesso!")
                except Exception as e:
                    tutorial.texto_extraido = f"[Erro: {str(e)}]"
                    tutorial.save()
                    print(f"❌ Erro ao processar novo arquivo: {e}")
                
                # Deleta o arquivo antigo do disco (opcional)
                if caminho_antigo and caminho_antigo != tutorial.video.path:
                    import os
                    if os.path.isfile(caminho_antigo):
                        os.remove(caminho_antigo)
                        print(f"🗑️ Arquivo antigo removido: {caminho_antigo}")
            else:
                # Sem novo arquivo, só salva os campos de texto
                tutorial = form.save()
            
            return redirect('detalhe', id=tutorial.id)
    else:
        form = TutorialForm(instance=tutorial)
    
    return render(request, 'editar.html', {'form': form, 'tutorial': tutorial})

@login_required
@user_passes_test(is_manager)
def excluir_tutorial(request, id):
    tutorial = get_object_or_404(Tutorial, id=id)
    
    if request.method == 'POST':
        # Opcional: deletar o arquivo físico também
        if tutorial.video:
            import os
            if os.path.isfile(tutorial.video.path):
                os.remove(tutorial.video.path)
        tutorial.delete()
        return redirect('index')
    
    return render(request, 'excluir.html', {'tutorial': tutorial})

