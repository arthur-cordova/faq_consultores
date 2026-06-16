from django.db import models
from django.contrib.auth.models import User #Importa a tabela de usuário padrão do Django

class Tutorial(models.Model):
    usuario = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    titulo = models.CharField(max_length=150)
    descricao = models.TextField()
    video = models.FileField(upload_to= "videos/")
    data_upload = models.DateTimeField(auto_now_add=True)

    # 🔥 NOVO CAMPO - Guarda o texto processado pela IA
    texto_extraido = models.TextField(blank=True, null=True, help_text="Texto extraído do vídeo/PDF pela IA")

    def __str__(self):
        return self.titulo # Usar título como "nome" ao criar novo objeto no banco