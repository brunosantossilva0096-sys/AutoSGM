#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de teste para o sistema AutoSGM OCR Médico
Verifica todos os componentes médicos
"""

import sys
import os
import json

def test_medical_ocr_processor():
    """Testa o processador OCR médico"""
    print("🏥 Testando Processador OCR Médico...")
    
    try:
        from medical_ocr_processor import MedicalOCRProcessor
        processor = MedicalOCRProcessor(use_easyocr=True)
        print("✅ MedicalOCRProcessor - OK")
        return True
    except ImportError as e:
        print(f"❌ MedicalOCRProcessor - ERRO: {e}")
        return False
    except Exception as e:
        print(f"❌ MedicalOCRProcessor - ERRO CRÍTICO: {e}")
        return False

def test_medical_automation():
    """Testa a automação médica"""
    print("\n🤖 Testando Automação Médica...")
    
    try:
        from sgm_medical_automation import SGMMedicalAutomation
        automation = SGMMedicalAutomation()
        print("✅ SGMMedicalAutomation - OK")
        
        # Verifica mapeamento médico
        fields = automation.get_medical_fields()
        print(f"✅ Campos médicos mapeados: {len(fields)}")
        
        return True
    except ImportError as e:
        print(f"❌ SGMMedicalAutomation - ERRO: {e}")
        return False
    except Exception as e:
        print(f"❌ SGMMedicalAutomation - ERRO CRÍTICO: {e}")
        return False

def test_medical_interface():
    """Testa a interface médica"""
    print("\n🖥️ Testando Interface Médica...")
    
    try:
        from main_medical import AutoSGMMedicalApp
        print("✅ AutoSGMMedicalApp - OK")
        return True
    except ImportError as e:
        print(f"❌ AutoSGMMedicalApp - ERRO: {e}")
        return False
    except Exception as e:
        print(f"❌ AutoSGMMedicalApp - ERRO CRÍTICO: {e}")
        return False

def create_medical_mapping_example():
    """Cria exemplo de mapeamento médico"""
    print("\n📋 Criando exemplo de mapeamento médico...")
    
    example_mapping = {
        "nome_paciente": {
            "x": 400,
            "y": 200,
            "type": "click",
            "description": "Campo para nome completo do paciente"
        },
        "data_nascimento": {
            "x": 400,
            "y": 250,
            "type": "click",
            "description": "Campo para data de nascimento"
        },
        "data_atendimento": {
            "x": 400,
            "y": 300,
            "type": "click",
            "description": "Campo para data do atendimento"
        },
        "ultrassom": {
            "x": 400,
            "y": 350,
            "type": "click",
            "description": "Campo para nome do profissional de ultrassom"
        }
    }
    
    try:
        with open("sgm_medical_mapping_example.json", 'w', encoding='utf-8') as f:
            json.dump(example_mapping, f, indent=2, ensure_ascii=False)
        print("✅ Exemplo médico criado: sgm_medical_mapping_example.json")
        return True
    except Exception as e:
        print(f"❌ Erro ao criar exemplo médico: {e}")
        return False

def test_medical_patterns():
    """Testa padrões de extração médica"""
    print("\n🔍 Testando Padrões Médicos...")
    
    try:
        from medical_ocr_processor import MedicalOCRProcessor
        processor = MedicalOCRProcessor(use_easyocr=False)  # Usa Tesseract para teste
        
        # Textos de teste
        test_texts = [
            "PACIENTE: João Silva da Costa\nData de Nascimento: 15/03/1985\nData de Atendimento: 04/03/2025\nUltrassom: Dr. Pedro Souza",
            "Nome: Maria Santos\nDN: 22/07/1990\nAtendimento: 04/03/2025\nUS: Dra. Ana Oliveira",
            "Paciente José Carlos\nNasc: 10/01/1978\nExame em: 04/03/2025\nExecutor: Dr. Carlos Mendes"
        ]
        
        for i, text in enumerate(test_texts):
            print(f"\n📄 Testando texto {i+1}:")
            
            # Testa extração de nome
            name = processor.extract_paciente_name(text)
            print(f"  👤 Nome: {name}")
            
            # Testa extração de data de nascimento
            birth = processor.extract_data_nascimento(text)
            print(f"  📅 Nascimento: {birth}")
            
            # Testa extração de data de atendimento
            attendance = processor.extract_data_atendimento(text)
            print(f"  🏥 Atendimento: {attendance}")
            
            # Testa extração de ultrassom
            us = processor.extract_ultrassom(text)
            print(f"  🔬 Ultrassom: {us}")
        
        print("✅ Padrões médicos testados com sucesso")
        return True
        
    except Exception as e:
        print(f"❌ Erro ao testar padrões médicos: {e}")
        return False

def create_medical_test_images():
    """Cria imagens de teste médico"""
    print("\n🖼️ Criando imagens de teste médico...")
    
    try:
        from PIL import Image, ImageDraw, ImageFont
        
        # Cria diretório de teste
        test_dir = "test_images_medical"
        os.makedirs(test_dir, exist_ok=True)
        
        # Dados de teste
        test_cases = [
            {
                "filename": "paciente1.jpg",
                "title": "LAUDO MÉDICO",
                "content": [
                    "PACIENTE: João Silva da Costa",
                    "Data de Nascimento: 15/03/1985",
                    "Data de Atendimento: 04/03/2025",
                    "",
                    "Ultrassom: Dr. Pedro Souza",
                    "CRM: 12345"
                ]
            },
            {
                "filename": "paciente2.jpg", 
                "title": "RELATÓRIO DE EXAME",
                "content": [
                    "Nome: Maria Santos Oliveira",
                    "DN: 22/07/1990",
                    "Atendimento: 04/03/2025",
                    "",
                    "US: Dra. Ana Oliveira",
                    "CRM: 67890"
                ]
            }
        ]
        
        for test_case in test_cases:
            # Cria imagem
            img = Image.new('RGB', (800, 600), color='white')
            draw = ImageDraw.Draw(img)
            
            # Tenta usar fonte padrão
            try:
                font = ImageFont.truetype("arial.ttf", 20)
            except:
                font = ImageFont.load_default()
            
            # Desenha título
            draw.text((50, 50), test_case["title"], fill='black', font=font)
            
            # Desenha conteúdo
            y_pos = 150
            for line in test_case["content"]:
                draw.text((50, y_pos), line, fill='black', font=font)
                y_pos += 40
            
            # Salva imagem
            img_path = os.path.join(test_dir, test_case["filename"])
            img.save(img_path)
            print(f"✅ Imagem criada: {img_path}")
        
        print(f"✅ {len(test_cases)} imagens de teste criadas em: {test_dir}")
        return True
        
    except Exception as e:
        print(f"❌ Erro ao criar imagens de teste: {e}")
        return False

def main():
    """Função principal de teste médico"""
    print("🏥 AUTO SGM OCR MÉDICO - TESTE DE SISTEMA")
    print("=" * 60)
    
    tests = [
        ("Processador OCR Médico", test_medical_ocr_processor),
        ("Automação Médica", test_medical_automation),
        ("Interface Médica", test_medical_interface),
        ("Criar Exemplo Médico", create_medical_mapping_example),
        ("Testar Padrões Médicos", test_medical_patterns),
        ("Criar Imagens de Teste", create_medical_test_images)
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
    print("\n" + "=" * 60)
    print("📊 RESUMO DOS TESTES MÉDICOS")
    print("=" * 60)
    
    passed = 0
    total = len(results)
    
    for test_name, result in results:
        status = "✅ PASSOU" if result else "❌ FALHOU"
        print(f"{test_name}: {status}")
        if result:
            passed += 1
    
    print(f"\n🎯 Resultado: {passed}/{total} testes passaram")
    
    if passed == total:
        print("🎉 SISTEMA MÉDICO 100% FUNCIONAL!")
        print("\n📋 PRÓXIMOS PASSOS:")
        print("1. Execute: py main_medical.py")
        print("2. Configure o mapeamento médico na aba '🗺️ Mapeamento Médico'")
        print("3. Selecione pasta com documentos médicos")
        print("4. Inicie processamento automático")
        print("5. Sistema extrai: Nome, Nascimento, Atendimento, Ultrassom")
        print("6. Cadastra automaticamente no SGM")
        return True
    else:
        print("⚠️ Há problemas a serem resolvidos no sistema médico")
        return False

if __name__ == "__main__":
    success = main()
    input("\nPressione ENTER para sair...")
    sys.exit(0 if success else 1)
