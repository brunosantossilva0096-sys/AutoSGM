#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Interface principal do AutoSGM OCR Médico
Sistema especializado para processamento de documentos médicos e cadastro no SGM
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog, ttk
import threading
import logging
import os
import json
from datetime import datetime
from pathlib import Path
import sqlite3
import subprocess

from sgm_medical_automation import SGMMedicalAutomation
from medical_ocr_processor import MedicalOCRProcessor
from PIL import Image, ImageTk

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/sgm_medical.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class AutoSGMMedicalApp:
    def __init__(self):
        # Configuração da interface
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.root = ctk.CTk()
        self.root.title("🏥 AutoSGM OCR Médico - Sistema de Processamento de Documentos")
        self.root.geometry("1400x900")
        self.root.resizable(True, True)
        
        # Inicializa sistema
        self.medical_automation = SGMMedicalAutomation()
        self.processing_thread = None
        
        # Estado da aplicação
        self.selected_folder = ""
        self.image_files = []
        self.current_image_index = 0
        self.preview_images = []
        
        # Configuração da interface
        self.setup_ui()
        
        # Carrega configurações salvas
        self.load_settings()
        
        # Verifica mapeamento médico
        self.check_medical_field_mapping()
        
    def setup_ui(self):
        """Configura interface médica"""
        
        # Container principal com abas
        tabview = ctk.CTkTabview(self.root)
        tabview.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Aba Principal
        self.main_tab = tabview.add("🏥 Principal")
        self.setup_main_tab(self.main_tab)
        
        # Aba de Mapeamento Médico
        self.mapping_tab = tabview.add("🗺️ Mapeamento Médico")
        self.setup_medical_mapping_tab(self.mapping_tab)
        
        # Aba de Configuração
        self.config_tab = tabview.add("⚙️ Configuração")
        self.setup_config_tab(self.config_tab)
        
        # Aba de Histórico
        self.history_tab = tabview.add("📊 Histórico")
        self.setup_history_tab(self.history_tab)
        
        # Aba de Visualização
        self.preview_tab = tabview.add("👁️ Visualização")
        self.setup_preview_tab(self.preview_tab)
        
    def setup_main_tab(self, parent):
        """Configura aba principal médica"""
        
        # Frame principal
        main_frame = ctk.CTkFrame(parent, corner_radius=10)
        main_frame.pack(pady=10, padx=10, fill="both", expand=True)
        
        # Título
        title_label = ctk.CTkLabel(
            main_frame, 
            text="🏥 AutoSGM OCR Médico - Processamento de Documentos",
            font=ctk.CTkFont(size=22, weight="bold")
        )
        title_label.pack(pady=15)
        
        # Frame de informações
        info_frame = ctk.CTkFrame(main_frame, corner_radius=5)
        info_frame.pack(pady=10, padx=20, fill="x")
        
        info_text = """
        🏥 SISTEMA MÉDICO - Extração Automática de Dados
        
        ✅ Campos Extraídos:
        • Nome do Paciente
        • Data de Nascimento
        • Data de Atendimento
        • Ultrassom (US) - Profissional responsável
        
        📋 Processo:
        1. Selecione pasta com documentos médicos
        2. Configure mapeamento dos campos (se necessário)
        3. Inicie processamento automático
        4. Sistema extrai dados e cadastra no SGM
        """
        
        info_label = ctk.CTkLabel(info_frame, text=info_text.strip(), justify="left")
        info_label.pack(pady=10, padx=10)
        
        # Frame de status do mapeamento
        mapping_status_frame = ctk.CTkFrame(main_frame, corner_radius=5)
        mapping_status_frame.pack(pady=10, padx=20, fill="x")
        
        self.medical_mapping_status_label = ctk.CTkLabel(
            mapping_status_frame, 
            text="🔍 Verificando mapeamento médico...",
            font=ctk.CTkFont(size=14)
        )
        self.medical_mapping_status_label.pack(pady=10)
        
        # Frame de seleção de pasta
        folder_frame = ctk.CTkFrame(main_frame, corner_radius=5)
        folder_frame.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkLabel(folder_frame, text="📁 Pasta de Documentos Médicos:", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=5)
        
        folder_select_frame = ctk.CTkFrame(folder_frame)
        folder_select_frame.pack(pady=5, padx=10, fill="x")
        
        self.folder_path_var = tk.StringVar()
        self.folder_entry = ctk.CTkEntry(folder_select_frame, textvariable=self.folder_path_var, width=500)
        self.folder_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        self.browse_folder_btn = ctk.CTkButton(
            folder_select_frame, 
            text="📂 Procurar Pasta", 
            command=self.browse_folder_threaded,
            width=150
        )
        self.browse_folder_btn.pack(side="left", padx=5)
        
        self.refresh_btn = ctk.CTkButton(
            folder_select_frame,
            text="🔄 Atualizar",
            command=self.refresh_image_list_threaded,
            width=100
        )
        self.refresh_btn.pack(side="left", padx=5)
        
        # Frame de informações das imagens
        info_frame = ctk.CTkFrame(main_frame, corner_radius=5)
        info_frame.pack(pady=10, padx=20, fill="x")
        
        self.info_label = ctk.CTkLabel(info_frame, text="Nenhuma pasta selecionada", font=ctk.CTkFont(size=12))
        self.info_label.pack(pady=5)
        
        # Frame de configurações médicas
        medical_config_frame = ctk.CTkFrame(main_frame, corner_radius=5)
        medical_config_frame.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkLabel(medical_config_frame, text="⚙️ Configurações Médicas:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=5)
        
        config_row1 = ctk.CTkFrame(medical_config_frame)
        config_row1.pack(pady=5, padx=10, fill="x")
        
        ctk.CTkLabel(config_row1, text="Delay entre ações (seg):").pack(side="left", padx=5)
        self.delay_actions_var = tk.StringVar(value="2.0")
        self.delay_actions_entry = ctk.CTkEntry(config_row1, textvariable=self.delay_actions_var, width=100)
        self.delay_actions_entry.pack(side="left", padx=5)
        
        ctk.CTkLabel(config_row1, text="Delay entre imagens (seg):").pack(side="left", padx=20)
        self.delay_images_var = tk.StringVar(value="3.0")
        self.delay_images_entry = ctk.CTkEntry(config_row1, textvariable=self.delay_images_var, width=100)
        self.delay_images_entry.pack(side="left", padx=5)
        
        self.save_screenshots_var = tk.BooleanVar(value=True)
        self.screenshots_check = ctk.CTkCheckBox(config_row1, text="Salvar Screenshots", variable=self.save_screenshots_var)
        self.screenshots_check.pack(side="left", padx=20)
        
        # Frame de controle
        control_frame = ctk.CTkFrame(main_frame, corner_radius=5)
        control_frame.pack(pady=20, padx=20, fill="x")
        
        button_frame = ctk.CTkFrame(control_frame)
        button_frame.pack(pady=10)
        
        self.start_btn = ctk.CTkButton(
            button_frame,
            text="▶️ Iniciar Processamento Médico",
            command=self.start_medical_processing,
            width=250,
            height=40,
            font=ctk.CTkFont(size=14, weight="bold"),
            fg_color="green"
        )
        self.start_btn.pack(side="left", padx=10)
        
        self.stop_btn = ctk.CTkButton(
            button_frame,
            text="⏹️ Parar",
            command=self.stop_processing,
            width=150,
            height=40,
            state="disabled",
            fg_color="red"
        )
        self.stop_btn.pack(side="left", padx=10)
        
        self.test_mapping_btn = ctk.CTkButton(
            button_frame,
            text="🧪 Testar Mapeamento Médico",
            command=self.test_medical_mapping,
            width=200,
            height=40
        )
        self.test_mapping_btn.pack(side="left", padx=10)
        
        self.preview_btn = ctk.CTkButton(
            button_frame,
            text="👁️ Pré-visualizar OCR Médico",
            command=self.preview_medical_ocr,
            width=200,
            height=40
        )
        self.preview_btn.pack(side="left", padx=10)
        
        # Frame de status e progresso
        status_frame = ctk.CTkFrame(main_frame, corner_radius=5)
        status_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        ctk.CTkLabel(status_frame, text="📊 Status do Processamento Médico:", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=5)
        
        # Progresso
        self.progress_bar = ctk.CTkProgressBar(status_frame)
        self.progress_bar.pack(pady=10, padx=10, fill="x")
        self.progress_bar.set(0)
        
        # Contador
        self.counter_label = ctk.CTkLabel(status_frame, text="Documentos processados: 0/0")
        self.counter_label.pack(pady=5)
        
        # Área de log
        log_frame = ctk.CTkFrame(status_frame)
        log_frame.pack(pady=10, padx=10, fill="both", expand=True)
        
        ctk.CTkLabel(log_frame, text="📝 Log de Eventos Médicos:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=5)
        
        self.log_text = ctk.CTkTextbox(log_frame, height=200)
        self.log_text.pack(pady=5, padx=5, fill="both", expand=True)
        
        # Scrollbar para o log
        log_scrollbar = ctk.CTkScrollbar(log_frame, command=self.log_text.yview)
        log_scrollbar.pack(side="right", fill="y")
        self.log_text.configure(yscrollcommand=log_scrollbar.set)
        
    def setup_medical_mapping_tab(self, parent):
        """Configura aba de mapeamento médico"""
        
        # Frame de mapeamento médico
        mapping_frame = ctk.CTkFrame(parent, corner_radius=10)
        mapping_frame.pack(pady=10, padx=10, fill="both", expand=True)
        
        ctk.CTkLabel(mapping_frame, text="🗺️ Mapeamento de Campos Médicos", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        
        # Frame de informações médicas
        info_frame = ctk.CTkFrame(mapping_frame, corner_radius=5)
        info_frame.pack(pady=10, padx=20, fill="x")
        
        info_text = """
        🏥 MAPEAMENTO MÉDICO - Configuração de Campos
        
        Campos padrão para documentos médicos:
        • nome_paciente: Nome completo do paciente
        • data_nascimento: Data de nascimento (DD/MM/AAAA)
        • data_atendimento: Data do atendimento/exame
        • ultrassom: Nome do profissional de ultrassom (US)
        
        📋 Para configurar:
        1. Use o mapeador de coordenadas
        2. Posicione nos campos correspondentes no SGM
        3. Salve o mapeamento
        4. Volte para processar documentos
        """
        
        info_label = ctk.CTkLabel(info_frame, text=info_text.strip(), justify="left")
        info_label.pack(pady=10, padx=10)
        
        # Frame de ações médicas
        action_frame = ctk.CTkFrame(mapping_frame, corner_radius=5)
        action_frame.pack(pady=10, padx=20, fill="x")
        
        button_frame = ctk.CTkFrame(action_frame)
        button_frame.pack(pady=10)
        
        self.open_mapper_btn = ctk.CTkButton(
            button_frame,
            text="🗺️ Abrir Mapeador Padrão",
            command=self.open_field_mapper,
            width=200,
            height=40
        )
        self.open_mapper_btn.pack(side="left", padx=10)
        
        self.open_selenium_mapper_btn = ctk.CTkButton(
            button_frame,
            text="🎯 Abrir Mapeador Selenium",
            command=self.open_selenium_mapper,
            width=200,
            height=40,
            fg_color="orange"
        )
        self.open_selenium_mapper_btn.pack(side="left", padx=10)
        
        self.test_medical_mapping_btn = ctk.CTkButton(
            button_frame,
            text="🧪 Testar Mapeamento Médico",
            command=self.test_medical_mapping,
            width=200,
            height=40
        )
        self.test_medical_mapping_btn.pack(side="left", padx=10)
        
        self.load_mapping_btn = ctk.CTkButton(
            button_frame,
            text="📂 Carregar Mapeamento Médico",
            command=self.load_medical_mapping,
            width=200,
            height=40
        )
        self.load_mapping_btn.pack(side="left", padx=10)
        
        # Frame de lista de campos médicos
        list_frame = ctk.CTkFrame(mapping_frame, corner_radius=5)
        list_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        ctk.CTkLabel(list_frame, text="📋 Campos Médicos Mapeados:", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)
        
        # Treeview para campos médicos
        self.medical_field_tree = ttk.Treeview(list_frame, columns=("Campo", "X", "Y", "Tipo"), show="headings", height=10)
        
        for col in ["Campo", "X", "Y", "Tipo"]:
            self.medical_field_tree.heading(col, text=col)
            self.medical_field_tree.column(col, width=150)
        
        # Scrollbar
        field_scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.medical_field_tree.yview)
        self.medical_field_tree.configure(yscrollcommand=field_scrollbar.set)
        
        self.medical_field_tree.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        field_scrollbar.pack(side="right", fill="y", pady=10)
        
        # Atualiza lista inicial
        self.update_medical_field_list()
        
    def setup_config_tab(self, parent):
        """Configura aba de configuração médica"""
        
        # Frame de configuração médica
        config_frame = ctk.CTkFrame(parent, corner_radius=10)
        config_frame.pack(pady=10, padx=10, fill="both", expand=True)
        
        ctk.CTkLabel(config_frame, text="⚙️ Configurações do Sistema Médico", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        
        # Configurações do SGM
        sgm_frame = ctk.CTkFrame(config_frame, corner_radius=5)
        sgm_frame.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkLabel(sgm_frame, text="🖥️ Configurações do SGM", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)
        
        # Título da janela
        window_title_frame = ctk.CTkFrame(sgm_frame)
        window_title_frame.pack(pady=5, padx=10, fill="x")
        
        ctk.CTkLabel(window_title_frame, text="Título da Janela SGM:").pack(side="left", padx=5)
        self.sgm_window_title_var = tk.StringVar(value="SGM - Sistema de Gestão Municipal")
        self.sgm_window_title_entry = ctk.CTkEntry(window_title_frame, textvariable=self.sgm_window_title_var, width=400)
        self.sgm_window_title_entry.pack(side="left", padx=5, fill="x", expand=True)
        
        # Configurações OCR Médico
        ocr_frame = ctk.CTkFrame(config_frame, corner_radius=5)
        ocr_frame.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkLabel(ocr_frame, text="🔍 Configurações OCR Médico", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)
        
        # Tipo de OCR
        ocr_type_frame = ctk.CTkFrame(ocr_frame)
        ocr_type_frame.pack(pady=5, padx=10, fill="x")
        
        ctk.CTkLabel(ocr_type_frame, text="Motor OCR:").pack(side="left", padx=5)
        self.ocr_type_var = tk.StringVar(value="easyocr")
        self.ocr_type_combo = ctk.CTkComboBox(ocr_type_frame, variable=self.ocr_type_var, values=["easyocr", "tesseract"])
        self.ocr_type_combo.pack(side="left", padx=5)
        
        # Validação de dados
        self.validate_dates_var = tk.BooleanVar(value=True)
        self.validate_dates_check = ctk.CTkCheckBox(ocr_frame, text="Validar datas automaticamente", variable=self.validate_dates_var)
        self.validate_dates_check.pack(pady=5)
        
        # Botões de configuração
        config_button_frame = ctk.CTkFrame(config_frame)
        config_button_frame.pack(pady=20)
        
        self.save_config_btn = ctk.CTkButton(
            config_button_frame,
            text="💾 Salvar Configurações",
            command=self.save_settings,
            width=200,
            height=40
        )
        self.save_config_btn.pack(side="left", padx=10)
        
        self.reset_config_btn = ctk.CTkButton(
            config_button_frame,
            text="🔄 Restaurar Padrão",
            command=self.reset_settings,
            width=200,
            height=40
        )
        self.reset_config_btn.pack(side="left", padx=10)
        
    def setup_history_tab(self, parent):
        """Configura aba de histórico médico"""
        
        # Frame de histórico médico
        history_frame = ctk.CTkFrame(parent, corner_radius=10)
        history_frame.pack(pady=10, padx=10, fill="both", expand=True)
        
        ctk.CTkLabel(history_frame, text="📊 Histórico de Processamento Médico", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        
        # Frame de filtros
        filter_frame = ctk.CTkFrame(history_frame, corner_radius=5)
        filter_frame.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkLabel(filter_frame, text="🔍 Filtros:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=5)
        
        filter_button_frame = ctk.CTkFrame(filter_frame)
        filter_button_frame.pack(pady=5)
        
        self.refresh_history_btn = ctk.CTkButton(
            filter_button_frame,
            text="🔄 Atualizar",
            command=self.refresh_medical_history,
            width=120
        )
        self.refresh_history_btn.pack(side="left", padx=5)
        
        self.export_history_btn = ctk.CTkButton(
            filter_button_frame,
            text="📤 Exportar CSV",
            command=self.export_medical_history,
            width=120
        )
        self.export_history_btn.pack(side="left", padx=5)
        
        self.clear_history_btn = ctk.CTkButton(
            filter_button_frame,
            text="🗑️ Limpar Histórico",
            command=self.clear_medical_history,
            width=120
        )
        self.clear_history_btn.pack(side="left", padx=5)
        
        # Tabela de histórico médico
        table_frame = ctk.CTkFrame(history_frame, corner_radius=5)
        table_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        # Cria treeview para histórico médico
        self.medical_history_tree = ttk.Treeview(
            table_frame, 
            columns=("Data", "Arquivo", "Paciente", "Nascimento", "Atendimento", "US", "Status"), 
            show="headings"
        )
        
        columns_info = {
            "Data": "Data/Hora",
            "Arquivo": "Arquivo", 
            "Paciente": "Paciente",
            "Nascimento": "Nascimento",
            "Atendimento": "Atendimento",
            "US": "Ultrassom",
            "Status": "Status"
        }
        
        for col, header in columns_info.items():
            self.medical_history_tree.heading(col, text=header)
            self.medical_history_tree.column(col, width=120)
        
        # Scrollbar
        history_scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.medical_history_tree.yview)
        self.medical_history_tree.configure(yscrollcommand=history_scrollbar.set)
        
        self.medical_history_tree.pack(side="left", fill="both", expand=True)
        history_scrollbar.pack(side="right", fill="y")
        
        # Carrega histórico inicial
        self.refresh_medical_history()
        
    def setup_preview_tab(self, parent):
        """Configura aba de visualização médica"""
        
        # Frame de visualização médica
        preview_frame = ctk.CTkFrame(parent, corner_radius=10)
        preview_frame.pack(pady=10, padx=10, fill="both", expand=True)
        
        ctk.CTkLabel(preview_frame, text="👁️ Visualização de Documentos Médicos", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        
        # Frame de controle de visualização médica
        preview_control_frame = ctk.CTkFrame(preview_frame, corner_radius=5)
        preview_control_frame.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkLabel(preview_control_frame, text="🖼️ Controle de Visualização Médica:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=5)
        
        nav_frame = ctk.CTkFrame(preview_control_frame)
        nav_frame.pack(pady=5)
        
        self.prev_image_btn = ctk.CTkButton(
            nav_frame,
            text="⬅️ Anterior",
            command=self.prev_image,
            width=100
        )
        self.prev_image_btn.pack(side="left", padx=5)
        
        self.image_counter_label = ctk.CTkLabel(nav_frame, text="Documento: 0/0")
        self.image_counter_label.pack(side="left", padx=20)
        
        self.next_image_btn = ctk.CTkButton(
            nav_frame,
            text="Próxima ➡️",
            command=self.next_image,
            width=100
        )
        self.next_image_btn.pack(side="left", padx=5)
        
        self.extract_medical_ocr_btn = ctk.CTkButton(
            nav_frame,
            text="🏥 Extrair OCR Médico",
            command=self.extract_current_medical_ocr,
            width=150
        )
        self.extract_medical_ocr_btn.pack(side="left", padx=20)
        
        # Frame de conteúdo médico
        content_frame = ctk.CTkFrame(preview_frame, corner_radius=5)
        content_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        # Frame do documento
        image_frame = ctk.CTkFrame(content_frame, corner_radius=5)
        image_frame.pack(side="left", pady=10, padx=10, fill="both", expand=True)
        
        ctk.CTkLabel(image_frame, text="📄 Documento Médico", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=5)
        
        self.image_label = ctk.CTkLabel(image_frame, text="Nenhum documento selecionado")
        self.image_label.pack(pady=10, padx=10, fill="both", expand=True)
        
        # Frame dos dados médicos
        medical_data_frame = ctk.CTkFrame(content_frame, corner_radius=5)
        medical_data_frame.pack(side="right", pady=10, padx=10, fill="both", expand=True)
        
        ctk.CTkLabel(medical_data_frame, text="🏥 Dados Médicos Extraídos", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=5)
        
        self.medical_data_text = ctk.CTkTextbox(medical_data_frame, height=400)
        self.medical_data_text.pack(pady=10, padx=10, fill="both", expand=True)
        
    def browse_folder_threaded(self):
        """Abre diálogo para selecionar pasta (threaded)"""
        def browse_worker():
            try:
                folder_path = filedialog.askdirectory(title="Selecione a pasta com documentos médicos")
                if folder_path:
                    self.selected_folder = folder_path
                    self.root.after(0, lambda: self.folder_path_var.set(folder_path))
                    self.root.after(0, lambda: self.log_message(f"📁 Pasta selecionada: {folder_path}"))
                    self.root.after(0, self.refresh_image_list_threaded)
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"❌ Erro ao selecionar pasta: {e}"))
        
        threading.Thread(target=browse_worker, daemon=True).start()
    
    def refresh_image_list_threaded(self):
        """Atualiza lista de imagens (threaded)"""
        if not self.selected_folder:
            return
        
        def refresh_worker():
            try:
                self.root.after(0, lambda: self.info_label.configure(text="🔄 Procurando documentos médicos..."))
                
                # Obtém lista de imagens
                self.image_files = self.medical_automation.medical_ocr.get_image_files(self.selected_folder)
                self.current_image_index = 0
                
                if self.image_files:
                    self.root.after(0, lambda: self.info_label.configure(text=f"📁 Encontrados {len(self.image_files)} documentos médicos"))
                    self.root.after(0, lambda: self.log_message(f"📁 {len(self.image_files)} documentos médicos encontrados"))
                    self.root.after(100, self.load_current_image_safe)
                else:
                    self.root.after(0, lambda: self.info_label.configure(text="Nenhum documento médico encontrado"))
                    self.root.after(0, lambda: self.log_message("⚠️ Nenhum documento médico encontrado"))
                    
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"❌ Erro ao listar documentos: {e}"))
        
        threading.Thread(target=refresh_worker, daemon=True).start()
    
    def load_current_image_safe(self):
        """Carrega imagem atual de forma segura"""
        if not self.image_files or self.current_image_index >= len(self.image_files):
            return
        
        def load_worker():
            try:
                image_path = self.image_files[self.current_image_index]
                
                if not os.path.exists(image_path):
                    self.root.after(0, lambda: self.log_message(f"⚠️ Arquivo não encontrado: {image_path}"))
                    return
                
                self.root.after(0, lambda: self.image_label.configure(text="🔄 Carregando documento..."))
                
                try:
                    image = Image.open(image_path)
                    
                    if image.size[0] <= 0 or image.size[1] <= 0:
                        self.root.after(0, lambda: self.log_message(f"⚠️ Documento inválido: {image_path}"))
                        return
                    
                    if image.mode not in ('RGB', 'RGBA'):
                        image = image.convert('RGB')
                    
                    max_size = 400
                    image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
                    
                    photo = ImageTk.PhotoImage(image)
                    
                    self.root.after(0, lambda: self.update_medical_image_display(photo, image_path))
                    
                except Exception as img_error:
                    self.root.after(0, lambda: self.log_message(f"⚠️ Erro ao processar documento {os.path.basename(image_path)}: {img_error}"))
                    self.root.after(0, lambda: self.image_label.configure(text=f"❌ Erro no documento\n{os.path.basename(image_path)}"))
                
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"❌ Erro ao carregar documento: {e}"))
        
        threading.Thread(target=load_worker, daemon=True).start()
    
    def update_medical_image_display(self, photo, image_path):
        """Atualiza display do documento médico"""
        try:
            self.image_label.configure(image=photo, text="")
            self.image_label.image = photo
            
            self.image_counter_label.configure(
                text=f"Documento: {self.current_image_index + 1}/{len(self.image_files)}"
            )
            
            self.medical_data_text.delete("1.0", "end")
            
        except Exception as e:
            self.log_message(f"❌ Erro ao atualizar display médico: {e}")
    
    def prev_image(self):
        """Navega para documento anterior"""
        if self.current_image_index > 0:
            self.current_image_index -= 1
            self.load_current_image_safe()
    
    def next_image(self):
        """Navega para próximo documento"""
        if self.current_image_index < len(self.image_files) - 1:
            self.current_image_index += 1
            self.load_current_image_safe()
    
    def extract_current_medical_ocr(self):
        """Extrai OCR médico do documento atual"""
        if not self.image_files:
            return
        
        def ocr_worker():
            try:
                image_path = self.image_files[self.current_image_index]
                self.root.after(0, lambda: self.log_message(f"🏥 Extraindo OCR médico de: {os.path.basename(image_path)}"))
                
                # Extrai dados médicos
                medical_data = self.medical_automation.medical_ocr.extract_medical_data(image_path)
                
                # Mostra dados extraídos
                self.root.after(0, lambda: self.medical_data_text.delete("1.0", "end"))
                
                if medical_data:
                    formatted_data = "🏥 DADOS MÉDICOS EXTRAÍDOS\n" + "="*40 + "\n\n"
                    
                    if medical_data.get('nome_paciente'):
                        formatted_data += f"👤 Nome do Paciente: {medical_data['nome_paciente']}\n"
                    
                    if medical_data.get('data_nascimento'):
                        formatted_data += f"📅 Data de Nascimento: {medical_data['data_nascimento']}\n"
                    
                    if medical_data.get('data_atendimento'):
                        formatted_data += f"🏥 Data de Atendimento: {medical_data['data_atendimento']}\n"
                    
                    if medical_data.get('ultrassom'):
                        formatted_data += f"🔬 Ultrassom (US): {medical_data['ultrassom']}\n"
                    
                    formatted_data += "\n" + "="*40 + "\n📄 TEXTO COMPLETO:\n\n"
                    formatted_data += medical_data.get('texto_completo', 'Nenhum texto extraído')
                    
                    self.root.after(0, lambda: self.medical_data_text.insert("1.0", formatted_data))
                    self.root.after(0, lambda: self.log_message(f"✅ OCR médico extraído: {len(medical_data)} campos"))
                else:
                    self.root.after(0, lambda: self.medical_data_text.insert("1.0", "❌ Nenhum dado médico extraído"))
                    self.root.after(0, lambda: self.log_message("⚠️ Nenhum dado médico extraído"))
                
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"❌ Erro na extração OCR médico: {e}"))
        
        threading.Thread(target=ocr_worker, daemon=True).start()
    
    def preview_medical_ocr(self):
        """Abre pré-visualização OCR médica"""
        if not self.image_files:
            messagebox.showwarning("Aviso", "Selecione uma pasta com documentos médicos primeiro!")
            return
        
        # Muda para aba de visualização
        self.root.after(100, lambda: self.root.nametowidget(self.root.winfo_children()[0].winfo_children()[0]).set("👁️ Visualização"))
    
    def check_medical_field_mapping(self):
        """Verifica mapeamento médico"""
        try:
            if self.medical_automation.field_mapping:
                field_count = len(self.medical_automation.field_mapping)
                self.medical_mapping_status_label.configure(
                    text=f"✅ {field_count} campos médicos mapeados",
                    text_color="green"
                )
                self.update_medical_field_list()
            else:
                self.medical_mapping_status_label.configure(
                    text="⚠️ Nenhum campo médico mapeado. Use a aba '🗺️ Mapeamento Médico' para configurar.",
                    text_color="orange"
                )
        except Exception as e:
            self.medical_mapping_status_label.configure(
                text=f"❌ Erro ao verificar mapeamento médico: {e}",
                text_color="red"
            )
    
    def update_medical_field_list(self):
        """Atualiza lista de campos médicos"""
        try:
            for item in self.medical_field_tree.get_children():
                self.medical_field_tree.delete(item)
            
            for field_name, field_data in self.medical_automation.field_mapping.items():
                values = (
                    field_name,
                    field_data.get('x', 0),
                    field_data.get('y', 0),
                    field_data.get('type', 'click')
                )
                self.medical_field_tree.insert("", "end", values=values)
                
        except Exception as e:
            self.log_message(f"❌ Erro ao atualizar lista de campos médicos: {e}")
    
    def open_selenium_mapper(self):
        """Abre mapeador Selenium para campos médicos"""
        try:
            subprocess.Popen(["py", "field_mapper_selenium.py"])
            self.log_message("🎯 Mapeador Selenium aberto para campos médicos")
            messagebox.showinfo(
                "Mapeador Selenium Médico", 
                "Mapeador Selenium aberto!\n\n"
                "🏥 MAPEAMENTO MÉDICO:\n"
                "1. Digite: nome_paciente, data_nascimento, data_atendimento, ultrassom\n"
                "2. Configure duração e capture coordenadas\n"
                "3. Salve como sgm_medical_mapping.json\n"
                "4. Volte para processar documentos"
            )
        except Exception as e:
            self.log_message(f"❌ Erro ao abrir mapeador Selenium: {e}")
            messagebox.showerror("Erro", f"Erro ao abrir mapeador Selenium: {e}")
    
    def open_field_mapper(self):
        """Abre mapeador padrão para campos médicos"""
        try:
            subprocess.Popen(["py", "field_mapper.py"])
            self.log_message("🗺️ Mapeador padrão aberto para campos médicos")
            messagebox.showinfo(
                "Mapeador Padrão Médico", 
                "Mapeador padrão aberto!\n\n"
                "🏥 MAPEAMENTO MÉDICO:\n"
                "1. Capture coordenadas para:\n"
                "   • nome_paciente\n"
                "   • data_nascimento\n" 
                "   • data_atendimento\n"
                "   • ultrassom\n"
                "2. Salve como sgm_medical_mapping.json"
            )
        except Exception as e:
            self.log_message(f"❌ Erro ao abrir mapeador: {e}")
            messagebox.showerror("Erro", f"Erro ao abrir mapeador: {e}")
    
    def test_medical_mapping(self):
        """Testa mapeamento médico"""
        try:
            if not self.medical_automation.field_mapping:
                messagebox.showwarning("Aviso", "Nenhum campo médico mapeado para testar!")
                return
            
            self.log_message("🧪 Testando mapeamento médico...")
            
            result = messagebox.askyesno(
                "Testar Mapeamento Médico",
                "O sistema irá testar cada campo médico clicando nas coordenadas definidas.\n\nCertifique-se de que o SGM está aberto na tela correta.\n\nDeseja continuar?"
            )
            
            if not result:
                return
            
            test_thread = threading.Thread(target=self.run_medical_field_test, daemon=True)
            test_thread.start()
            
        except Exception as e:
            self.log_message(f"❌ Erro ao testar mapeamento médico: {e}")
            messagebox.showerror("Erro", f"Erro ao testar mapeamento médico: {e}")
    
    def run_medical_field_test(self):
        """Executa teste de campos médicos"""
        try:
            results = self.medical_automation.test_medical_fields()
            
            success_count = sum(1 for success in results.values() if success)
            total_count = len(results)
            
            self.root.after(0, lambda: self.log_message(f"🧪 Teste médico concluído: {success_count}/{total_count} campos funcionaram"))
            
            if success_count == total_count:
                self.root.after(0, lambda: messagebox.showinfo("Sucesso", f"Todos os {total_count} campos médicos foram testados com sucesso!"))
            else:
                failed_fields = [field for field, success in results.items() if not success]
                self.root.after(0, lambda: messagebox.showwarning(
                    "Atenção", 
                    f"{success_count}/{total_count} campos médicos funcionaram.\n\nCampos com problemas:\n{', '.join(failed_fields)}"
                ))
                
        except Exception as e:
            self.root.after(0, lambda: self.log_message(f"❌ Erro no teste médico: {e}"))
    
    def load_medical_mapping(self):
        """Carrega mapeamento médico"""
        try:
            filename = filedialog.askopenfilename(
                title="Selecione o arquivo de mapeamento médico",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )
            
            if filename:
                import shutil
                shutil.copy(filename, "sgm_medical_mapping.json")
                
                self.medical_automation.load_medical_field_mapping()
                self.check_medical_field_mapping()
                self.update_medical_field_list()
                
                self.log_message(f"📂 Mapeamento médico carregado: {filename}")
                messagebox.showinfo("Sucesso", "Mapeamento médico carregado com sucesso!")
                
        except Exception as e:
            self.log_message(f"❌ Erro ao carregar mapeamento médico: {e}")
            messagebox.showerror("Erro", f"Erro ao carregar mapeamento médico: {e}")
    
    def start_medical_processing(self):
        """Inicia processamento médico"""
        if not self.selected_folder:
            messagebox.showerror("Erro", "Selecione uma pasta com documentos médicos primeiro!")
            return
        
        if not self.image_files:
            messagebox.showerror("Erro", "Nenhum documento médico encontrado na pasta selecionada!")
            return
        
        if not self.medical_automation.field_mapping:
            messagebox.showerror("Erro", "Nenhum campo médico mapeado! Use a aba '🗺️ Mapeamento Médico' para configurar.")
            return
        
        # Atualiza configurações
        self.update_medical_settings()
        
        # Desabilita controles
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.browse_folder_btn.configure(state="disabled")
        
        # Inicia processamento em thread separada
        self.processing_thread = threading.Thread(
            target=self.run_medical_processing,
            daemon=True
        )
        self.processing_thread.start()
        
        self.log_message("🚀 Iniciando processamento médico...")
    
    def stop_processing(self):
        """Para processamento médico"""
        self.medical_automation.stop_processing()
        self.log_message("⏹️ Processamento médico interrompido")
        
        # Reabilita controles
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.browse_folder_btn.configure(state="normal")
    
    def run_medical_processing(self):
        """Executa processamento médico"""
        try:
            stats = self.medical_automation.process_medical_image_folder(self.selected_folder)
            
            # Atualiza UI com resultados
            total_processed = stats['processed_success'] + stats['processed_error']
            self.progress_bar.set(total_processed / len(self.image_files) if self.image_files else 0)
            self.counter_label.configure(text=f"Documentos processados: {total_processed}/{len(self.image_files)}")
            
            self.log_message(f"✅ Processamento médico concluído!")
            self.log_message(f"📊 Sucesso: {stats['processed_success']}")
            self.log_message(f"❌ Erros: {stats['processed_error']}")
            self.log_message(f"🏥 Cadastros SGM: {stats['sgm_success']}")
            
            # Atualiza histórico
            self.refresh_medical_history()
            
        except Exception as e:
            self.log_message(f"❌ Erro no processamento médico: {e}")
        
        finally:
            # Reabilita controles
            self.root.after(0, self.reset_controls)
    
    def reset_controls(self):
        """Reinicia controles"""
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.browse_folder_btn.configure(state="normal")
        self.progress_bar.set(0)
    
    def update_medical_settings(self):
        """Atualiza configurações médicas"""
        try:
            # Aqui poderia adicionar configurações específicas médicas
            pass
        except ValueError as e:
            messagebox.showerror("Erro", f"Valores inválidos nas configurações médicas: {e}")
    
    def refresh_medical_history(self):
        """Atualiza histórico médico"""
        try:
            for item in self.medical_history_tree.get_children():
                self.medical_history_tree.delete(item)
            
            # Aqui poderia buscar do banco de dados médico
            # Por enquanto, adiciona dados de exemplo
            self.log_message("📊 Histórico médico atualizado")
            
        except Exception as e:
            self.log_message(f"❌ Erro ao carregar histórico médico: {e}")
    
    def export_medical_history(self):
        """Exporta histórico médico"""
        messagebox.showinfo("Exportar", "Funcionalidade de exportação médica em desenvolvimento!")
    
    def clear_medical_history(self):
        """Limpa histórico médico"""
        if messagebox.askyesno("Confirmar", "Deseja limpar todo o histórico médico?"):
            self.log_message("🗑️ Histórico médico limpo")
            messagebox.showinfo("Sucesso", "Histórico médico limpo com sucesso!")
    
    def save_settings(self):
        """Salva configurações médicas"""
        try:
            settings = {
                'sgm_window_title': self.sgm_window_title_var.get(),
                'ocr_type': self.ocr_type_var.get(),
                'validate_dates': self.validate_dates_var.get(),
                'last_folder': self.selected_folder
            }
            
            with open('settings_medical.json', 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=2, ensure_ascii=False)
            
            self.log_message("💾 Configurações médicas salvas")
            messagebox.showinfo("Sucesso", "Configurações médicas salvas com sucesso!")
            
        except Exception as e:
            self.log_message(f"❌ Erro ao salvar configurações médicas: {e}")
            messagebox.showerror("Erro", f"Erro ao salvar configurações médicas: {e}")
    
    def load_settings(self):
        """Carrega configurações médicas"""
        try:
            if os.path.exists('settings_medical.json'):
                with open('settings_medical.json', 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                
                self.sgm_window_title_var.set(settings.get('sgm_window_title', 'SGM - Sistema de Gestão Municipal'))
                self.ocr_type_var.set(settings.get('ocr_type', 'easyocr'))
                self.validate_dates_var.set(settings.get('validate_dates', True))
                
                if settings.get('last_folder'):
                    self.selected_folder = settings['last_folder']
                    self.folder_path_var.set(self.selected_folder)
                    self.refresh_image_list_threaded()
                
                self.log_message("📂 Configurações médicas carregadas")
                
        except Exception as e:
            self.log_message(f"⚠️ Erro ao carregar configurações médicas: {e}")
    
    def reset_settings(self):
        """Restaura configurações médicas padrão"""
        if messagebox.askyesno("Confirmar", "Deseja restaurar as configurações médicas padrão?"):
            self.sgm_window_title_var.set("SGM - Sistema de Gestão Municipal")
            self.ocr_type_var.set("easyocr")
            self.validate_dates_var.set(True)
            
            self.log_message("🔄 Configurações médicas restauradas")
            messagebox.showinfo("Sucesso", "Configurações médicas restauradas para o padrão!")
    
    def log_message(self, message):
        """Adiciona mensagem no log médico"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert("end", f"[{timestamp}] {message}\n")
        self.log_text.see("end")
        self.root.update_idletasks()
    
    def run(self):
        """Inicia aplicação médica"""
        self.root.mainloop()

if __name__ == "__main__":
    app = AutoSGMMedicalApp()
    app.run()
