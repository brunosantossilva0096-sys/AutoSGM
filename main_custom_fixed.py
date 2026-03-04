#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Interface principal do AutoSGM OCR com mapeamento personalizado (VERSÃO CORRIGIDA)
Corrigido problema de travamento ao abrir pastas com muitas imagens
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
import time

from sgm_ocr_custom import SGMOcrCustomAutomation
from ocr_processor import OCRProcessor
from PIL import Image, ImageTk

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/sgm_ocr_custom_fixed.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class AutoSGMCustomFixedApp:
    def __init__(self):
        # Configuração da interface
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")
        
        self.root = ctk.CTk()
        self.root.title("🗺️ AutoSGM OCR Custom - Versão Corrigida")
        self.root.geometry("1400x900")
        self.root.resizable(True, True)
        
        # Inicializa sistema
        self.automation_system = SGMOcrCustomAutomation()
        self.processing_thread = None
        
        # Estado da aplicação
        self.selected_folder = ""
        self.image_files = []
        self.current_image_index = 0
        self.preview_images = []
        self.loading_images = False
        
        # Configuração da interface
        self.setup_ui()
        
        # Carrega configurações salvas
        self.load_settings()
        
        # Verifica se há mapeamento de campos
        self.check_field_mapping()
        
    def setup_ui(self):
        """Configura a interface gráfica principal"""
        
        # Container principal com abas
        tabview = ctk.CTkTabview(self.root)
        tabview.pack(fill="both", expand=True, padx=10, pady=10)
        
        # Aba Principal
        self.main_tab = tabview.add("🏠 Principal")
        self.setup_main_tab(self.main_tab)
        
        # Aba de Mapeamento
        self.mapping_tab = tabview.add("🗺️ Mapeamento")
        self.setup_mapping_tab(self.mapping_tab)
        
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
        """Configura a aba principal"""
        
        # Frame principal
        main_frame = ctk.CTkFrame(parent, corner_radius=10)
        main_frame.pack(pady=10, padx=10, fill="both", expand=True)
        
        # Título
        title_label = ctk.CTkLabel(
            main_frame, 
            text="🗺️ AutoSGM OCR Custom - Versão Corrigida",
            font=ctk.CTkFont(size=22, weight="bold")
        )
        title_label.pack(pady=15)
        
        # Frame de status do mapeamento
        mapping_status_frame = ctk.CTkFrame(main_frame, corner_radius=5)
        mapping_status_frame.pack(pady=10, padx=20, fill="x")
        
        self.mapping_status_label = ctk.CTkLabel(
            mapping_status_frame, 
            text="🔍 Verificando mapeamento de campos...",
            font=ctk.CTkFont(size=14)
        )
        self.mapping_status_label.pack(pady=10)
        
        # Frame de seleção de pasta
        folder_frame = ctk.CTkFrame(main_frame, corner_radius=5)
        folder_frame.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkLabel(folder_frame, text="📁 Pasta de Imagens:", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=5)
        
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
        
        # Frame de configurações rápidas
        quick_config_frame = ctk.CTkFrame(main_frame, corner_radius=5)
        quick_config_frame.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkLabel(quick_config_frame, text="⚡ Configurações Rápidas:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=5)
        
        config_row1 = ctk.CTkFrame(quick_config_frame)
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
            text="▶️ Iniciar Processamento",
            command=self.start_processing,
            width=200,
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
            text="🧪 Testar Mapeamento",
            command=self.test_field_mapping,
            width=180,
            height=40
        )
        self.test_mapping_btn.pack(side="left", padx=10)
        
        self.preview_btn = ctk.CTkButton(
            button_frame,
            text="👁️ Pré-visualizar OCR",
            command=self.preview_ocr,
            width=180,
            height=40
        )
        self.preview_btn.pack(side="left", padx=10)
        
        # Frame de status e progresso
        status_frame = ctk.CTkFrame(main_frame, corner_radius=5)
        status_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        ctk.CTkLabel(status_frame, text="📊 Status do Processamento:", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=5)
        
        # Progresso
        self.progress_bar = ctk.CTkProgressBar(status_frame)
        self.progress_bar.pack(pady=10, padx=10, fill="x")
        self.progress_bar.set(0)
        
        # Contador
        self.counter_label = ctk.CTkLabel(status_frame, text="Imagens processadas: 0/0")
        self.counter_label.pack(pady=5)
        
        # Área de log
        log_frame = ctk.CTkFrame(status_frame)
        log_frame.pack(pady=10, padx=10, fill="both", expand=True)
        
        ctk.CTkLabel(log_frame, text="📝 Log de Eventos:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=5)
        
        self.log_text = ctk.CTkTextbox(log_frame, height=200)
        self.log_text.pack(pady=5, padx=5, fill="both", expand=True)
        
        # Scrollbar para o log
        log_scrollbar = ctk.CTkScrollbar(log_frame, command=self.log_text.yview)
        log_scrollbar.pack(side="right", fill="y")
        self.log_text.configure(yscrollcommand=log_scrollbar.set)
        
    def setup_mapping_tab(self, parent):
        """Configura a aba de mapeamento"""
        
        # Frame de mapeamento
        mapping_frame = ctk.CTkFrame(parent, corner_radius=10)
        mapping_frame.pack(pady=10, padx=10, fill="both", expand=True)
        
        ctk.CTkLabel(mapping_frame, text="🗺️ Mapeamento de Campos do SGM", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        
        # Frame de informações
        info_frame = ctk.CTkFrame(mapping_frame, corner_radius=5)
        info_frame.pack(pady=10, padx=20, fill="x")
        
        info_text = """
        O mapeamento de campos permite definir exatamente onde cada informação será inserida no SGM.
        
        📋 Passos para configurar:
        1. Abra o SGM e vá até a tela de cadastro
        2. Clique em "🗺️ Abrir Mapeador de Campos"
        3. Para cada campo, digite o nome e capture a coordenada
        4. Salve o mapeamento e volte para usar na automação
        """
        
        info_label = ctk.CTkLabel(info_frame, text=info_text.strip(), justify="left")
        info_label.pack(pady=10, padx=10)
        
        # Frame de ações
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
        
        self.test_mapping_btn_tab = ctk.CTkButton(
            button_frame,
            text="🧪 Testar Mapeamento Atual",
            command=self.test_field_mapping,
            width=200,
            height=40
        )
        self.test_mapping_btn_tab.pack(side="left", padx=10)
        
        self.load_mapping_btn = ctk.CTkButton(
            button_frame,
            text="📂 Carregar Mapeamento",
            command=self.load_field_mapping,
            width=200,
            height=40
        )
        self.load_mapping_btn.pack(side="left", padx=10)
        
        # Frame de lista de campos
        list_frame = ctk.CTkFrame(mapping_frame, corner_radius=5)
        list_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        ctk.CTkLabel(list_frame, text="📋 Campos Mapeados:", font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)
        
        # Treeview para campos
        self.field_tree = ttk.Treeview(list_frame, columns=("Campo", "X", "Y", "Tipo"), show="headings", height=10)
        
        for col in ["Campo", "X", "Y", "Tipo"]:
            self.field_tree.heading(col, text=col)
            self.field_tree.column(col, width=150)
        
        # Scrollbar
        field_scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.field_tree.yview)
        self.field_tree.configure(yscrollcommand=field_scrollbar.set)
        
        self.field_tree.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        field_scrollbar.pack(side="right", fill="y", pady=10)
        
        # Atualiza lista inicial
        self.update_field_list()
        
    def setup_config_tab(self, parent):
        """Configura a aba de configuração"""
        
        # Frame de configuração
        config_frame = ctk.CTkFrame(parent, corner_radius=10)
        config_frame.pack(pady=10, padx=10, fill="both", expand=True)
        
        ctk.CTkLabel(config_frame, text="⚙️ Configurações do Sistema", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        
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
        """Configura a aba de histórico"""
        
        # Frame de histórico
        history_frame = ctk.CTkFrame(parent, corner_radius=10)
        history_frame.pack(pady=10, padx=10, fill="both", expand=True)
        
        ctk.CTkLabel(history_frame, text="📊 Histórico de Processamentos", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        
        # Frame de filtros
        filter_frame = ctk.CTkFrame(history_frame, corner_radius=5)
        filter_frame.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkLabel(filter_frame, text="🔍 Filtros:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=5)
        
        filter_button_frame = ctk.CTkFrame(filter_frame)
        filter_button_frame.pack(pady=5)
        
        self.refresh_history_btn = ctk.CTkButton(
            filter_button_frame,
            text="🔄 Atualizar",
            command=self.refresh_history,
            width=120
        )
        self.refresh_history_btn.pack(side="left", padx=5)
        
        self.export_history_btn = ctk.CTkButton(
            filter_button_frame,
            text="📤 Exportar CSV",
            command=self.export_history,
            width=120
        )
        self.export_history_btn.pack(side="left", padx=5)
        
        self.clear_history_btn = ctk.CTkButton(
            filter_button_frame,
            text="🗑️ Limpar Histórico",
            command=self.clear_history,
            width=120
        )
        self.clear_history_btn.pack(side="left", padx=5)
        
        # Tabela de histórico
        table_frame = ctk.CTkFrame(history_frame, corner_radius=5)
        table_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        # Cria treeview para histórico
        self.history_tree = ttk.Treeview(table_frame, columns=("Data", "Arquivo", "Status", "CPF", "Nome", "Campos"), show="headings")
        self.history_tree.heading("Data", text="Data/Hora")
        self.history_tree.heading("Arquivo", text="Arquivo")
        self.history_tree.heading("Status", text="Status")
        self.history_tree.heading("CPF", text="CPF")
        self.history_tree.heading("Nome", text="Nome")
        self.history_tree.heading("Campos", text="Campos Preenchidos")
        
        # Configura colunas
        self.history_tree.column("Data", width=150)
        self.history_tree.column("Arquivo", width=200)
        self.history_tree.column("Status", width=100)
        self.history_tree.column("CPF", width=120)
        self.history_tree.column("Nome", width=150)
        self.history_tree.column("Campos", width=200)
        
        # Scrollbar
        history_scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=history_scrollbar.set)
        
        self.history_tree.pack(side="left", fill="both", expand=True)
        history_scrollbar.pack(side="right", fill="y")
        
        # Carrega histórico inicial
        self.refresh_history()
        
    def setup_preview_tab(self, parent):
        """Configura a aba de visualização"""
        
        # Frame de visualização
        preview_frame = ctk.CTkFrame(parent, corner_radius=10)
        preview_frame.pack(pady=10, padx=10, fill="both", expand=True)
        
        ctk.CTkLabel(preview_frame, text="👁️ Visualização de Imagens e OCR", font=ctk.CTkFont(size=20, weight="bold")).pack(pady=20)
        
        # Frame de controle de visualização
        preview_control_frame = ctk.CTkFrame(preview_frame, corner_radius=5)
        preview_control_frame.pack(pady=10, padx=20, fill="x")
        
        ctk.CTkLabel(preview_control_frame, text="🖼️ Controle de Visualização:", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=5)
        
        nav_frame = ctk.CTkFrame(preview_control_frame)
        nav_frame.pack(pady=5)
        
        self.prev_image_btn = ctk.CTkButton(
            nav_frame,
            text="⬅️ Anterior",
            command=self.prev_image,
            width=100
        )
        self.prev_image_btn.pack(side="left", padx=5)
        
        self.image_counter_label = ctk.CTkLabel(nav_frame, text="Imagem: 0/0")
        self.image_counter_label.pack(side="left", padx=20)
        
        self.next_image_btn = ctk.CTkButton(
            nav_frame,
            text="Próxima ➡️",
            command=self.next_image,
            width=100
        )
        self.next_image_btn.pack(side="left", padx=5)
        
        self.extract_ocr_btn = ctk.CTkButton(
            nav_frame,
            text="🔍 Extrair OCR",
            command=self.extract_current_ocr,
            width=120
        )
        self.extract_ocr_btn.pack(side="left", padx=20)
        
        # Frame de conteúdo
        content_frame = ctk.CTkFrame(preview_frame, corner_radius=5)
        content_frame.pack(pady=10, padx=20, fill="both", expand=True)
        
        # Frame da imagem
        image_frame = ctk.CTkFrame(content_frame, corner_radius=5)
        image_frame.pack(side="left", pady=10, padx=10, fill="both", expand=True)
        
        ctk.CTkLabel(image_frame, text="📷 Imagem Original", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=5)
        
        self.image_label = ctk.CTkLabel(image_frame, text="Nenhuma imagem selecionada")
        self.image_label.pack(pady=10, padx=10, fill="both", expand=True)
        
        # Frame do OCR
        ocr_frame = ctk.CTkFrame(content_frame, corner_radius=5)
        ocr_frame.pack(side="right", pady=10, padx=10, fill="both", expand=True)
        
        ctk.CTkLabel(ocr_frame, text="📝 Dados Extraídos (OCR)", font=ctk.CTkFont(size=14, weight="bold")).pack(pady=5)
        
        self.ocr_text = ctk.CTkTextbox(ocr_frame, height=400)
        self.ocr_text.pack(pady=10, padx=10, fill="both", expand=True)
        
    def browse_folder_threaded(self):
        """Abre diálogo para selecionar pasta de imagens (threaded)"""
        def browse_worker():
            try:
                folder_path = filedialog.askdirectory(title="Selecione a pasta com as imagens")
                if folder_path:
                    self.selected_folder = folder_path
                    self.root.after(0, lambda: self.folder_path_var.set(folder_path))
                    self.root.after(0, lambda: self.log_message(f"📁 Pasta selecionada: {folder_path}"))
                    self.root.after(0, self.refresh_image_list_threaded)
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"❌ Erro ao selecionar pasta: {e}"))
        
        threading.Thread(target=browse_worker, daemon=True).start()
    
    def refresh_image_list_threaded(self):
        """Atualiza lista de imagens da pasta selecionada (threaded)"""
        if not self.selected_folder:
            return
        
        def refresh_worker():
            try:
                # Mostra status de carregamento
                self.root.after(0, lambda: self.info_label.configure(text="🔄 Procurando imagens..."))
                self.root.after(0, lambda: self.root.update_idletasks())
                
                # Obtém lista de imagens
                self.image_files = self.automation_system.get_image_files(self.selected_folder)
                self.current_image_index = 0
                
                if self.image_files:
                    self.root.after(0, lambda: self.info_label.configure(text=f"📁 Encontradas {len(self.image_files)} imagens na pasta"))
                    self.root.after(0, lambda: self.log_message(f"📁 {len(self.image_files)} imagens encontradas"))
                    
                    # Carrega primeira imagem com delay
                    self.root.after(100, self.load_current_image_safe)
                else:
                    self.root.after(0, lambda: self.info_label.configure(text="Nenhuma imagem encontrada na pasta"))
                    self.root.after(0, lambda: self.log_message("⚠️ Nenhuma imagem encontrada na pasta selecionada"))
                    self.root.after(0, lambda: self.image_label.configure(text="Nenhuma imagem encontrada"))
                    self.root.after(0, lambda: self.image_counter_label.configure(text="Imagem: 0/0"))
                    
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"❌ Erro ao listar imagens: {e}"))
                self.root.after(0, lambda: self.info_label.configure(text="Erro ao listar imagens"))
                self.root.after(0, lambda: self.image_label.configure(text="❌ Erro ao carregar pasta"))
        
        threading.Thread(target=refresh_worker, daemon=True).start()
    
    def load_current_image_safe(self):
        """Carrega imagem atual de forma segura"""
        if not self.image_files or self.current_image_index >= len(self.image_files):
            return
        
        def load_worker():
            try:
                image_path = self.image_files[self.current_image_index]
                
                # Verifica se o arquivo existe
                if not os.path.exists(image_path):
                    self.root.after(0, lambda: self.log_message(f"⚠️ Arquivo não encontrado: {image_path}"))
                    return
                
                # Mostra status de carregamento
                self.root.after(0, lambda: self.image_label.configure(text="🔄 Carregando imagem..."))
                
                # Carrega imagem com tratamento de erro
                try:
                    image = Image.open(image_path)
                    
                    # Verifica se a imagem é válida
                    if image.size[0] <= 0 or image.size[1] <= 0:
                        self.root.after(0, lambda: self.log_message(f"⚠️ Imagem inválida: {image_path}"))
                        return
                    
                    # Converte para RGB se necessário
                    if image.mode not in ('RGB', 'RGBA'):
                        image = image.convert('RGB')
                    
                    # Redimensiona com otimização
                    max_size = 400
                    image.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)
                    
                    # Cria PhotoImage
                    photo = ImageTk.PhotoImage(image)
                    
                    # Atualiza interface
                    self.root.after(0, lambda: self.update_image_display(photo, image_path))
                    
                except Exception as img_error:
                    self.root.after(0, lambda: self.log_message(f"⚠️ Erro ao processar imagem {os.path.basename(image_path)}: {img_error}"))
                    self.root.after(0, lambda: self.image_label.configure(text=f"❌ Erro na imagem\n{os.path.basename(image_path)}"))
                
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"❌ Erro ao carregar imagem: {e}"))
                self.root.after(0, lambda: self.image_label.configure(text="❌ Erro ao carregar imagem"))
        
        threading.Thread(target=load_worker, daemon=True).start()
    
    def update_image_display(self, photo, image_path):
        """Atualiza display da imagem"""
        try:
            self.image_label.configure(image=photo, text="")
            self.image_label.image = photo  # Mantém referência
            
            # Atualiza contador
            self.image_counter_label.configure(
                text=f"Imagem: {self.current_image_index + 1}/{len(self.image_files)}"
            )
            
            # Limpa OCR anterior
            self.ocr_text.delete("1.0", "end")
            
        except Exception as e:
            self.log_message(f"❌ Erro ao atualizar display: {e}")
    
    def prev_image(self):
        """Navega para imagem anterior"""
        if self.current_image_index > 0:
            self.current_image_index -= 1
            self.load_current_image_safe()
    
    def next_image(self):
        """Navega para próxima imagem"""
        if self.current_image_index < len(self.image_files) - 1:
            self.current_image_index += 1
            self.load_current_image_safe()
    
    def extract_current_ocr(self):
        """Extrai OCR da imagem atual"""
        if not self.image_files:
            return
        
        def ocr_worker():
            try:
                image_path = self.image_files[self.current_image_index]
                self.root.after(0, lambda: self.log_message(f"🔍 Extraindo OCR de: {os.path.basename(image_path)}"))
                
                # Extrai dados
                data = self.automation_system.ocr_processor.process_image(image_path)
                
                # Mostra dados extraídos
                self.root.after(0, lambda: self.ocr_text.delete("1.0", "end"))
                self.root.after(0, lambda: self.ocr_text.insert("1.0", json.dumps(data, indent=2, ensure_ascii=False)))
                
                # Mostra campos mapeáveis
                mapeable_fields = self.automation_system.get_mapeable_fields(data)
                if mapeable_fields:
                    self.root.after(0, lambda: self.ocr_text.insert("end", f"\n\n🗺️ Campos que serão preenchidos: {', '.join(mapeable_fields)}"))
                
                self.root.after(0, lambda: self.log_message(f"✅ OCR extraído: {len(data)} campos"))
                
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"❌ Erro na extração OCR: {e}"))
        
        threading.Thread(target=ocr_worker, daemon=True).start()
    
    def preview_ocr(self):
        """Abre diálogo de pré-visualização OCR"""
        if not self.image_files:
            messagebox.showwarning("Aviso", "Selecione uma pasta com imagens primeiro!")
            return
        
        # Muda para aba de visualização
        self.root.after(100, lambda: self.root.nametowidget(self.root.winfo_children()[0].winfo_children()[0]).set("👁️ Visualização"))
    
    def check_field_mapping(self):
        """Verifica se há mapeamento de campos"""
        try:
            selenium_file = "sgm_field_mapping_selenium.json"
            standard_file = "sgm_field_mapping.json"
            
            mapping_type = ""
            field_count = 0
            
            if os.path.exists(selenium_file):
                with open(selenium_file, 'r', encoding='utf-8') as f:
                    selenium_mapping = json.load(f)
                    field_count = len(selenium_mapping)
                    mapping_type = "Selenium"
            elif os.path.exists(standard_file):
                with open(standard_file, 'r', encoding='utf-8') as f:
                    standard_mapping = json.load(f)
                    field_count = len(standard_mapping)
                    mapping_type = "Padrão"
            
            if field_count > 0:
                self.mapping_status_label.configure(
                    text=f"✅ {field_count} campos mapeados ({mapping_type})",
                    text_color="green"
                )
                self.update_field_list()
            else:
                self.mapping_status_label.configure(
                    text="⚠️ Nenhum campo mapeado. Use a aba '🗺️ Mapeamento' para configurar.",
                    text_color="orange"
                )
        except Exception as e:
            self.mapping_status_label.configure(
                text=f"❌ Erro ao verificar mapeamento: {e}",
                text_color="red"
            )
    
    def update_field_list(self):
        """Atualiza lista de campos mapeados"""
        try:
            # Limpa árvore
            for item in self.field_tree.get_children():
                self.field_tree.delete(item)
            
            # Adiciona campos
            for field_name, field_data in self.automation_system.sgm_automator.field_mapping.items():
                values = (
                    field_name,
                    field_data.get('x', 0),
                    field_data.get('y', 0),
                    field_data.get('type', 'click')
                )
                self.field_tree.insert("", "end", values=values)
                
        except Exception as e:
            self.log_message(f"❌ Erro ao atualizar lista de campos: {e}")
    
    def open_selenium_mapper(self):
        """Abre o mapeador de campos Selenium"""
        try:
            # Executa o mapeador Selenium em processo separado
            subprocess.Popen(["py", "field_mapper_selenium.py"])
            self.log_message("🎯 Mapeador Selenium aberto")
            messagebox.showinfo(
                "Mapeador Selenium", 
                "Mapeador Selenium aberto!\n\n"
                "🎯 MODO SELENIUM:\n"
                "1. Digite o nome do campo\n"
                "2. Configure a duração (5-60 segundos)\n"
                "3. Clique START\n"
                "4. Mova o mouse sobre o campo\n"
                "5. Clique STOP ou aguarde o tempo\n"
                "6. Use as ferramentas de análise\n"
                "7. Salve o mapeamento\n\n"
                "Após mapear, volte aqui para usar na automação."
            )
            
        except Exception as e:
            self.log_message(f"❌ Erro ao abrir mapeador Selenium: {e}")
            messagebox.showerror("Erro", f"Erro ao abrir mapeador Selenium: {e}")
    
    def open_field_mapper(self):
        """Abre o mapeador de campos"""
        try:
            # Executa o mapeador em processo separado
            subprocess.Popen(["py", "field_mapper.py"])
            self.log_message("🗺️ Mapeador de campos aberto")
            messagebox.showinfo("Mapeador", "Mapeador de campos aberto!\n\nApós mapear os campos, salve o arquivo e volte aqui para usar na automação.")
            
        except Exception as e:
            self.log_message(f"❌ Erro ao abrir mapeador: {e}")
            messagebox.showerror("Erro", f"Erro ao abrir mapeador: {e}")
    
    def test_field_mapping(self):
        """Testa o mapeamento de campos"""
        try:
            if not self.automation_system.sgm_automator.field_mapping:
                messagebox.showwarning("Aviso", "Nenhum campo mapeado para testar!")
                return
            
            self.log_message("🧪 Testando mapeamento de campos...")
            
            # Mostra instruções
            result = messagebox.askyesno(
                "Testar Mapeamento",
                "O sistema irá testar cada campo mapeado clicando nas coordenadas definidas.\n\nCertifique-se de que o SGM está aberto na tela de cadastro.\n\nDeseja continuar?"
            )
            
            if not result:
                return
            
            # Testa em thread separada
            test_thread = threading.Thread(target=self.run_field_test, daemon=True)
            test_thread.start()
            
        except Exception as e:
            self.log_message(f"❌ Erro ao testar mapeamento: {e}")
            messagebox.showerror("Erro", f"Erro ao testar mapeamento: {e}")
    
    def run_field_test(self):
        """Executa o teste de campos em thread separada"""
        try:
            results = self.automation_system.test_field_mapping()
            
            success_count = sum(1 for success in results.values() if success)
            total_count = len(results)
            
            self.root.after(0, lambda: self.log_message(f"🧪 Teste concluído: {success_count}/{total_count} campos funcionaram"))
            
            if success_count == total_count:
                self.root.after(0, lambda: messagebox.showinfo("Sucesso", f"Todos os {total_count} campos foram testados com sucesso!"))
            else:
                failed_fields = [field for field, success in results.items() if not success]
                self.root.after(0, lambda: messagebox.showwarning(
                    "Atenção", 
                    f"{success_count}/{total_count} campos funcionaram.\n\nCampos com problemas:\n{', '.join(failed_fields)}"
                ))
                
        except Exception as e:
            self.root.after(0, lambda: self.log_message(f"❌ Erro no teste: {e}"))
    
    def load_field_mapping(self):
        """Carrega mapeamento de campos de arquivo"""
        try:
            filename = filedialog.askopenfilename(
                title="Selecione o arquivo de mapeamento",
                filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
            )
            
            if filename:
                # Copia para o local padrão
                import shutil
                shutil.copy(filename, "sgm_field_mapping.json")
                
                # Recarrega o sistema
                self.automation_system.sgm_automator.load_field_mapping()
                
                # Atualiza interface
                self.check_field_mapping()
                self.update_field_list()
                
                self.log_message(f"📂 Mapeamento carregado: {filename}")
                messagebox.showinfo("Sucesso", "Mapeamento de campos carregado com sucesso!")
                
        except Exception as e:
            self.log_message(f"❌ Erro ao carregar mapeamento: {e}")
            messagebox.showerror("Erro", f"Erro ao carregar mapeamento: {e}")
    
    def start_processing(self):
        """Inicia o processamento das imagens"""
        if not self.selected_folder:
            messagebox.showerror("Erro", "Selecione uma pasta com imagens primeiro!")
            return
        
        if not self.image_files:
            messagebox.showerror("Erro", "Nenhuma imagem encontrada na pasta selecionada!")
            return
        
        if not self.automation_system.sgm_automator.field_mapping:
            messagebox.showerror("Erro", "Nenhum campo mapeado encontrado! Use a aba '🗺️ Mapeamento' para configurar.")
            return
        
        # Atualiza configurações
        self.update_automation_settings()
        
        # Desabilita controles
        self.start_btn.configure(state="disabled")
        self.stop_btn.configure(state="normal")
        self.browse_folder_btn.configure(state="disabled")
        
        # Inicia processamento em thread separada
        self.processing_thread = threading.Thread(
            target=self.run_processing,
            daemon=True
        )
        self.processing_thread.start()
        
        self.log_message("🚀 Iniciando processamento de imagens...")
    
    def stop_processing(self):
        """Para o processamento"""
        self.automation_system.stop_processing()
        self.log_message("⏹️ Processamento interrompido pelo usuário")
        
        # Reabilita controles
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.browse_folder_btn.configure(state="normal")
    
    def run_processing(self):
        """Executa o processamento (em thread separada)"""
        try:
            # Atualiza progresso
            total_images = len(self.image_files)
            
            def update_progress(current):
                progress = current / total_images if total_images > 0 else 0
                self.progress_bar.set(progress)
                self.counter_label.configure(text=f"Imagens processadas: {current}/{total_images}")
                self.root.update_idletasks()
            
            # Processa imagens
            stats = self.automation_system.process_image_folder(
                self.selected_folder,
                False  # Sem correção manual por enquanto
            )
            
            # Atualiza UI com resultados
            update_progress(stats['processed_success'] + stats['processed_error'])
            
            self.log_message(f"✅ Processamento concluído!")
            self.log_message(f"📊 Sucesso: {stats['processed_success']}")
            self.log_message(f"❌ Erros: {stats['processed_error']}")
            self.log_message(f"📝 Cadastros SGM: {stats['sgm_success']}")
            
            # Atualiza histórico
            self.refresh_history()
            
        except Exception as e:
            self.log_message(f"❌ Erro no processamento: {e}")
            logging.error(f"Erro no processamento: {e}", exc_info=True)
        
        finally:
            # Reabilita controles
            self.root.after(0, self.reset_controls)
    
    def reset_controls(self):
        """Reinicia os controles da interface"""
        self.start_btn.configure(state="normal")
        self.stop_btn.configure(state="disabled")
        self.browse_folder_btn.configure(state="normal")
        self.progress_bar.set(0)
    
    def update_automation_settings(self):
        """Atualiza configurações do sistema de automação"""
        try:
            self.automation_system.delay_between_actions = float(self.delay_actions_var.get())
            self.automation_system.delay_between_images = float(self.delay_images_var.get())
            self.automation_system.save_screenshots = self.save_screenshots_var.get()
            
        except ValueError as e:
            messagebox.showerror("Erro", f"Valores inválidos nas configurações: {e}")
    
    def refresh_history(self):
        """Atualiza histórico do banco de dados"""
        try:
            # Limpa árvore
            for item in self.history_tree.get_children():
                self.history_tree.delete(item)
            
            # Conecta ao banco
            conn = sqlite3.connect(self.automation_system.db_path)
            cursor = conn.cursor()
            
            # Busca registros
            cursor.execute('''
                SELECT data_processamento, arquivo_imagem, status, cpf, nome, campos_preenchidos 
                FROM processamentos 
                ORDER BY data_processamento DESC 
                LIMIT 100
            ''')
            
            # Insere na árvore
            for row in cursor.fetchall():
                self.history_tree.insert("", "end", values=row)
            
            conn.close()
            
        except Exception as e:
            self.log_message(f"❌ Erro ao carregar histórico: {e}")
    
    def export_history(self):
        """Exporta histórico para CSV"""
        try:
            from datetime import datetime
            import csv
            
            filename = filedialog.asksaveasfilename(
                defaultextension=".csv",
                filetypes=[("CSV files", "*.csv"), ("All files", "*.*")],
                initialfile=f"sgm_history_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
            )
            
            if filename:
                conn = sqlite3.connect(self.automation_system.db_path)
                cursor = conn.cursor()
                
                cursor.execute('''
                    SELECT data_processamento, arquivo_imagem, status, cpf, nome, campos_preenchidos, dados_extraidos, mensagem
                    FROM processamentos 
                    ORDER BY data_processamento DESC
                ''')
                
                with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
                    writer = csv.writer(csvfile)
                    writer.writerow(['Data', 'Arquivo', 'Status', 'CPF', 'Nome', 'Campos Preenchidos', 'Dados', 'Mensagem'])
                    writer.writerows(cursor.fetchall())
                
                conn.close()
                self.log_message(f"📤 Histórico exportado: {filename}")
                messagebox.showinfo("Sucesso", f"Histórico exportado para:\n{filename}")
                
        except Exception as e:
            self.log_message(f"❌ Erro ao exportar histórico: {e}")
            messagebox.showerror("Erro", f"Erro ao exportar histórico: {e}")
    
    def clear_history(self):
        """Limpa histórico do banco de dados"""
        if messagebox.askyesno("Confirmar", "Deseja limpar todo o histórico? Esta ação não pode ser desfeita."):
            try:
                conn = sqlite3.connect(self.automation_system.db_path)
                cursor = conn.cursor()
                cursor.execute("DELETE FROM processamentos")
                conn.commit()
                conn.close()
                
                self.refresh_history()
                self.log_message("🗑️ Histórico limpo com sucesso")
                messagebox.showinfo("Sucesso", "Histórico limpo com sucesso!")
                
            except Exception as e:
                self.log_message(f"❌ Erro ao limpar histórico: {e}")
                messagebox.showerror("Erro", f"Erro ao limpar histórico: {e}")
    
    def save_settings(self):
        """Salva configurações atuais"""
        try:
            settings = {
                'sgm_window_title': self.sgm_window_title_var.get(),
                'delay_actions': self.delay_actions_var.get(),
                'delay_images': self.delay_images_var.get(),
                'save_screenshots': self.save_screenshots_var.get(),
                'last_folder': self.selected_folder
            }
            
            with open('settings_custom_fixed.json', 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=2, ensure_ascii=False)
            
            self.log_message("💾 Configurações salvas com sucesso")
            messagebox.showinfo("Sucesso", "Configurações salvas com sucesso!")
            
        except Exception as e:
            self.log_message(f"❌ Erro ao salvar configurações: {e}")
            messagebox.showerror("Erro", f"Erro ao salvar configurações: {e}")
    
    def load_settings(self):
        """Carrega configurações salvas"""
        try:
            if os.path.exists('settings_custom_fixed.json'):
                with open('settings_custom_fixed.json', 'r', encoding='utf-8') as f:
                    settings = json.load(f)
                
                # Aplica configurações
                self.sgm_window_title_var.set(settings.get('sgm_window_title', 'SGM - Sistema de Gestão Municipal'))
                self.delay_actions_var.set(settings.get('delay_actions', '2.0'))
                self.delay_images_var.set(settings.get('delay_images', '3.0'))
                self.save_screenshots_var.set(settings.get('save_screenshots', True))
                
                if settings.get('last_folder'):
                    self.selected_folder = settings['last_folder']
                    self.folder_path_var.set(self.selected_folder)
                    self.refresh_image_list_threaded()
                
                self.log_message("📂 Configurações carregadas com sucesso")
                
        except Exception as e:
            self.log_message(f"⚠️ Erro ao carregar configurações: {e}")
    
    def reset_settings(self):
        """Restaura configurações padrão"""
        if messagebox.askyesno("Confirmar", "Deseja restaurar as configurações padrão?"):
            self.sgm_window_title_var.set("SGM - Sistema de Gestão Municipal")
            self.delay_actions_var.set("2.0")
            self.delay_images_var.set("3.0")
            self.save_screenshots_var.set(True)
            
            self.log_message("🔄 Configurações restauradas para o padrão")
            messagebox.showinfo("Sucesso", "Configurações restauradas para o padrão!")
    
    def log_message(self, message):
        """Adiciona mensagem na área de log"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.log_text.insert("end", f"[{timestamp}] {message}\n")
        self.log_text.see("end")
        self.root.update_idletasks()
    
    def run(self):
        """Inicia a aplicação"""
        self.root.mainloop()

if __name__ == "__main__":
    app = AutoSGMCustomFixedApp()
    app.run()
