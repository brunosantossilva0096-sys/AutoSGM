#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Módulo principal de automação SGM com OCR e mapeamento personalizado
Combina processamento de imagem com automação personalizada do SGM
"""

import os
import time
import logging
import sqlite3
from datetime import datetime
from typing import Dict, List, Optional, Tuple
import threading
from pathlib import Path

from ocr_processor import OCRProcessor
from sgm_custom_automation import SGMCutomAutomation
import pyautogui
import cv2
import numpy as np

class SGMOcrCustomAutomation:
    def __init__(self, field_mapping_file: str = "sgm_field_mapping.json"):
        """
        Inicializa o sistema de automação com OCR personalizado
        Args:
            field_mapping_file: Arquivo JSON com mapeamento de campos
        """
        self.field_mapping_file = field_mapping_file
        self.logger = logging.getLogger(__name__)
        
        # Inicializa componentes
        self.ocr_processor = OCRProcessor(use_easyocr=True)
        self.sgm_automator = SGMCutomAutomation(field_mapping_file)
        
        # Estado da automação
        self.is_running = False
        self.current_image_index = 0
        self.processed_images = []
        self.failed_images = []
        
        # Configurações
        self.delay_between_actions = 2.0
        self.delay_between_images = 3.0
        self.save_screenshots = True
        self.screenshot_dir = "screenshots"
        
        # Banco de dados
        self.db_path = "sgm_automation.db"
        self.init_database()
        
        # Cria diretórios necessários
        self.create_directories()
        
        self.logger.info("Sistema SGM OCR Custom Automation inicializado")
    
    def create_directories(self):
        """Cria diretórios necessários"""
        directories = [
            self.screenshot_dir,
            "logs",
            "reports",
            "processed_images"
        ]
        
        for directory in directories:
            Path(directory).mkdir(exist_ok=True)
    
    def init_database(self):
        """Inicializa banco de dados SQLite"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Tabela de processamentos
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS processamentos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    arquivo_imagem TEXT NOT NULL,
                    dados_extraidos TEXT,
                    status TEXT NOT NULL,
                    mensagem TEXT,
                    data_processamento TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    cpf TEXT,
                    nome TEXT,
                    campos_preenchidos TEXT
                )
            ''')
            
            # Tabela de mapeamento de campos
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS mapeamento_campos (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    nome_campo TEXT NOT NULL,
                    coordenada_x INTEGER NOT NULL,
                    coordenada_y INTEGER NOT NULL,
                    tipo_campo TEXT DEFAULT 'click',
                    testado BOOLEAN DEFAULT FALSE,
                    data_criacao TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            
            conn.commit()
            conn.close()
            
            self.logger.info("Banco de dados inicializado")
            
        except Exception as e:
            self.logger.error(f"Erro ao inicializar banco de dados: {e}")
    
    def save_to_database(self, image_path: str, data: Dict, status: str, message: str = "", filled_fields: List[str] = None):
        """Salva registro no banco de dados"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO processamentos 
                (arquivo_imagem, dados_extraidos, status, mensagem, cpf, nome, campos_preenchidos)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                os.path.basename(image_path),
                str(data),
                status,
                message,
                data.get('cpf', ''),
                data.get('nome', ''),
                ','.join(filled_fields) if filled_fields else ''
            ))
            
            conn.commit()
            conn.close()
            
        except Exception as e:
            self.logger.error(f"Erro ao salvar no banco de dados: {e}")
    
    def get_image_files(self, folder_path: str) -> List[str]:
        """
        Obtém lista de arquivos de imagem na pasta (otimizado)
        Args:
            folder_path: Caminho da pasta
        Returns:
            Lista de caminhos de imagens
        """
        try:
            image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff', '.tif']
            image_files = []
            
            folder = Path(folder_path)
            
            # Verifica se a pasta existe
            if not folder.exists():
                self.logger.error(f"Pasta não encontrada: {folder_path}")
                return []
            
            # Busca arquivos de forma otimizada
            for ext in image_extensions:
                # Usa glob para busca mais eficiente
                try:
                    image_files.extend(folder.glob(f"*{ext}"))
                    image_files.extend(folder.glob(f"*{ext.upper()}"))
                except Exception as e:
                    self.logger.warning(f"Erro ao buscar extensão {ext}: {e}")
            
            # Remove duplicados e ordena
            unique_files = list(set(image_files))
            unique_files.sort()
            
            # Filtra apenas arquivos válidos
            valid_files = []
            for file_path in unique_files:
                try:
                    # Verifica se é um arquivo e se tem tamanho razoável
                    if file_path.is_file() and file_path.stat().st_size > 0:
                        # Verifica se pode ser aberto como imagem (verificação rápida)
                        try:
                            with Image.open(file_path) as img:
                                # Verifica dimensões mínimas
                                if img.size[0] > 10 and img.size[1] > 10:
                                    valid_files.append(str(file_path))
                        except Exception:
                            # Pula arquivos que não são imagens válidas
                            continue
                except Exception:
                    # Pula arquivos com problemas de acesso
                    continue
            
            self.logger.info(f"Encontradas {len(valid_files)} imagens válidas em {folder_path}")
            return valid_files
            
        except Exception as e:
            self.logger.error(f"Erro ao listar imagens: {e}")
            return []
    
    def take_screenshot(self, name: str = None) -> str:
        """
        Tira captura de tela
        Args:
            name: Nome base para o arquivo
        Returns:
            Caminho da captura de tela
        """
        try:
            if not name:
                name = f"screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            
            screenshot_path = os.path.join(self.screenshot_dir, f"{name}.png")
            screenshot = pyautogui.screenshot()
            screenshot.save(screenshot_path)
            
            self.logger.info(f"Screenshot salvo: {screenshot_path}")
            return screenshot_path
            
        except Exception as e:
            self.logger.error(f"Erro ao tirar screenshot: {e}")
            return ""
    
    def validate_extracted_data(self, data: Dict[str, str]) -> Tuple[bool, str]:
        """
        Valida dados extraídos
        Args:
            data: Dados extraídos
        Returns:
            Tuple (válido, mensagem)
        """
        try:
            # Verifica se há algum campo mapeado nos dados
            mapeable_fields = self.get_mapeable_fields(data)
            
            if not mapeable_fields:
                return False, "Nenhum campo mapeado encontrado nos dados extraídos"
            
            # Verifica campos obrigatórios (se definidos)
            required_fields = self.get_required_fields()
            missing_fields = []
            
            for field in required_fields:
                if field not in data or not data[field]:
                    missing_fields.append(field)
            
            if missing_fields:
                return False, f"Campos obrigatórios ausentes: {', '.join(missing_fields)}"
            
            # Valida CPF se presente
            if 'cpf' in data:
                if not self.ocr_processor.validate_cpf(data['cpf']):
                    return False, "CPF inválido"
            
            return True, "Dados válidos"
            
        except Exception as e:
            self.logger.error(f"Erro na validação: {e}")
            return False, f"Erro na validação: {e}"
    
    def get_mapeable_fields(self, data: Dict[str, str]) -> List[str]:
        """
        Retorna campos que podem ser mapeados para o SGM
        Args:
            data: Dados extraídos
        Returns:
            Lista de campos mapeáveis
        """
        mapeable = []
        field_mapping = self.sgm_automator.field_mapping
        
        for field_name in field_mapping.keys():
            data_key = self.sgm_automator.get_data_key_for_field(field_name)
            if data_key in data and data[data_key]:
                mapeable.append(field_name)
        
        return mapeable
    
    def get_required_fields(self) -> List[str]:
        """
        Retorna campos obrigatórios baseados no mapeamento
        Returns:
            Lista de campos obrigatórios
        """
        # Por enquanto, retorna campos comuns
        # Pode ser configurável no futuro
        return ['nome', 'cpf']
    
    def process_single_image(self, image_path: str, manual_correction: bool = False) -> Dict:
        """
        Processa uma única imagem
        Args:
            image_path: Caminho da imagem
            manual_correction: Se True, permite correção manual
        Returns:
            Resultado do processamento
        """
        result = {
            'image_path': image_path,
            'status': 'processing',
            'data': {},
            'message': '',
            'screenshot': '',
            'filled_fields': []
        }
        
        try:
            self.logger.info(f"Processando imagem: {os.path.basename(image_path)}")
            
            # Extrai dados com OCR
            extracted_data = self.ocr_processor.process_image(image_path)
            
            if not extracted_data or 'error' in extracted_data:
                result['status'] = 'error'
                result['message'] = extracted_data.get('error', 'Erro na extração OCR')
                return result
            
            # Valida dados
            is_valid, validation_message = self.validate_extracted_data(extracted_data)
            
            if not is_valid:
                result['status'] = 'validation_error'
                result['message'] = validation_message
                result['data'] = extracted_data
                return result
            
            # Se permitido correção manual, mostra dados para confirmação
            if manual_correction:
                # TODO: Implementar interface de correção manual
                pass
            
            result['data'] = extracted_data
            result['status'] = 'extracted'
            result['filled_fields'] = self.get_mapeable_fields(extracted_data)
            
            self.logger.info(f"Dados extraídos com sucesso: {os.path.basename(image_path)}")
            return result
            
        except Exception as e:
            self.logger.error(f"Erro ao processar imagem {image_path}: {e}")
            result['status'] = 'error'
            result['message'] = str(e)
            return result
    
    def register_in_sgm(self, data: Dict[str, str]) -> Tuple[bool, str, List[str]]:
        """
        Registra dados no SGM usando mapeamento personalizado
        Args:
            data: Dados a serem registrados
        Returns:
            Tuple (sucesso, mensagem, campos_preenchidos)
        """
        try:
            self.logger.info("Iniciando registro no SGM")
            
            # Tira screenshot antes
            if self.save_screenshots:
                self.take_screenshot("antes_cadastro")
            
            # Verifica se há campos mapeados
            if not self.sgm_automator.field_mapping:
                return False, "Nenhum campo mapeado encontrado!", []
            
            # Conecta ao SGM
            if not self.sgm_automator.connect_to_sgm():
                return False, "Não foi possível conectar ao SGM", []
            
            # Navega até tela de cadastro
            if not self.sgm_automator.navigate_to_registration():
                return False, "Não foi possível navegar para tela de cadastro", []
            
            # Preenche formulário
            if not self.sgm_automator.fill_registration_form(data):
                return False, "Erro ao preencher formulário", []
            
            # Obtém campos preenchidos
            filled_fields = self.get_mapeable_fields(data)
            
            # Salva cadastro
            if not self.sgm_automator.save_registration():
                return False, "Erro ao salvar cadastro", filled_fields
            
            # Tira screenshot depois
            if self.save_screenshots:
                self.take_screenshot("apos_cadastro")
            
            # Limpa formulário para próximo
            self.sgm_automator.clear_form()
            
            self.logger.info("Cadastro realizado com sucesso no SGM")
            return True, "Cadastro realizado com sucesso", filled_fields
            
        except Exception as e:
            self.logger.error(f"Erro no registro SGM: {e}")
            if self.save_screenshots:
                self.take_screenshot("erro_cadastro")
            return False, f"Erro no registro: {e}", []
    
    def process_image_folder(self, folder_path: str, manual_correction: bool = False) -> Dict:
        """
        Processa todas as imagens de uma pasta
        Args:
            folder_path: Caminho da pasta com imagens
            manual_correction: Se True, permite correção manual
        Returns:
            Estatísticas do processamento
        """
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
            # Verifica se há mapeamento de campos
            if not self.sgm_automator.field_mapping:
                self.logger.error("Nenhum campo mapeado encontrado! Use o field_mapper.py primeiro.")
                stats['error'] = "Nenhum campo mapeado"
                return stats
            
            # Obtém lista de imagens
            image_files = self.get_image_files(folder_path)
            stats['total_images'] = len(image_files)
            
            if not image_files:
                self.logger.warning(f"Nenhuma imagem encontrada em: {folder_path}")
                return stats
            
            self.is_running = True
            
            # Processa cada imagem
            for i, image_path in enumerate(image_files):
                if not self.is_running:
                    self.logger.info("Processamento interrompido pelo usuário")
                    break
                
                self.current_image_index = i
                self.logger.info(f"Processando imagem {i+1}/{len(image_files)}")
                
                # Processa imagem
                result = self.process_single_image(image_path, manual_correction)
                
                if result['status'] == 'extracted':
                    stats['processed_success'] += 1
                    
                    # Registra no SGM
                    sgm_success, sgm_message, filled_fields = self.register_in_sgm(result['data'])
                    
                    if sgm_success:
                        stats['sgm_success'] += 1
                        result['sgm_status'] = 'success'
                        result['sgm_message'] = sgm_message
                    else:
                        stats['sgm_error'] += 1
                        result['sgm_status'] = 'error'
                        result['sgm_message'] = sgm_message
                    
                    # Salva no banco
                    self.save_to_database(
                        image_path, 
                        result['data'], 
                        'success' if sgm_success else 'sgm_error',
                        sgm_message,
                        filled_fields
                    )
                    
                else:
                    stats['processed_error'] += 1
                    result['sgm_status'] = 'skipped'
                    result['filled_fields'] = []
                    
                    # Salva erro no banco
                    self.save_to_database(
                        image_path,
                        result.get('data', {}),
                        result['status'],
                        result.get('message', ''),
                        []
                    )
                
                stats['details'].append(result)
                
                # Delay entre imagens
                if i < len(image_files) - 1:
                    time.sleep(self.delay_between_images)
            
        except Exception as e:
            self.logger.error(f"Erro no processamento da pasta: {e}")
        
        finally:
            self.is_running = False
            stats['end_time'] = datetime.now()
            stats['duration'] = stats['end_time'] - stats['start_time']
            
            # Gera relatório
            self.generate_report(stats)
        
        return stats
    
    def generate_report(self, stats: Dict):
        """
        Gera relatório do processamento
        Args:
            stats: Estatísticas do processamento
        """
        try:
            report_path = f"reports/relatorio_{datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"
            
            with open(report_path, 'w', encoding='utf-8') as f:
                f.write("=== RELATÓRIO DE PROCESSAMENTO SGM OCR CUSTOM ===\n\n")
                f.write(f"Período: {stats['start_time']} - {stats['end_time']}\n")
                f.write(f"Duração: {stats['duration']}\n\n")
                
                f.write("=== ESTATÍSTICAS ===\n")
                f.write(f"Total de imagens: {stats['total_images']}\n")
                f.write(f"Processadas com sucesso: {stats['processed_success']}\n")
                f.write(f"Erros no processamento: {stats['processed_error']}\n")
                f.write(f"Cadastros no SGM: {stats['sgm_success']}\n")
                f.write(f"Erros no SGM: {stats['sgm_error']}\n\n")
                
                f.write("=== CAMPOS MAPEADOS ===\n")
                for field_name in self.sgm_automator.get_field_list():
                    field_info = self.sgm_automator.get_field_info(field_name)
                    f.write(f"{field_name}: ({field_info['x']}, {field_info['y']})\n")
                f.write("\n")
                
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
                    if detail.get('filled_fields'):
                        f.write(f"Campos preenchidos: {', '.join(detail['filled_fields'])}\n")
                    if detail.get('data'):
                        f.write(f"Dados: {detail['data']}\n")
                    f.write("-" * 50)
            
            self.logger.info(f"Relatório gerado: {report_path}")
            
        except Exception as e:
            self.logger.error(f"Erro ao gerar relatório: {e}")
    
    def stop_processing(self):
        """Para o processamento"""
        self.is_running = False
        self.logger.info("Processamento interrompido")
    
    def get_processing_status(self) -> Dict:
        """
        Retorna status atual do processamento
        Returns:
            Dicionário com status atual
        """
        return {
            'is_running': self.is_running,
            'current_image_index': self.current_image_index,
            'processed_images': len(self.processed_images),
            'failed_images': len(self.failed_images),
            'mapped_fields': len(self.sgm_automator.field_mapping)
        }
    
    def test_field_mapping(self) -> Dict[str, bool]:
        """
        Testa todos os campos mapeados
        Returns:
            Dicionário com resultados dos testes
        """
        return self.sgm_automator.test_field_mapping()
