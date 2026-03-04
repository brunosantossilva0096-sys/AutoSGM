#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Módulo de automação SGM personalizado
Utiliza mapeamento de campos personalizado para preenchimento preciso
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

class SGMCutomAutomation:
    def __init__(self, field_mapping_file: str = "sgm_field_mapping.json"):
        """
        Inicializa a automação SGM personalizada
        Args:
            field_mapping_file: Arquivo JSON com mapeamento de campos
        """
        self.field_mapping_file = field_mapping_file
        self.app = None
        self.field_mapping = {}
        self.is_running = False
        
        # Configurações do pyautogui
        pyautogui.PAUSE = 0.5
        pyautogui.FAILSAFE = True
        
        # Carrega mapeamento de campos
        self.load_field_mapping()
        
        logging.info("Módulo SGM Custom Automation inicializado")
        
    def load_field_mapping(self):
        """Carrega mapeamento de campos do arquivo JSON"""
        try:
            # Tenta carregar mapeamento Selenium primeiro
            selenium_file = "sgm_field_mapping_selenium.json"
            standard_file = "sgm_field_mapping.json"
            
            mapping_file = ""
            if os.path.exists(selenium_file):
                mapping_file = selenium_file
            elif os.path.exists(standard_file):
                mapping_file = standard_file
            
            if mapping_file:
                with open(mapping_file, 'r', encoding='utf-8') as f:
                    self.field_mapping = json.load(f)
                logging.info(f"Mapeamento de campos carregado: {len(self.field_mapping)} campos ({mapping_file})")
            else:
                logging.warning(f"Nenhum arquivo de mapeamento encontrado")
                
        except Exception as e:
            logging.error(f"Erro ao carregar mapeamento: {e}")
    
    def save_field_mapping(self):
        """Salva mapeamento de campos no arquivo JSON"""
        try:
            with open(self.field_mapping_file, 'w', encoding='utf-8') as f:
                json.dump(self.field_mapping, f, indent=2, ensure_ascii=False)
            logging.info("Mapeamento de campos salvo")
            
        except Exception as e:
            logging.error(f"Erro ao salvar mapeamento: {e}")
    
    def connect_to_sgm(self, window_title: str = "SGM - Sistema de Gestão Municipal") -> bool:
        """
        Conecta à aplicação SGM
        Args:
            window_title: Título da janela do SGM
        Returns:
            bool: True se conectado com sucesso
        """
        try:
            # Tenta conectar por título de janela
            self.app = Application(backend="uia").connect(title=window_title, timeout=10)
            logging.info(f"Conectado ao SGM: {window_title}")
            return True
            
        except Exception as e:
            logging.error(f"Erro ao conectar ao SGM: {e}")
            return False
    
    def start_sgm(self, sgm_path: str = "C:\\SGM\\sgm.exe") -> bool:
        """
        Inicia a aplicação SGM
        Args:
            sgm_path: Caminho do executável do SGM
        Returns:
            bool: True se iniciado com sucesso
        """
        try:
            self.app = Application(backend="uia").start(sgm_path)
            time.sleep(3)  # Aguarda a aplicação iniciar
            logging.info(f"SGM iniciado: {sgm_path}")
            return True
        except Exception as e:
            logging.error(f"Erro ao iniciar SGM: {e}")
            return False
    
    def navigate_to_registration(self) -> bool:
        """
        Navega até a tela de cadastro no SGM
        Returns:
            bool: True se navegou com sucesso
        """
        try:
            if not self.app:
                raise Exception("Aplicação SGM não conectada")
            
            main_window = self.app.window(title_re=".*SGM.*")
            main_window.set_focus()
            
            # Tenta atalho de teclado Ctrl+N (novo cadastro)
            pyautogui.hotkey('ctrl', 'n')
            time.sleep(2)
            
            logging.info("Navegado até a tela de cadastro")
            return True
            
        except Exception as e:
            logging.error(f"Erro ao navegar para cadastro: {e}")
            return False
    
    def fill_field_by_coordinates(self, field_name: str, value: str) -> bool:
        """
        Preenche campo usando coordenadas
        Args:
            field_name: Nome do campo
            value: Valor a ser preenchido
        Returns:
            bool: True se preenchido com sucesso
        """
        try:
            if field_name not in self.field_mapping:
                logging.warning(f"Campo não mapeado: {field_name}")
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
            
            logging.info(f"Campo '{field_name}' preenchido: {value}")
            return True
            
        except Exception as e:
            logging.error(f"Erro ao preencher campo '{field_name}': {e}")
            return False
    
    def fill_registration_form(self, data: Dict[str, str]) -> bool:
        """
        Preenche o formulário de cadastro com os dados
        Args:
            data: Dicionário com os dados a serem cadastrados
        Returns:
            bool: True se preenchido com sucesso
        """
        try:
            if not self.field_mapping:
                logging.error("Nenhum campo mapeado encontrado!")
                return False
            
            filled_fields = 0
            total_fields = 0
            
            # Preenche apenas os campos mapeados
            for field_name, field_data in self.field_mapping.items():
                total_fields += 1
                
                # Verifica se temos dados para este campo
                data_key = self.get_data_key_for_field(field_name)
                if data_key in data and data[data_key]:
                    if self.fill_field_by_coordinates(field_name, data[data_key]):
                        filled_fields += 1
                else:
                    logging.warning(f"Sem dados para o campo: {field_name}")
            
            success_rate = filled_fields / total_fields if total_fields > 0 else 0
            logging.info(f"Formulário preenchido: {filled_fields}/{total_fields} campos ({success_rate:.1%})")
            
            return success_rate > 0.5  # Considera sucesso se preencheu mais de 50%
            
        except Exception as e:
            logging.error(f"Erro ao preencher formulário: {e}")
            return False
    
    def get_data_key_for_field(self, field_name: str) -> str:
        """
        Mapeia nome do campo para chave dos dados
        Args:
            field_name: Nome do campo mapeado
        Returns:
            Chave correspondente nos dados
        """
        # Mapeamento direto
        mapping = {
            'nome': 'nome',
            'cpf': 'cpf',
            'rg': 'rg',
            'data_nascimento': 'data_nascimento',
            'data': 'data_nascimento',
            'nascimento': 'data_nascimento',
            'endereco': 'endereco',
            'endereço': 'endereco',
            'telefone': 'telefone',
            'fone': 'telefone',
            'email': 'email',
            'e_mail': 'email',
            'matricula': 'matricula',
            'matrícula': 'matricula',
            'cep': 'cep'
        }
        
        # Tenta mapeamento exato
        if field_name.lower() in mapping:
            return mapping[field_name.lower()]
        
        # Tenta encontrar por partes
        for key, value in mapping.items():
            if key in field_name.lower() or field_name.lower() in key:
                return value
        
        # Retorna o próprio nome se não encontrar mapeamento
        return field_name.lower()
    
    def save_registration(self) -> bool:
        """
        Salva o cadastro atual
        Returns:
            bool: True se salvo com sucesso
        """
        try:
            # Tenta atalho de teclado Ctrl+S
            pyautogui.hotkey('ctrl', 's')
            time.sleep(2)
            
            # Verifica se há mensagem de confirmação
            # (Implementar conforme necessário para o SGM específico)
            
            logging.info("Cadastro salvo com sucesso")
            return True
            
        except Exception as e:
            logging.error(f"Erro ao salvar cadastro: {e}")
            return False
    
    def clear_form(self) -> bool:
        """
        Limpa o formulário para próximo cadastro
        Returns:
            bool: True se limpo com sucesso
        """
        try:
            # Tenta atalho de teclado Ctrl+N (novo)
            pyautogui.hotkey('ctrl', 'n')
            time.sleep(2)
            
            logging.info("Formulário limpo para novo cadastro")
            return True
            
        except Exception as e:
            logging.error(f"Erro ao limpar formulário: {e}")
            return False
    
    def test_field_mapping(self) -> Dict[str, bool]:
        """
        Testa todos os campos mapeados
        Returns:
            Dicionário com resultados dos testes
        """
        results = {}
        
        for field_name, field_data in self.field_mapping.items():
            try:
                x, y = field_data['x'], field_data['y']
                
                # Move o mouse para o campo
                pyautogui.moveTo(x, y, duration=0.5)
                time.sleep(0.2)
                
                # Simula clique
                pyautogui.click()
                time.sleep(0.5)
                
                results[field_name] = True
                logging.info(f"Campo '{field_name}' testado com sucesso")
                
            except Exception as e:
                results[field_name] = False
                logging.error(f"Erro ao testar campo '{field_name}': {e}")
        
        return results
    
    def add_field(self, field_name: str, x: int, y: int, field_type: str = "click") -> bool:
        """
        Adiciona um novo campo ao mapeamento
        Args:
            field_name: Nome do campo
            x: Coordenada X
            y: Coordenada Y
            field_type: Tipo do campo (click, type, etc.)
        Returns:
            bool: True se adicionado com sucesso
        """
        try:
            self.field_mapping[field_name] = {
                'x': x,
                'y': y,
                'type': field_type,
                'tested': False,
                'created_at': datetime.now().isoformat()
            }
            
            self.save_field_mapping()
            logging.info(f"Campo '{field_name}' adicionado: ({x}, {y})")
            return True
            
        except Exception as e:
            logging.error(f"Erro ao adicionar campo: {e}")
            return False
    
    def remove_field(self, field_name: str) -> bool:
        """
        Remove um campo do mapeamento
        Args:
            field_name: Nome do campo a ser removido
        Returns:
            bool: True se removido com sucesso
        """
        try:
            if field_name in self.field_mapping:
                del self.field_mapping[field_name]
                self.save_field_mapping()
                logging.info(f"Campo '{field_name}' removido")
                return True
            else:
                logging.warning(f"Campo '{field_name}' não encontrado")
                return False
                
        except Exception as e:
            logging.error(f"Erro ao remover campo: {e}")
            return False
    
    def get_field_list(self) -> List[str]:
        """
        Retorna lista de campos mapeados
        Returns:
            Lista com nomes dos campos
        """
        return list(self.field_mapping.keys())
    
    def get_field_info(self, field_name: str) -> Optional[Dict]:
        """
        Retorna informações de um campo específico
        Args:
            field_name: Nome do campo
        Returns:
            Dicionário com informações do campo
        """
        return self.field_mapping.get(field_name)
    
    def validate_field_mapping(self) -> Tuple[bool, List[str]]:
        """
        Valida o mapeamento de campos
        Returns:
            Tuple (válido, lista de erros)
        """
        errors = []
        
        if not self.field_mapping:
            errors.append("Nenhum campo mapeado")
            return False, errors
        
        for field_name, field_data in self.field_mapping.items():
            # Verifica coordenadas
            if 'x' not in field_data or 'y' not in field_data:
                errors.append(f"Campo '{field_name}' sem coordenadas")
            
            # Verifica tipo
            if 'type' not in field_data:
                errors.append(f"Campo '{field_name}' sem tipo definido")
        
        return len(errors) == 0, errors
    
    def take_screenshot(self, filename: str = None) -> str:
        """
        Tira screenshot da tela atual
        Args:
            filename: Nome do arquivo (opcional)
        Returns:
            Caminho do screenshot
        """
        try:
            if not filename:
                filename = f"sgm_screenshot_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            
            screenshot = pyautogui.screenshot()
            screenshot.save(filename)
            
            logging.info(f"Screenshot salvo: {filename}")
            return filename
            
        except Exception as e:
            logging.error(f"Erro ao tirar screenshot: {e}")
            return ""
    
    def stop(self):
        """Para a automação"""
        self.is_running = False
        logging.info("Automação SGM personalizada parada")
