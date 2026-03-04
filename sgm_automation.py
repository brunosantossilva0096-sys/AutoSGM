#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Módulo principal de automação do SGM
Responsável pela interação com o sistema SGM
"""

import pyautogui
import pywinauto
from pywinauto.application import Application
import time
import logging
import pandas as pd
from datetime import datetime
import re

class SGMAutomator:
    def __init__(self):
        self.app = None
        self.is_running = False
        self.processed_count = 0
        self.error_count = 0
        
        # Configurações do pyautogui
        pyautogui.PAUSE = 0.5
        pyautogui.FAILSAFE = True
        
        logging.info("Módulo SGM Automator inicializado")
        
    def connect_to_sgm(self, window_title="SGM - Sistema de Gestão Municipal"):
        """
        Conecta à aplicação SGM
        Args:
            window_title: Título da janela do SGM
        Returns:
            bool: True se conectado com sucesso, False caso contrário
        """
        try:
            # Tenta conectar por título de janela
            self.app = Application(backend="uia").connect(title=window_title, timeout=10)
            logging.info(f"Conectado ao SGM: {window_title}")
            return True
            
        except Exception as e:
            logging.error(f"Erro ao conectar ao SGM: {e}")
            # Tenta encontrar por processo
            try:
                self.app = Application(backend="uia").connect(path="sgm.exe", timeout=10)
                logging.info("Conectado ao SGM pelo processo")
                return True
            except Exception as e2:
                logging.error(f"Erro ao conectar ao SGM por processo: {e2}")
                return False
    
    def start_sgm(self, sgm_path="C:\\SGM\\sgm.exe"):
        """
        Inicia a aplicação SGM
        Args:
            sgm_path: Caminho do executável do SGM
        Returns:
            bool: True se iniciado com sucesso, False caso contrário
        """
        try:
            self.app = Application(backend="uia").start(sgm_path)
            time.sleep(3)  # Aguarda a aplicação iniciar
            logging.info(f"SGM iniciado: {sgm_path}")
            return True
        except Exception as e:
            logging.error(f"Erro ao iniciar SGM: {e}")
            return False
    
    def navigate_to_registration(self):
        """
        Navega até a tela de cadastro no SGM
        Returns:
            bool: True se navegou com sucesso, False caso contrário
        """
        try:
            if not self.app:
                raise Exception("Aplicação SGM não conectada")
            
            main_window = self.app.window(title_re=".*SGM.*")
            main_window.set_focus()
            
            # Procura pelo menu de cadastro (ajustar conforme interface real)
            # Exemplo: Clica no menu "Cadastros" -> "Novo"
            try:
                menu_cadastros = main_window.child_window(title="Cadastros", control_type="MenuItem")
                menu_cadastros.click()
                time.sleep(1)
                
                menu_novo = main_window.child_window(title="Novo", control_type="MenuItem")
                menu_novo.click()
                time.sleep(2)
                
                logging.info("Navegado até a tela de cadastro")
                return True
                
            except Exception as menu_error:
                logging.warning(f"Menu não encontrado, tentando atalhos: {menu_error}")
                # Tenta atalho de teclado Ctrl+N
                pyautogui.hotkey('ctrl', 'n')
                time.sleep(2)
                return True
                
        except Exception as e:
            logging.error(f"Erro ao navegar para cadastro: {e}")
            return False
    
    def fill_registration_form(self, data):
        """
        Preenche o formulário de cadastro com os dados
        Args:
            data: Dicionário com os dados a serem cadastrados
        Returns:
            bool: True se preenchido com sucesso, False caso contrário
        """
        try:
            if not self.app:
                raise Exception("Aplicação SGM não conectada")
            
            main_window = self.app.window(title_re=".*SGM.*")
            main_window.set_focus()
            
            # Mapeamento dos campos (ajustar conforme formulário real)
            field_mapping = {
                'nome': 'Nome',
                'cpf': 'CPF',
                'rg': 'RG',
                'data_nascimento': 'Data Nascimento',
                'endereco': 'Endereço',
                'telefone': 'Telefone',
                'email': 'E-mail'
            }
            
            for field_key, field_label in field_mapping.items():
                if field_key in data and data[field_key]:
                    try:
                        # Procura pelo campo pelo label
                        field = main_window.child_window(title=field_label, control_type="Edit")
                        field.set_text('')
                        field.set_text(str(data[field_key]))
                        time.sleep(0.3)
                        logging.info(f"Campo '{field_label}' preenchido: {data[field_key]}")
                        
                    except Exception as field_error:
                        logging.warning(f"Campo '{field_label}' não encontrado: {field_error}")
                        # Tenta preencher por coordenadas (fallback)
                        self.fill_field_by_coordinates(field_key, data[field_key])
            
            return True
            
        except Exception as e:
            logging.error(f"Erro ao preencher formulário: {e}")
            return False
    
    def fill_field_by_coordinates(self, field_name, value):
        """
        Preenche campo por coordenadas (método fallback)
        Args:
            field_name: Nome do campo
            value: Valor a ser preenchido
        """
        # Coordenadas aproximadas (ajustar conforme interface real)
        coordinates = {
            'nome': (300, 200),
            'cpf': (300, 250),
            'rg': (300, 300),
            'data_nascimento': (300, 350),
            'endereco': (300, 400),
            'telefone': (300, 450),
            'email': (300, 500)
        }
        
        if field_name in coordinates:
            x, y = coordinates[field_name]
            pyautogui.click(x, y)
            time.sleep(0.2)
            pyautogui.hotkey('ctrl', 'a')  # Seleciona tudo
            pyautogui.typewrite(str(value))
            time.sleep(0.3)
    
    def save_registration(self):
        """
        Salva o cadastro atual
        Returns:
            bool: True se salvo com sucesso, False caso contrário
        """
        try:
            if not self.app:
                raise Exception("Aplicação SGM não conectada")
            
            main_window = self.app.window(title_re=".*SGM.*")
            main_window.set_focus()
            
            # Procura pelo botão Salvar
            try:
                save_button = main_window.child_window(title="Salvar", control_type="Button")
                save_button.click()
                time.sleep(2)
                
                # Verifica se há mensagem de confirmação
                try:
                    ok_button = main_window.child_window(title="OK", control_type="Button")
                    ok_button.click()
                    time.sleep(1)
                except:
                    pass
                
                logging.info("Cadastro salvo com sucesso")
                return True
                
            except Exception as button_error:
                logging.warning(f"Botão Salvar não encontrado: {button_error}")
                # Tenta atalho de teclado Ctrl+S
                pyautogui.hotkey('ctrl', 's')
                time.sleep(2)
                return True
                
        except Exception as e:
            logging.error(f"Erro ao salvar cadastro: {e}")
            return False
    
    def clear_form(self):
        """
        Limpa o formulário para próximo cadastro
        Returns:
            bool: True se limpo com sucesso, False caso contrário
        """
        try:
            if not self.app:
                raise Exception("Aplicação SGM não conectada")
            
            main_window = self.app.window(title_re=".*SGM.*")
            main_window.set_focus()
            
            # Procura pelo botão Novo/Limpar
            try:
                new_button = main_window.child_window(title="Novo", control_type="Button")
                new_button.click()
                time.sleep(2)
                logging.info("Formulário limpo para novo cadastro")
                return True
                
            except Exception as button_error:
                logging.warning(f"Botão Novo não encontrado: {button_error}")
                # Tenta atalho de teclado Ctrl+N
                pyautogui.hotkey('ctrl', 'n')
                time.sleep(2)
                return True
                
        except Exception as e:
            logging.error(f"Erro ao limpar formulário: {e}")
            return False
    
    def validate_cpf(self, cpf):
        """
        Valida formato do CPF
        Args:
            cpf: CPF a ser validado
        Returns:
            bool: True se válido, False caso contrário
        """
        if not cpf:
            return False
            
        # Remove caracteres não numéricos
        cpf_clean = re.sub(r'[^\d]', '', str(cpf))
        
        # Verifica se tem 11 dígitos
        if len(cpf_clean) != 11:
            return False
            
        # Verifica se todos os dígitos são iguais
        if cpf_clean == cpf_clean[0] * 11:
            return False
            
        return True
    
    def process_data_file(self, file_path, delay=2):
        """
        Processa arquivo de dados e realiza cadastros
        Args:
            file_path: Caminho do arquivo de dados
            delay: Tempo entre cadastros em segundos
        Returns:
            dict: Estatísticas do processamento
        """
        stats = {
            'total': 0,
            'success': 0,
            'errors': 0,
            'start_time': datetime.now(),
            'end_time': None
        }
        
        try:
            # Lê arquivo de dados
            if file_path.endswith('.xlsx') or file_path.endswith('.xls'):
                df = pd.read_excel(file_path)
            elif file_path.endswith('.csv'):
                df = pd.read_csv(file_path, encoding='utf-8')
            else:
                raise ValueError("Formato de arquivo não suportado")
            
            stats['total'] = len(df)
            logging.info(f"Arquivo lido: {stats['total']} registros encontrados")
            
            # Processa cada registro
            for index, row in df.iterrows():
                try:
                    # Converte linha para dicionário
                    data = row.to_dict()
                    
                    # Valida CPF se existir
                    if 'cpf' in data and not self.validate_cpf(data['cpf']):
                        logging.warning(f"CPF inválido no registro {index + 1}: {data['cpf']}")
                        stats['errors'] += 1
                        continue
                    
                    # Preenche formulário
                    if self.fill_registration_form(data):
                        # Salva cadastro
                        if self.save_registration():
                            stats['success'] += 1
                            logging.info(f"Registro {index + 1} cadastrado com sucesso")
                        else:
                            stats['errors'] += 1
                            logging.error(f"Erro ao salvar registro {index + 1}")
                    else:
                        stats['errors'] += 1
                        logging.error(f"Erro ao preencher registro {index + 1}")
                    
                    # Limpa formulário para próximo
                    if index < len(df) - 1:
                        self.clear_form()
                        time.sleep(delay)
                    
                except Exception as row_error:
                    stats['errors'] += 1
                    logging.error(f"Erro no registro {index + 1}: {row_error}")
                    continue
            
        except Exception as e:
            logging.error(f"Erro ao processar arquivo: {e}")
            stats['errors'] += 1
        
        finally:
            stats['end_time'] = datetime.now()
            stats['duration'] = stats['end_time'] - stats['start_time']
            
        return stats
    
    def stop(self):
        """Para a automação"""
        self.is_running = False
        logging.info("Automação SGM parada")
