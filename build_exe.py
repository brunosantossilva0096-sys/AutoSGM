#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script para criar executável do AutoSGM OCR
Utiliza PyInstaller para gerar arquivo .exe standalone
"""

import os
import sys
import shutil
from pathlib import Path

def create_executable():
    """Cria executável usando PyInstaller"""
    
    print("🔨 Criando executável do AutoSGM OCR...")
    
    # Verifica se PyInstaller está instalado
    try:
        import PyInstaller
    except ImportError:
        print("❌ PyInstaller não encontrado. Instalando...")
        os.system("pip install pyinstaller")
    
    # Limpa builds anteriores
    for dir_name in ['build', 'dist']:
        if os.path.exists(dir_name):
            shutil.rmtree(dir_name)
            print(f"🧹 Limpando diretório {dir_name}...")
    
    # Comando PyInstaller
    pyinstaller_cmd = [
        'pyinstaller',
        '--name=AutoSGM_OCR',
        '--windowed',  # Sem console
        '--onefile',   # Arquivo único
        '--icon=icon.ico',  # Ícone (se existir)
        '--add-data=config.ini;.',  # Inclui arquivo de configuração
        '--add-data=README.md;.',   # Inclui documentação
        '--hidden-import=PIL._tkinter_finder',
        '--hidden-import=customtkinter',
        '--hidden-import=easyocr',
        '--hidden-import=pytesseract',
        '--hidden-import=cv2',
        '--hidden-import=pandas',
        '--hidden-import=openpyxl',
        '--hidden-import=pyautogui',
        '--hidden-import=pywinauto',
        '--hidden-import=sqlite3',
        'main_ocr.py'
    ]
    
    # Remove --icon se não existir arquivo de ícone
    if not os.path.exists('icon.ico'):
        pyinstaller_cmd.remove('--icon=icon.ico')
    
    # Executa PyInstaller
    cmd = ' '.join(pyinstaller_cmd)
    print(f"🚀 Executando: {cmd}")
    
    result = os.system(cmd)
    
    if result == 0:
        print("✅ Executável criado com sucesso!")
        print(f"📦 Localização: {os.path.abspath('dist/AutoSGM_OCR.exe')}")
        
        # Cria pasta de distribuição
        dist_folder = "AutoSGM_OCR_Distribution"
        if os.path.exists(dist_folder):
            shutil.rmtree(dist_folder)
        
        os.makedirs(dist_folder)
        
        # Copia executável
        shutil.copy('dist/AutoSGM_OCR.exe', dist_folder)
        
        # Copia arquivos necessários
        required_files = [
            'README.md',
            'config.ini',
            'requirements.txt'
        ]
        
        for file in required_files:
            if os.path.exists(file):
                shutil.copy(file, dist_folder)
        
        # Cria pastas vazias
        for folder in ['screenshots', 'logs', 'reports', 'processed_images']:
            os.makedirs(os.path.join(dist_folder, folder), exist_ok=True)
        
        # Cria arquivo de instruções
        instructions = """🚀 AUTO SGM OCR - INSTRUÇÕES DE INSTALAÇÃO

1. Execute o arquivo AutoSGM_OCR.exe
2. Na primeira execução, configure o caminho do SGM na aba "Configuração"
3. Selecione uma pasta com imagens de documentos
4. Clique em "Iniciar Processamento" para automatizar os cadastros

📋 REQUISITOS:
- Windows 10 ou superior
- SGM (Sistema de Gestão Municipal) instalado
- Tesseract OCR (opcional, para melhor reconhecimento)

🔧 CONFIGURAÇÃO:
- Configure o título da janela do SGM
- Ajuste os delays conforme necessário
- Escolha o motor OCR (EasyOCR recomendado)

📞 SUPORTE:
- Verifique o arquivo de log em logs/sgm_ocr.log
- Consulte o README.md para mais informações
"""
        
        with open(os.path.join(dist_folder, 'INSTRUCOES.txt'), 'w', encoding='utf-8') as f:
            f.write(instructions)
        
        print(f"📦 Pacote de distribuição criado: {os.path.abspath(dist_folder)}")
        print("🎉 Sistema pronto para distribuição!")
        
    else:
        print("❌ Erro ao criar executável!")
        return False
    
    return True

if __name__ == "__main__":
    create_executable()
