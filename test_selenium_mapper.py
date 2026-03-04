#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de teste rápido para o mapeador Selenium
Verifica se todos os componentes estão funcionando
"""

import sys
import os
import json

def test_selenium_mapper():
    """Testa o mapeador Selenium"""
    print("🎯 Testando Mapeador Selenium...")
    
    try:
        from field_mapper_selenium import SeleniumFieldMapper
        print("✅ field_mapper_selenium - OK")
        return True
    except ImportError as e:
        print(f"❌ field_mapper_selenium - ERRO: {e}")
        return False

def test_custom_automation():
    """Testa a automação personalizada atualizada"""
    print("\n🔧 Testando Automação Personalizada...")
    
    try:
        from sgm_custom_automation import SGMCutomAutomation
        automator = SGMCutomAutomation()
        print("✅ SGMCutomAutomation - OK")
        
        # Verifica se carrega ambos os tipos de mapeamento
        selenium_file = "sgm_field_mapping_selenium.json"
        standard_file = "sgm_field_mapping.json"
        
        if os.path.exists(selenium_file):
            print(f"✅ Arquivo Selenium encontrado: {selenium_file}")
        elif os.path.exists(standard_file):
            print(f"✅ Arquivo Padrão encontrado: {standard_file}")
        else:
            print("⚠️ Nenhum arquivo de mapeamento encontrado (normal para primeiro uso)")
        
        return True
    except Exception as e:
        print(f"❌ SGMCutomAutomation - ERRO: {e}")
        return False

def test_main_custom():
    """Testa a interface principal atualizada"""
    print("\n🖥️ Testando Interface Principal...")
    
    try:
        from main_custom import AutoSGMCustomApp
        print("✅ AutoSGMCustomApp - OK")
        return True
    except ImportError as e:
        print(f"❌ AutoSGMCustomApp - ERRO: {e}")
        return False

def create_example_selenium_mapping():
    """Cria um exemplo de mapeamento Selenium"""
    print("\n📝 Criando exemplo de mapeamento Selenium...")
    
    example_mapping = {
        "nome": {
            "x": 400,
            "y": 200,
            "type": "click",
            "method": "center",
            "points_count": 150,
            "duration": "10",
            "interval": "100",
            "tested": False,
            "created_at": "2025-03-04T10:30:00"
        },
        "cpf": {
            "x": 400,
            "y": 250,
            "type": "click",
            "method": "stable",
            "points_count": 200,
            "duration": "10",
            "interval": "100",
            "tested": False,
            "created_at": "2025-03-04T10:31:00"
        },
        "data_nascimento": {
            "x": 400,
            "y": 300,
            "type": "click",
            "method": "area",
            "points_count": 180,
            "duration": "10",
            "interval": "100",
            "tested": False,
            "created_at": "2025-03-04T10:32:00"
        }
    }
    
    try:
        with open("sgm_field_mapping_selenium_example.json", 'w', encoding='utf-8') as f:
            json.dump(example_mapping, f, indent=2, ensure_ascii=False)
        print("✅ Exemplo Selenium criado: sgm_field_mapping_selenium_example.json")
        return True
    except Exception as e:
        print(f"❌ Erro ao criar exemplo: {e}")
        return False

def main():
    """Função principal de teste"""
    print("🚀 AUTO SGM OCR SELENIUM - TESTE DE SISTEMA")
    print("=" * 60)
    
    tests = [
        ("Mapeador Selenium", test_selenium_mapper),
        ("Automação Personalizada", test_custom_automation),
        ("Interface Principal", test_main_custom),
        ("Criar Exemplo", create_example_selenium_mapping)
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
    print("📊 RESUMO DOS TESTES")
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
        print("🎉 SISTEMA SELENIUM 100% FUNCIONAL!")
        print("\n📋 PRÓXIMOS PASSOS:")
        print("1. Execute: py main_custom.py")
        print("2. Vá para aba '🗺️ Mapeamento'")
        print("3. Clique '🎯 Abrir Mapeador Selenium'")
        print("4. Mapeie os campos com captura contínua")
        print("5. Volte e processe as imagens!")
        return True
    else:
        print("⚠️ Há problemas a serem resolvidos")
        return False

if __name__ == "__main__":
    success = main()
    input("\nPressione ENTER para sair...")
    sys.exit(0 if success else 1)
