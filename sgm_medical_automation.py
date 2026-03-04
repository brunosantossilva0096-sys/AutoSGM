#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Automação SGM especializada para dados médicos
Integra com o processador OCR médico para cadastro automático
"""

import pyautogui
import pywinauto
from pywinauto.application import Application
import time
import logging
import json
import os
from typing import Dict, List, Optional, Tuple
from datetime import datetime
from medical_ocr_processor import MedicalOCRProcessor

class SGMMedicalAutomation:
    def __init__(self, field_mapping_file: str = "sgm_medical_mapping.json"):
        """
        Inicializa automação SGM médica
        Args:
            field_mapping_file: Arquivo JSON com mapeamento de campos médicos
        """
        self.field_mapping_file = field_mapping_file
        self.logger = logging.getLogger(__name__)
        
        # Inicializa componentes
        self.medical_ocr = MedicalOCRProcessor(use_easyocr=True)
        self.app = None
        self.field_mapping = {}
        
        # Mapeamento padrão para campos médicos
        self.default_medical_fields = {
            'nome_paciente': {'x': 400, 'y': 200, 'type': 'click'},
            'data_nascimento': {'x': 400, 'y': 250, 'type': 'click'},
            'data_atendimento': {'x': 400, 'y': 300, 'type': 'click'},
            'ultrassom': {'x': 400, 'y': 350, 'type': 'click'},
        }
        
        # Configurações do pyautogui
        pyautogui.PAUSE = 0.5
        pyautogui.FAILSAFE = True
        
        # Carrega mapeamento
        self.load_medical_field_mapping()
        
        self.logger.info("Automação SGM Médica inicializada")
    
    def load_medical_field_mapping(self):
        """Carrega mapeamento de campos médicos"""
        try:
            if os.path.exists(self.field_mapping_file):
                with open(self.field_mapping_file, 'r', encoding='utf-8') as f:
                    self.field_mapping = json.load(f)
                self.logger.info(f"Mapeamento médico carregado: {len(self.field_mapping)} campos")
            else:
                # Usa mapeamento padrão
                self.field_mapping = self.default_medical_fields.copy()
                self.save_medical_field_mapping()
                self.logger.info("Usando mapeamento médico padrão")
                
        except Exception as e:
            self.logger.error(f"Erro ao carregar mapeamento médico: {e}")
            self.field_mapping = self.default_medical_fields.copy()
    
    def save_medical_field_mapping(self):
        """Salva mapeamento de campos médicos"""
        try:
            with open(self.field_mapping_file, 'w', encoding='utf-8') as f:
                json.dump(self.field_mapping, f, indent=2, ensure_ascii=False)
            self.logger.info("Mapeamento médico salvo")
        except Exception as e:
            self.logger.error(f"Erro ao salvar mapeamento médico: {e}")
    
    def connect_to_sgm(self, window_title: str = "SGM - Sistema de Gestão Municipal") -> bool:
        """Conecta ao SGM"""
        try:
            self.app = Application(backend="uia").connect(title=window_title, timeout=10)
            self.logger.info(f"Conectado ao SGM: {window_title}")
            return True
        except Exception as e:
            self.logger.error(f"Erro ao conectar ao SGM: {e}")
            return False
    
    def start_sgm(self, sgm_path: str = "C:\\SGM\\sgm.exe") -> bool:
        """Inicia o SGM"""
        try:
            self.app = Application(backend="uia").start(sgm_path)
            time.sleep(3)
            self.logger.info(f"SGM iniciado: {sgm_path}")
            return True
        except Exception as e:
            self.logger.error(f"Erro ao iniciar SGM: {e}")
            return False
    
    def navigate_to_medical_registration(self) -> bool:
        """Navega até tela de cadastro médico"""
        try:
            if not self.app:
                raise Exception("Aplicação SGM não conectada")
            
            main_window = self.app.window(title_re=".*SGM.*")
            main_window.set_focus()
            
            # Tenta atalhos para cadastro médico
            pyautogui.hotkey('ctrl', 'n')  # Novo cadastro
            time.sleep(2)
            
            # Poderia adicionar navegação específica para módulo médico
            # Ex: menu -> Cadastros -> Pacientes
            
            self.logger.info("Navegado até tela de cadastro médico")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro na navegação médica: {e}")
            return False
    
    def fill_medical_field(self, field_name: str, value: str) -> bool:
        """Preenche campo médico específico"""
        try:
            if field_name not in self.field_mapping:
                self.logger.warning(f"Campo médico não mapeado: {field_name}")
                return False
            
            field_data = self.field_mapping[field_name]
            x, y = field_data['x'], field_data['y']
            
            # Move o mouse para o campo
            pyautogui.moveTo(x, y, duration=0.5)
            time.sleep(0.2)
            
            # Clica no campo
            pyautogui.click()
            time.sleep(0.3)
            
            # Limpa o campo
            pyautogui.hotkey('ctrl', 'a')
            time.sleep(0.2)
            
            # Digita o valor
            pyautogui.typewrite(str(value))
            time.sleep(0.3)
            
            self.logger.info(f"Campo médico '{field_name}' preenchido: {value}")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao preencher campo médico '{field_name}': {e}")
            return False
    
    def fill_medical_form(self, medical_data: Dict[str, str]) -> bool:
        """Preenche formulário médico completo"""
        try:
            if not self.field_mapping:
                self.logger.error("Nenhum campo médico mapeado!")
                return False
            
            filled_fields = 0
            total_fields = 0
            
            # Mapeamento de campos médicos para dados
            field_mapping = {
                'nome_paciente': medical_data.get('nome_paciente', ''),
                'data_nascimento': medical_data.get('data_nascimento', ''),
                'data_atendimento': medical_data.get('data_atendimento', ''),
                'ultrassom': medical_data.get('ultrassom', ''),
            }
            
            # Preenche cada campo mapeado
            for field_name, field_data in self.field_mapping.items():
                total_fields += 1
                
                if field_name in field_mapping and field_mapping[field_name]:
                    if self.fill_medical_field(field_name, field_mapping[field_name]):
                        filled_fields += 1
                else:
                    self.logger.warning(f"Sem dados para o campo médico: {field_name}")
            
            success_rate = filled_fields / total_fields if total_fields > 0 else 0
            self.logger.info(f"Formulário médico preenchido: {filled_fields}/{total_fields} campos ({success_rate:.1%})")
            
            return success_rate > 0.5
            
        except Exception as e:
            self.logger.error(f"Erro ao preencher formulário médico: {e}")
            return False
    
    def save_medical_registration(self) -> bool:
        """Salva cadastro médico"""
        try:
            # Salva cadastro
            pyautogui.hotkey('ctrl', 's')
            time.sleep(2)
            
            # Verifica se há confirmação (pode variar conforme SGM)
            # Aqui poderia adicionar lógica para clicar em botões de confirmação
            
            self.logger.info("Cadastro médico salvo com sucesso")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao salvar cadastro médico: {e}")
            return False
    
    def clear_medical_form(self) -> bool:
        """Limpa formulário para próximo cadastro"""
        try:
            pyautogui.hotkey('ctrl', 'n')  # Novo
            time.sleep(2)
            
            self.logger.info("Formulário médico limpo para novo cadastro")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao limpar formulário médico: {e}")
            return False
    
    def process_medical_image(self, image_path: str) -> Dict[str, str]:
        """Processa imagem médica completa"""
        result = {
            'image_path': image_path,
            'status': 'processing',
            'medical_data': {},
            'sgm_status': 'pending',
            'message': '',
            'timestamp': datetime.now().isoformat()
        }
        
        try:
            self.logger.info(f"Processando imagem médica: {os.path.basename(image_path)}")
            
            # Extrai dados com OCR médico
            medical_data = self.medical_ocr.extract_medical_data(image_path)
            
            if not medical_data or 'erro' in medical_data:
                result['status'] = 'ocr_error'
                result['message'] = 'Erro na extração OCR médico'
                return result
            
            # Valida dados médicos
            required_fields = ['nome_paciente', 'data_nascimento']
            missing_fields = [field for field in required_fields if not medical_data.get(field)]
            
            if missing_fields:
                result['status'] = 'validation_error'
                result['message'] = f'Campos obrigatórios ausentes: {", ".join(missing_fields)}'
                result['medical_data'] = medical_data
                return result
            
            result['medical_data'] = medical_data
            result['status'] = 'extracted'
            
            self.logger.info(f"Dados médicos extraídos: {os.path.basename(image_path)}")
            return result
            
        except Exception as e:
            self.logger.error(f"Erro ao processar imagem médica {image_path}: {e}")
            result['status'] = 'error'
            result['message'] = str(e)
            return result
    
    def register_medical_data_in_sgm(self, medical_data: Dict[str, str]) -> Tuple[bool, str]:
        """Registra dados médicos no SGM"""
        try:
            self.logger.info("Iniciando registro médico no SGM")
            
            # Conecta ao SGM
            if not self.connect_to_sgm():
                return False, "Não foi possível conectar ao SGM"
            
            # Navega até tela médica
            if not self.navigate_to_medical_registration():
                return False, "Não foi possível navegar para tela médica"
            
            # Preenche formulário
            if not self.fill_medical_form(medical_data):
                return False, "Erro ao preencher formulário médico"
            
            # Salva cadastro
            if not self.save_medical_registration():
                return False, "Erro ao salvar cadastro médico"
            
            # Limpa formulário
            self.clear_medical_form()
            
            self.logger.info("Cadastro médico realizado com sucesso no SGM")
            return True, "Cadastro médico realizado com sucesso"
            
        except Exception as e:
            self.logger.error(f"Erro no registro médico SGM: {e}")
            return False, f"Erro no registro: {e}"
    
    def process_medical_image_folder(self, folder_path: str) -> Dict:
        """Processa pasta de imagens médicas"""
        stats = {
            'total_images': 0,
            'processed_success': 0,
            'processed_error': 0,
            'sgm_success': 0,
            'sgm_error': 0,
            'start_time': datetime.now(),
            'end_time': None,
            'details': []
        }
        
        try:
            # Obtém imagens
            image_files = self.medical_ocr.get_image_files(folder_path)
            stats['total_images'] = len(image_files)
            
            if not image_files:
                self.logger.warning(f"Nenhuma imagem médica encontrada em: {folder_path}")
                return stats
            
            # Processa cada imagem
            for i, image_path in enumerate(image_files):
                self.logger.info(f"Processando imagem médica {i+1}/{len(image_files)}")
                
                # Processa imagem
                result = self.process_medical_image(image_path)
                
                if result['status'] == 'extracted':
                    stats['processed_success'] += 1
                    
                    # Registra no SGM
                    sgm_success, sgm_message = self.register_medical_data_in_sgm(result['medical_data'])
                    
                    if sgm_success:
                        stats['sgm_success'] += 1
                        result['sgm_status'] = 'success'
                        result['sgm_message'] = sgm_message
                    else:
                        stats['sgm_error'] += 1
                        result['sgm_status'] = 'error'
                        result['sgm_message'] = sgm_message
                    
                else:
                    stats['processed_error'] += 1
                    result['sgm_status'] = 'skipped'
                
                stats['details'].append(result)
                
                # Delay entre imagens
                if i < len(image_files) - 1:
                    time.sleep(3)
            
        except Exception as e:
            self.logger.error(f"Erro no processamento médico: {e}")
        
        finally:
            stats['end_time'] = datetime.now()
            stats['duration'] = stats['end_time'] - stats['start_time']
            
            # Gera relatório
            self.generate_medical_report(stats)
        
        return stats
    
    def generate_medical_report(self, stats: Dict):
        """Gera relatório médico"""
        try:
            report_path = f"reports/medical_report_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write("=== RELATÓRIO DE PROCESSAMENTO MÉDICO SGM ===\n\n")
                f.write(f"Período: {stats['start_time']} - {stats['end_time']}\n")
                f.write(f"Duração: {stats['duration']}\n\n")
                
                f.write("=== ESTATÍSTICAS ===\n")
                f.write(f"Total de imagens: {stats['total_images']}\n")
                f.write(f"Processadas com sucesso: {stats['processed_success']}\n")
                f.write(f"Erros no processamento: {stats['processed_error']}\n")
                f.write(f"Cadastros no SGM: {stats['sgm_success']}\n")
                f.write(f"Erros no SGM: {stats['sgm_error']}\n\n")
                
                f.write("=== DETALHES ===\n")
                for detail in stats['details']:
                    f.write(f"\nArquivo: {detail['image_path']}\n")
                    f.write(f"Status: {detail['status']}\n")
                    if detail.get('message'):
                        f.write(f"Mensagem: {detail['message']}\n")
                    if detail.get('sgm_status'):
                        f.write(f"Status SGM: {detail['sgm_status']}\n")
                    if detail.get('sgm_message'):
                        f.write(f"Mensagem SGM: {detail['sgm_message']}\n")
                    if detail.get('medical_data'):
                        f.write(f"Dados: {detail['medical_data']}\n")
                    f.write("-" * 50)
            
            self.logger.info(f"Relatório médico gerado: {report_path}")
            
        except Exception as e:
            self.logger.error(f"Erro ao gerar relatório médico: {e}")
    
    def test_medical_fields(self) -> Dict[str, bool]:
        """Testa campos médicos mapeados"""
        results = {}
        
        for field_name, field_data in self.field_mapping.items():
            try:
                x, y = field_data['x'], field_data['y']
                
                # Move o mouse
                pyautogui.moveTo(x, y, duration=0.5)
                time.sleep(0.2)
                
                # Simula clique
                pyautogui.click()
                time.sleep(0.5)
                
                results[field_name] = True
                self.logger.info(f"Campo médico '{field_name}' testado com sucesso")
                
            except Exception as e:
                results[field_name] = False
                self.logger.error(f"Erro ao testar campo médico '{field_name}': {e}")
        
        return results
    
    def add_medical_field(self, field_name: str, x: int, y: int) -> bool:
        """Adiciona novo campo médico"""
        try:
            self.field_mapping[field_name] = {
                'x': x,
                'y': y,
                'type': 'click',
                'created_at': datetime.now().isoformat()
            }
            
            self.save_medical_field_mapping()
            self.logger.info(f"Campo médico '{field_name}' adicionado: ({x}, {y})")
            return True
            
        except Exception as e:
            self.logger.error(f"Erro ao adicionar campo médico: {e}")
            return False
    
    def get_medical_fields(self) -> List[str]:
        """Retorna lista de campos médicos"""
        return list(self.field_mapping.keys())
    
    def create_medical_mapping_example(self):
        """Cria exemplo de mapeamento médico"""
        example_mapping = {
            'nome_paciente': {
                'x': 400,
                'y': 200,
                'type': 'click',
                'description': 'Campo para nome completo do paciente'
            },
            'data_nascimento': {
                'x': 400,
                'y': 250,
                'type': 'click',
                'description': 'Campo para data de nascimento'
            },
            'data_atendimento': {
                'x': 400,
                'y': 300,
                'type': 'click',
                'description': 'Campo para data do atendimento'
            },
            'ultrassom': {
                'x': 400,
                'y': 350,
                'type': 'click',
                'description': 'Campo para nome do profissional de ultrassom'
            }
        }
        
        try:
            with open('sgm_medical_mapping_example.json', 'w', encoding='utf-8') as f:
                json.dump(example_mapping, f, indent=2, ensure_ascii=False)
            self.logger.info("Exemplo de mapeamento médico criado")
        except Exception as e:
            self.logger.error(f"Erro ao criar exemplo: {e}")

# Função de teste
def test_medical_automation():
    """Testa automação médica"""
    automation = SGMMedicalAutomation()
    
    # Cria exemplo de mapeamento
    automation.create_medical_mapping_example()
    
    # Testa com imagem (substitua pelo caminho real)
    test_image = "exemplo_medico.jpg"
    
    if os.path.exists(test_image):
        print("🏥 Testando automação médica...")
        
        # Processa imagem
        result = automation.process_medical_image(test_image)
        print(f"Status: {result['status']}")
        print(f"Dados: {result.get('medical_data', {})}")
        
        # Testa campos
        print("\n🧪 Testando campos médicos...")
        test_results = automation.test_medical_fields()
        for field, success in test_results.items():
            status = "✅" if success else "❌"
            print(f"{status} {field}")
    else:
        print(f"❌ Imagem de teste não encontrada: {test_image}")

if __name__ == "__main__":
    import os
    test_medical_automation()
