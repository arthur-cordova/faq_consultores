"""
Módulo de processamento de arquivos com IA
- Extrai texto de PDFs
- Transcreve vídeos usando Whisper (OpenAI)
"""

import whisper
import PyPDF2
import os
from django.conf import settings

# Variável global para carregar o modelo apenas uma vez
_modelo_whisper = None

def get_whisper_model():
    """Carrega o modelo Whisper (cache para não recarregar toda vez)"""
    global _modelo_whisper
    if _modelo_whisper is None:
        print("🔄 Carregando modelo Whisper... (pode levar alguns segundos na primeira vez)")
        # Use 'tiny' para mais rápido (menos preciso) ou 'base' para melhor qualidade
        _modelo_whisper = whisper.load_model("base")
        print("✅ Modelo Whisper carregado com sucesso!")
    return _modelo_whisper

def extrair_texto_pdf(caminho_arquivo):
    """
    Extrai todo o texto de um arquivo PDF
    Retorna o texto extraído ou mensagem de erro
    """
    try:
        texto_completo = ""
        with open(caminho_arquivo, 'rb') as arquivo:
            leitor = PyPDF2.PdfReader(arquivo)
            num_paginas = len(leitor.pages)
            print(f"📄 PDF tem {num_paginas} página(s)")
            
            for i, pagina in enumerate(leitor.pages):
                texto_pagina = pagina.extract_text()
                if texto_pagina:
                    texto_completo += texto_pagina + "\n"
                print(f"   Página {i+1}/{num_paginas} processada")
        
        if texto_completo.strip():
            print(f"✅ PDF processado! {len(texto_completo)} caracteres extraídos.")
            return texto_completo.strip()
        else:
            return "[Nenhum texto encontrado neste PDF. Pode ser um documento escaneado.]"
    
    except Exception as e:
        print(f"❌ Erro ao extrair PDF: {e}")
        return f"[Erro ao processar PDF: {str(e)}]"

def transcrever_video(caminho_arquivo):
    """
    Transcreve o áudio de um arquivo de vídeo usando Whisper
    Retorna o texto transcrito ou mensagem de erro
    """
    try:
        modelo = get_whisper_model()
        print(f"🎬 Transcrevendo vídeo: {os.path.basename(caminho_arquivo)}")
        print("   Isso pode levar alguns segundos/minutos dependendo do tamanho...")
        
        resultado = modelo.transcribe(caminho_arquivo)
        texto = resultado["text"]
        
        print(f"✅ Vídeo transcrito! {len(texto)} caracteres.")
        return texto
    
    except Exception as e:
        print(f"❌ Erro ao transcrever vídeo: {e}")
        return f"[Erro ao processar vídeo: {str(e)}]"

def processar_arquivo(tutorial):
    """
    Função principal - detecta o tipo do arquivo e chama o processador adequado
    
    Args:
        tutorial: objeto Tutorial (com campos .video e .descricao)
    
    Returns:
        str: texto extraído do arquivo
    """
    caminho = tutorial.video.path
    nome_arquivo = tutorial.video.name.lower()
    
    print(f"\n{'='*50}")
    print(f"🔍 Iniciando processamento do arquivo: {nome_arquivo}")
    print(f"📁 Caminho: {caminho}")
    print(f"{'='*50}")
    
    # Detecta o tipo pelo final do nome do arquivo
    if nome_arquivo.endswith('.pdf'):
        print("📑 Tipo detectado: PDF")
        texto = extrair_texto_pdf(caminho)
        
    elif nome_arquivo.endswith(('.mp4', '.mov', '.avi', '.mkv', '.mpeg', '.mp3', '.wav')):
        print("🎬 Tipo detectado: Vídeo/Áudio")
        texto = transcrever_video(caminho)
        
    else:
        print("⚠️ Tipo de arquivo não reconhecido, usando descrição como fallback")
        texto = tutorial.descricao if tutorial.descricao else "[Sem conteúdo para processar]"
    
    print(f"\n📝 Resumo do texto extraído (primeiros 200 caracteres):")
    print(f"   {texto[:200]}...")
    print(f"{'='*50}\n")
    
    return texto