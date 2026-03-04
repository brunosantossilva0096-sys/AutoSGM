#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de teste rápido para o AutoSGM OCR
Verifica se todos os componentes estão funcionando
"""

import sys
import os

def test_imports():
    """Testa se todas as bibliotecas foram importadas com sucesso"""
    print("🔍 Testando importações...")
    
    try:
        import pyautogui
        print("✅ pyautogui - OK")
    except ImportError as e:
        print(f"❌ pyautogui - ERRO: {e}")
        return False
    
    try:
        import pywinauto
        print("✅ pywinauto - OK")
    except ImportError as e:
        print(f"❌ pywinauto - ERRO: {e}")
        return False
    
    try:
        import pandas
        print("✅ pandas - OK")
    except ImportError as e:
        print(f"❌ pandas - ERRO: {e}")
        return False
    
    try:
        import customtkinter
        print("✅ customtkinter - OK")
    except ImportError as e:
        print(f"❌ customtkinter - ERRO: {e}")
        return False
    
    try:
        import cv2
        print("✅ opencv-python - OK")
    except ImportError as e:
        print(f"❌ opencv-python - ERRO: {e}")
        return False
    
    try:
        import pytesseract
        print("✅ pytesseract - OK")
    except ImportError as e:
        print(f"❌ pytesseract - ERRO: {e}")
        return False
    
    try:
        import easyocr
        print("✅ easyocr - OK")
    except ImportError as e:
        print(f"❌ easyocr - ERRO: {e}")
        return False
    
    try:
        from PIL import Image
        print("✅ pillow - OK")
    except ImportError as e:
        print(f"❌ pillow - ERRO: {e}")
        return False
    
    return True

def test_ocr():
    """Testa o processador OCR"""
    print("\n🔍 Testando OCR...")
    
    try:
        from ocr_processor import OCRProcessor
        processor = OCRProcessor(use_easyocr=True)
        print("✅ OCR Processor - OK")
        return True
    except Exception as e:
        print(f"❌ OCR Processor - ERRO: {e}")
        return False

def test_sgm_automation():
    """Testa o módulo SGM"""
    print("\n🔍 Testando automação SGM...")
    
    try:
        from sgm_automation import SGMAutomator
        automator = SGMAutomator()
        print("✅ SGM Automator - OK")
        return True
    except Exception as e:
        print(f"❌ SGM Automator - ERRO: {e}")
        return False

def test_integration():
    """Testa a integração completa"""
    print("\n🔍 Testando integração completa...")
    
    try:
        from sgm_ocr_automation import SGMOcraAutomation
        automation = SGMOcraAutomation()
        print("✅ Integração OCR + SGM - OK")
        return True
    except Exception as e:
        print(f"❌ Integração OCR + SGM - ERRO: {e}")
        return False

def test_directories():
    """Verifica se os diretórios necessários existem"""
    print("\n🔍 Verificando diretórios...")
    
    directories = ['screenshots', 'logs', 'reports', 'processed_images']
    all_ok = True
    
    for directory in directories:
        if os.path.exists(directory):
            print(f"✅ {directory} - OK")
        else:
            print(f"❌ {directory} - NÃO EXISTE")
            all_ok = False
    
    return all_ok

def main():
    """Função principal de teste"""
    print("🚀 AUTO SGM OCR - TESTE DE SISTEMA")
    print("=" * 50)
    
    tests = [
        ("Importações", test_imports),
        ("OCR", test_ocr),
        ("Automação SGM", test_sgm_automation),
        ("Integração", test_integration),
        ("Diretórios", test_directories)
    ]
    
    results = []
    
    for test_name, test_func in tests:
        try:
            result = test_func()
            results.append((test_name, result))
        except Exception as e:
            print(f"❌ {test_name} - ERRO CRÍTICO: {e}")
            results.append((test_name, False))
    
    # Resumo final
    print("\n" + "=" * 50)
    print("📊 RESUMO DOS TESTES")
    print("=" * 50)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSOU" if result else "❌ FALHOU"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Resultado: {passed}/{total} testes passaram")
    
    if passed == total:
        print("🎉 SISTEMA 100% FUNCIONAL!")
        print("\n📋 PRÓXIMOS PASSOS:")
        print("1. Execute: py main_ocr.py")
        print("2. Configure o SGM na aba 'Configuração'")
        print("3. Selecione uma pasta com imagens")
        print("4. Comece a automatizar!")
        return True
    else:
        print("⚠️ Há problemas a serem resolvidos")
        return False

if __name__ == "__main__":
    success = main()
    input("\nPressione ENTER para sair...")
    sys.exit(0 if success else 1)
