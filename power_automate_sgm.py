#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Power Automate SGM - Sistema de Automação Visual
Interface idêntica ao Power Automate da Microsoft com processamento de imagens integrado
"""

import customtkinter as ctk
import tkinter as tk
from tkinter import messagebox, filedialog, ttk
import threading
import logging
import json
import os
from datetime import datetime
from pathlib import Path
import sqlite3
import subprocess
from PIL import Image, ImageTk
import cv2
import numpy as np
from typing import Dict, List, Optional, Any, Callable
import time

# Importações do sistema SGM
from medical_ocr_processor import MedicalOCRProcessor
from sgm_medical_automation import SGMMedicalAutomation

# Configuração de logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler('logs/power_automate_sgm.log', encoding='utf-8'),
        logging.StreamHandler()
    ]
)

class FlowNode:
    """Nó de fluxo do Power Automate"""
    def __init__(self, node_type: str, name: str, x: int, y: int, config: Dict = None):
        self.id = f"node_{int(time.time() * 1000)}"
        self.type = node_type
        self.name = name
        self.x = x
        self.y = y
        self.config = config or {}
        self.inputs = []
        self.outputs = []
        self.status = "idle"  # idle, running, success, error
        self.result = None
        
class Connection:
    """Conexão entre nós do fluxo"""
    def __init__(self, from_node: FlowNode, to_node: FlowNode):
        self.from_node = from_node
        self.to_node = to_node
        self.id = f"conn_{from_node.id}_{to_node.id}"

class PowerAutomateSGM:
    """Sistema Power Automate para SGM"""
    
    def __init__(self):
        # Configuração da interface
        ctk.set_appearance_mode("light")
        ctk.set_default_color_theme("blue")
        
        self.root = ctk.CTk()
        self.root.title("Power Automate SGM - Microsoft Style Automation")
        self.root.geometry("1600x1000")
        self.root.resizable(True, True)
        
        # Estado do sistema
        self.flows = []
        self.current_flow = None
        self.nodes = []
        self.connections = []
        self.selected_node = None
        self.dragging_node = None
        self.drag_offset = (0, 0)
        self.running_flow = False
        
        # Componentes do sistema
        self.ocr_processor = MedicalOCRProcessor(use_easyocr=True)
        self.sgm_automation = SGMMedicalAutomation()
        
        # Configuração da interface
        self.setup_ui()
        
        # Carrega fluxos salvos
        self.load_flows()
        
        # Cria fluxo padrão se não existir
        if not self.flows:
            self.create_default_flow()
    
    def setup_ui(self):
        """Configura interface Power Automate style"""
        
        # Frame principal com menu lateral
        main_container = ctk.CTkFrame(self.root)
        main_container.pack(fill="both", expand=True)
        
        # Menu lateral esquerdo (Power Automate style)
        self.setup_left_sidebar(main_container)
        
        # Área central de fluxo
        self.setup_flow_canvas(main_container)
        
        # Painel direito de propriedades
        self.setup_right_sidebar(main_container)
        
        # Barra superior
        self.setup_top_bar()
        
    def setup_left_sidebar(self, parent):
        """Configura menu lateral esquerdo"""
        
        sidebar = ctk.CTkFrame(parent, width=300, corner_radius=0)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)
        
        # Logo e título
        logo_frame = ctk.CTkFrame(sidebar, height=80)
        logo_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(logo_frame, text="⚡ Power Automate", 
                    font=ctk.CTkFont(size=20, weight="bold")).pack(pady=5)
        ctk.CTkLabel(logo_frame, text="SGM Integration", 
                    font=ctk.CTkFont(size=12)).pack()
        
        # Seção de fluxos
        flows_frame = ctk.CTkFrame(sidebar)
        flows_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(flows_frame, text="🔄 Meus Fluxos", 
                    font=ctk.CTkFont(size=14, weight="bold")).pack(pady=5)
        
        # Lista de fluxos
        self.flows_listbox = tk.Listbox(flows_frame, height=8)
        self.flows_listbox.pack(fill="x", padx=5, pady=5)
        self.flows_listbox.bind('<<ListboxSelect>>', self.on_flow_select)
        
        # Botões de fluxo
        flow_buttons_frame = ctk.CTkFrame(flows_frame)
        flow_buttons_frame.pack(fill="x", padx=5, pady=5)
        
        ctk.CTkButton(flow_buttons_frame, text="➕ Novo", 
                     command=self.new_flow, width=80).pack(side="left", padx=2)
        ctk.CTkButton(flow_buttons_frame, text="🗑️ Excluir", 
                     command=self.delete_flow, width=80).pack(side="left", padx=2)
        ctk.CTkButton(flow_buttons_frame, text="💾 Salvar", 
                     command=self.save_flow, width=80).pack(side="left", padx=2)
        
        # Seção de ações (Power Automate style)
        actions_frame = ctk.CTkFrame(sidebar)
        actions_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        ctk.CTkLabel(actions_frame, text="🎯 Ações Disponíveis", 
                    font=ctk.CTkFont(size=14, weight="bold")).pack(pady=5)
        
        # Scrollable frame para ações
        actions_scroll = ctk.CTkScrollableFrame(actions_frame, height=400)
        actions_scroll.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Categorias de ações
        self.setup_action_categories(actions_scroll)
        
    def setup_action_categories(self, parent):
        """Configura categorias de ações Power Automate style"""
        
        # Categoria: Gatilhos
        trigger_frame = ctk.CTkFrame(parent)
        trigger_frame.pack(fill="x", pady=2)
        
        ctk.CTkButton(trigger_frame, text="⚡ Gatilhos", 
                     command=lambda: self.toggle_category("triggers"),
                     fg_color="orange").pack(fill="x")
        
        self.triggers_frame = ctk.CTkFrame(parent)
        self.triggers_frame.pack(fill="x", pady=2)
        
        triggers = [
            ("📁 Arquivo Criado", "file_created"),
            ("⏰ Agendado", "scheduled"),
            ("🖼️ Imagem Processada", "image_processed"),
            ("🔔 Manual", "manual")
        ]
        
        for name, action_type in triggers:
            btn = ctk.CTkButton(self.triggers_frame, text=name, 
                               command=lambda t=action_type: self.add_node(t),
                               width=250, height=30)
            btn.pack(fill="x", padx=5, pady=1)
        
        # Categoria: Processamento
        process_frame = ctk.CTkFrame(parent)
        process_frame.pack(fill="x", pady=2)
        
        ctk.CTkButton(process_frame, text="🔄 Processamento", 
                     command=lambda: self.toggle_category("processing"),
                     fg_color="blue").pack(fill="x")
        
        self.processing_frame = ctk.CTkFrame(parent)
        self.processing_frame.pack(fill="x", pady=2)
        
        processing_actions = [
            ("🖼️ Ler Imagem", "read_image"),
            ("🏥 Extrair Dados Médicos", "extract_medical"),
            ("📝 Validar Dados", "validate_data"),
            ("🔄 Transformar", "transform")
        ]
        
        for name, action_type in processing_actions:
            btn = ctk.CTkButton(self.processing_frame, text=name, 
                               command=lambda t=action_type: self.add_node(t),
                               width=250, height=30)
            btn.pack(fill="x", padx=5, pady=1)
        
        # Categoria: SGM
        sgm_frame = ctk.CTkFrame(parent)
        sgm_frame.pack(fill="x", pady=2)
        
        ctk.CTkButton(sgm_frame, text="🏥 SGM", 
                     command=lambda: self.toggle_category("sgm"),
                     fg_color="green").pack(fill="x")
        
        self.sgm_frame = ctk.CTkFrame(parent)
        self.sgm_frame.pack(fill="x", pady=2)
        
        sgm_actions = [
            ("🔗 Conectar SGM", "connect_sgm"),
            ("📝 Preencher Formulário", "fill_form"),
            ("💾 Salvar Cadastro", "save_registration"),
            ("🧪 Testar Conexão", "test_connection")
        ]
        
        for name, action_type in sgm_actions:
            btn = ctk.CTkButton(self.sgm_frame, text=name, 
                               command=lambda t=action_type: self.add_node(t),
                               width=250, height=30)
            btn.pack(fill="x", padx=5, pady=1)
        
        # Categoria: Controle
        control_frame = ctk.CTkFrame(parent)
        control_frame.pack(fill="x", pady=2)
        
        ctk.CTkButton(control_frame, text="🎮 Controle", 
                     command=lambda: self.toggle_category("control"),
                     fg_color="purple").pack(fill="x")
        
        self.control_frame = ctk.CTkFrame(parent)
        self.control_frame.pack(fill="x", pady=2)
        
        control_actions = [
            ("⏸️ Esperar", "wait"),
            ("🔄 Repetir", "loop"),
            ("❓ Condição", "condition"),
            ("📧 Notificar", "notify")
        ]
        
        for name, action_type in control_actions:
            btn = ctk.CTkButton(self.control_frame, text=name, 
                               command=lambda t=action_type: self.add_node(t),
                               width=250, height=30)
            btn.pack(fill="x", padx=5, pady=1)
    
    def setup_flow_canvas(self, parent):
        """Configura canvas de fluxo Power Automate style"""
        
        canvas_frame = ctk.CTkFrame(parent)
        canvas_frame.pack(side="left", fill="both", expand=True)
        
        # Barra de ferramentas do canvas
        toolbar = ctk.CTkFrame(canvas_frame, height=50)
        toolbar.pack(fill="x", padx=5, pady=5)
        
        # Botões da toolbar
        ctk.CTkButton(toolbar, text="▶️ Executar", 
                     command=self.run_flow, fg_color="green").pack(side="left", padx=5)
        ctk.CTkButton(toolbar, text="⏹️ Parar", 
                     command=self.stop_flow, fg_color="red").pack(side="left", padx=5)
        ctk.CTkButton(toolbar, text="🔍 Validar", 
                     command=self.validate_flow).pack(side="left", padx=5)
        ctk.CTkButton(toolbar, text="📊 Estatísticas", 
                     command=self.show_statistics).pack(side="left", padx=5)
        
        # Zoom controls
        ctk.CTkLabel(toolbar, text="Zoom:").pack(side="right", padx=5)
        self.zoom_var = tk.StringVar(value="100%")
        zoom_combo = ctk.CTkComboBox(toolbar, variable=self.zoom_var, 
                                    values=["50%", "75%", "100%", "125%", "150%"],
                                    width=80)
        zoom_combo.pack(side="right", padx=5)
        zoom_combo.bind("<<ComboboxSelected>>", self.on_zoom_change)
        
        # Canvas principal
        self.canvas = tk.Canvas(canvas_frame, bg="white", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=5, pady=5)
        
        # Event bindings do canvas
        self.canvas.bind("<Button-1>", self.on_canvas_click)
        self.canvas.bind("<B1-Motion>", self.on_canvas_drag)
        self.canvas.bind("<ButtonRelease-1>", self.on_canvas_release)
        self.canvas.bind("<Button-3>", self.on_canvas_right_click)
        self.canvas.bind("<Configure>", self.on_canvas_resize)
        
        # Grid para alinhamento
        self.draw_grid()
    
    def setup_right_sidebar(self, parent):
        """Configura painel direito de propriedades"""
        
        sidebar = ctk.CTkFrame(parent, width=350, corner_radius=0)
        sidebar.pack(side="right", fill="y")
        sidebar.pack_propagate(False)
        
        # Título
        title_frame = ctk.CTkFrame(sidebar, height=50)
        title_frame.pack(fill="x", padx=10, pady=10)
        
        ctk.CTkLabel(title_frame, text="🔧 Propriedades", 
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=5)
        
        # Frame de propriedades do nó
        self.properties_frame = ctk.CTkScrollableFrame(sidebar, height=400)
        self.properties_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        # Frame de execução
        execution_frame = ctk.CTkFrame(sidebar)
        execution_frame.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(execution_frame, text="🚀 Execução", 
                    font=ctk.CTkFont(size=14, weight="bold")).pack(pady=5)
        
        # Status da execução
        self.execution_status = ctk.CTkLabel(execution_frame, text="⏸️ Pronto")
        self.execution_status.pack(pady=5)
        
        # Progresso
        self.execution_progress = ctk.CTkProgressBar(execution_frame)
        self.execution_progress.pack(fill="x", padx=10, pady=5)
        self.execution_progress.set(0)
        
        # Logs da execução
        logs_frame = ctk.CTkFrame(sidebar)
        logs_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        ctk.CTkLabel(logs_frame, text="📝 Logs", 
                    font=ctk.CTkFont(size=14, weight="bold")).pack(pady=5)
        
        self.logs_text = ctk.CTkTextbox(logs_frame, height=200)
        self.logs_text.pack(fill="both", expand=True, padx=5, pady=5)
    
    def setup_top_bar(self):
        """Configura barra superior"""
        
        top_bar = ctk.CTkFrame(self.root, height=60)
        top_bar.pack(fill="x", padx=10, pady=5)
        top_bar.pack_propagate(False)
        
        # Nome do fluxo atual
        self.flow_name_var = tk.StringVar(value="Novo Fluxo")
        flow_name_entry = ctk.CTkEntry(top_bar, textvariable=self.flow_name_var, 
                                      width=300, font=ctk.CTkFont(size=14))
        flow_name_entry.pack(side="left", padx=10, pady=10)
        
        # Botões de ação rápida
        ctk.CTkButton(top_bar, text="📤 Exportar", 
                     command=self.export_flow).pack(side="right", padx=5)
        ctk.CTkButton(top_bar, text="📥 Importar", 
                     command=self.import_flow).pack(side="right", padx=5)
        ctk.CTkButton(top_bar, text="🔄 Sincronizar", 
                     command=self.sync_flow).pack(side="right", padx=5)
        ctk.CTkButton(top_bar, text="⚙️ Configurações", 
                     command=self.open_settings).pack(side="right", padx=5)
    
    def draw_grid(self):
        """Desenha grade no canvas"""
        self.canvas.delete("grid")
        
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        
        if width <= 1 or height <= 1:
            self.root.after(100, self.draw_grid)
            return
        
        # Desenha linhas da grade
        grid_size = 20
        for i in range(0, width, grid_size):
            self.canvas.create_line(i, 0, i, height, fill="#f0f0f0", tags="grid")
        
        for i in range(0, height, grid_size):
            self.canvas.create_line(0, i, width, i, fill="#f0f0f0", tags="grid")
        
        # Move grade para trás
        self.canvas.tag_lower("grid")
    
    def toggle_category(self, category):
        """Expande/recolhe categoria de ações"""
        frames = {
            "triggers": self.triggers_frame,
            "processing": self.processing_frame,
            "sgm": self.sgm_frame,
            "control": self.control_frame
        }
        
        if category in frames:
            frame = frames[category]
            if frame.winfo_ismapped():
                frame.pack_forget()
            else:
                frame.pack(fill="x", pady=2)
    
    def add_node(self, node_type: str):
        """Adiciona nó ao fluxo"""
        if not self.current_flow:
            messagebox.showwarning("Aviso", "Selecione ou crie um fluxo primeiro!")
            return
        
        # Configuração base para cada tipo de nó
        node_configs = {
            "file_created": {"name": "Arquivo Criado", "icon": "📁"},
            "scheduled": {"name": "Agendado", "icon": "⏰"},
            "image_processed": {"name": "Imagem Processada", "icon": "🖼️"},
            "manual": {"name": "Manual", "icon": "🔔"},
            "read_image": {"name": "Ler Imagem", "icon": "🖼️"},
            "extract_medical": {"name": "Extrair Dados Médicos", "icon": "🏥"},
            "validate_data": {"name": "Validar Dados", "icon": "📝"},
            "transform": {"name": "Transformar", "icon": "🔄"},
            "connect_sgm": {"name": "Conectar SGM", "icon": "🔗"},
            "fill_form": {"name": "Preencher Formulário", "icon": "📝"},
            "save_registration": {"name": "Salvar Cadastro", "icon": "💾"},
            "test_connection": {"name": "Testar Conexão", "icon": "🧪"},
            "wait": {"name": "Esperar", "icon": "⏸️"},
            "loop": {"name": "Repetir", "icon": "🔄"},
            "condition": {"name": "Condição", "icon": "❓"},
            "notify": {"name": "Notificar", "icon": "📧"}
        }
        
        if node_type not in node_configs:
            return
        
        config = node_configs[node_type]
        
        # Posição inicial (centro do canvas visível)
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        x = canvas_width // 2 if canvas_width > 0 else 400
        y = canvas_height // 2 if canvas_height > 0 else 300
        
        # Cria nó
        node = FlowNode(node_type, config["name"], x, y, config)
        self.nodes.append(node)
        
        # Desenha nó no canvas
        self.draw_node(node)
        
        # Seleciona nó
        self.select_node(node)
        
        self.log_message(f"✅ Nó adicionado: {config['name']}")
    
    def draw_node(self, node: FlowNode):
        """Desenha nó no canvas"""
        # Remove desenho anterior se existir
        self.canvas.delete(f"node_{node.id}")
        
        # Cores baseadas no tipo
        colors = {
            "file_created": "#FFA500",      # Laranja
            "scheduled": "#9B59B6",        # Roxo
            "image_processed": "#3498DB",   # Azul
            "manual": "#E74C3C",           # Vermelho
            "read_image": "#3498DB",        # Azul
            "extract_medical": "#27AE60",   # Verde
            "validate_data": "#F39C12",     # Amarelo
            "transform": "#9B59B6",         # Roxo
            "connect_sgm": "#27AE60",       # Verde
            "fill_form": "#3498DB",         # Azul
            "save_registration": "#27AE60", # Verde
            "test_connection": "#E74C3C",   # Vermelho
            "wait": "#95A5A6",             # Cinza
            "loop": "#9B59B6",             # Roxo
            "condition": "#F39C12",         # Amarelo
            "notify": "#3498DB"            # Azul
        }
        
        color = colors.get(node.type, "#95A5A6")
        
        # Status colors
        status_colors = {
            "idle": color,
            "running": "#F39C12",
            "success": "#27AE60",
            "error": "#E74C3C"
        }
        
        node_color = status_colors.get(node.status, color)
        
        # Dimensões do nó
        width = 120
        height = 80
        
        # Desenha retângulo do nó
        x1, y1 = node.x - width//2, node.y - height//2
        x2, y2 = node.x + width//2, node.y + height//2
        
        # Sombra
        self.canvas.create_rectangle(x1+3, y1+3, x2+3, y2+3, 
                                   fill="#cccccc", outline="", 
                                   tags=f"node_{node.id}")
        
        # Nó principal
        self.canvas.create_rectangle(x1, y1, x2, y2, 
                                   fill=node_color, outline="white", width=2,
                                   tags=f"node_{node.id}")
        
        # Ícone
        icon = node.config.get("icon", "📦")
        self.canvas.create_text(node.x, node.y-10, text=icon, 
                               font=("Arial", 20), fill="white",
                               tags=f"node_{node.id}")
        
        # Nome
        self.canvas.create_text(node.x, node.y+20, text=node.name, 
                               font=("Arial", 10), fill="white",
                               tags=f"node_{node.id}")
        
        # Pontos de conexão
        # Entrada (topo)
        self.canvas.create_oval(node.x-5, y1-5, node.x+5, y1+5,
                               fill="white", outline="black",
                               tags=(f"node_{node.id}", f"input_{node.id}"))
        
        # Saída (baixo)
        self.canvas.create_oval(node.x-5, y2-5, node.x+5, y2+5,
                               fill="white", outline="black",
                               tags=(f"node_{node.id}", f"output_{node.id}"))
    
    def select_node(self, node: FlowNode):
        """Seleciona nó e mostra propriedades"""
        self.selected_node = node
        
        # Limpa propriedades anteriores
        for widget in self.properties_frame.winfo_children():
            widget.destroy()
        
        # Título
        ctk.CTkLabel(self.properties_frame, 
                    text=f"🔧 {node.name}",
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)
        
        # Propriedades específicas do tipo de nó
        self.setup_node_properties(node)
        
        # Botões de ação
        actions_frame = ctk.CTkFrame(self.properties_frame)
        actions_frame.pack(fill="x", pady=10)
        
        ctk.CTkButton(actions_frame, text="🗑️ Excluir", 
                     command=lambda: self.delete_node(node),
                     fg_color="red").pack(side="left", padx=5)
        ctk.CTkButton(actions_frame, text="📋 Duplicar", 
                     command=lambda: self.duplicate_node(node)).pack(side="left", padx=5)
        ctk.CTkButton(actions_frame, text="🧪 Testar", 
                     command=lambda: self.test_node(node)).pack(side="left", padx=5)
    
    def setup_node_properties(self, node: FlowNode):
        """Configura propriedades específicas do nó"""
        
        if node.type == "read_image":
            # Propriedades para ler imagem
            ctk.CTkLabel(self.properties_frame, text="📁 Fonte da Imagem:").pack(pady=5)
            
            source_var = tk.StringVar(value=node.config.get("source", "file"))
            source_combo = ctk.CTkComboBox(self.properties_frame, variable=source_var,
                                         values=["file", "folder", "camera", "scan"])
            source_combo.pack(fill="x", padx=10, pady=5)
            
            ctk.CTkLabel(self.properties_frame, text="📂 Caminho:").pack(pady=5)
            path_var = tk.StringVar(value=node.config.get("path", ""))
            path_entry = ctk.CTkEntry(self.properties_frame, textvariable=path_var)
            path_entry.pack(fill="x", padx=10, pady=5)
            
            ctk.CTkButton(self.properties_frame, text="📂 Procurar", 
                         command=lambda: self.browse_image_path(path_var)).pack(pady=5)
            
            # Preview da imagem
            if node.config.get("path") and os.path.exists(node.config["path"]):
                self.show_image_preview(node.config["path"])
        
        elif node.type == "extract_medical":
            # Propriedades para extração médica
            ctk.CTkLabel(self.properties_frame, text="🏥 Campos a Extrair:").pack(pady=5)
            
            fields = ["nome_paciente", "data_nascimento", "data_atendimento", "ultrassom"]
            for field in fields:
                var = tk.BooleanVar(value=node.config.get(f"extract_{field}", True))
                check = ctk.CTkCheckBox(self.properties_frame, text=field.replace("_", " ").title(),
                                      variable=var)
                check.pack(anchor="w", padx=20, pady=2)
            
            ctk.CTkLabel(self.properties_frame, text="🔧 Motor OCR:").pack(pady=5)
            ocr_var = tk.StringVar(value=node.config.get("ocr_engine", "easyocr"))
            ocr_combo = ctk.CTkComboBox(self.properties_frame, variable=ocr_var,
                                       values=["easyocr", "tesseract"])
            ocr_combo.pack(fill="x", padx=10, pady=5)
        
        elif node.type == "fill_form":
            # Propriedades para preencher formulário SGM
            ctk.CTkLabel(self.properties_frame, text="🗺️ Mapeamento:").pack(pady=5)
            
            mapping_var = tk.StringVar(value=node.config.get("mapping_file", "sgm_medical_mapping.json"))
            mapping_entry = ctk.CTkEntry(self.properties_frame, textvariable=mapping_var)
            mapping_entry.pack(fill="x", padx=10, pady=5)
            
            ctk.CTkButton(self.properties_frame, text="🗺️ Configurar Mapeamento", 
                         command=self.open_mapping_tool).pack(pady=5)
        
        elif node.type == "scheduled":
            # Propriedades para agendamento
            ctk.CTkLabel(self.properties_frame, text="⏰ Frequência:").pack(pady=5)
            
            freq_var = tk.StringVar(value=node.config.get("frequency", "daily"))
            freq_combo = ctk.CTkComboBox(self.properties_frame, variable=freq_var,
                                        values=["minutes", "hourly", "daily", "weekly"])
            freq_combo.pack(fill="x", padx=10, pady=5)
            
            ctk.CTkLabel(self.properties_frame, text="🕐 Hora:").pack(pady=5)
            time_var = tk.StringVar(value=node.config.get("time", "09:00"))
            time_entry = ctk.CTkEntry(self.properties_frame, textvariable=time_var)
            time_entry.pack(fill="x", padx=10, pady=5)
        
        else:
            # Propriedades genéricas
            ctk.CTkLabel(self.properties_frame, text="📝 Descrição:").pack(pady=5)
            desc_var = tk.StringVar(value=node.config.get("description", ""))
            desc_entry = ctk.CTkTextbox(self.properties_frame, height=100)
            desc_entry.pack(fill="x", padx=10, pady=5)
            desc_entry.insert("1.0", desc_var.get())
        
        # Salvar configurações ao alterar
        def save_config():
            node.config.update({
                "source": source_var.get() if 'source_var' in locals() else node.config.get("source"),
                "path": path_var.get() if 'path_var' in locals() else node.config.get("path"),
                "ocr_engine": ocr_var.get() if 'ocr_var' in locals() else node.config.get("ocr_engine"),
                "frequency": freq_var.get() if 'freq_var' in locals() else node.config.get("frequency"),
                "time": time_var.get() if 'time_var' in locals() else node.config.get("time"),
                "description": desc_entry.get("1.0", "end-1c") if 'desc_entry' in locals() else node.config.get("description")
            })
        
        # Botão salvar
        ctk.CTkButton(self.properties_frame, text="💾 Salvar Propriedades", 
                     command=save_config).pack(pady=10)
    
    def show_image_preview(self, image_path):
        """Mostra preview da imagem nas propriedades"""
        try:
            # Carrega e redimensiona imagem
            image = Image.open(image_path)
            image.thumbnail((200, 150), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(image)
            
            # Label para preview
            preview_label = ctk.CTkLabel(self.properties_frame, text="🖼️ Preview:")
            preview_label.pack(pady=5)
            
            img_label = ctk.CTkLabel(self.properties_frame, image=photo)
            img_label.image = photo  # Mantém referência
            img_label.pack(pady=5)
            
        except Exception as e:
            self.log_message(f"❌ Erro ao carregar preview: {e}")
    
    def browse_image_path(self, path_var):
        """Abre diálogo para selecionar imagem"""
        if path_var.get().endswith(('.jpg', '.jpeg', '.png', '.bmp')):
            # Arquivo único
            filename = filedialog.askopenfilename(
                title="Selecione a imagem",
                filetypes=[("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff")]
            )
            if filename:
                path_var.set(filename)
                self.show_image_preview(filename)
        else:
            # Pasta
            folder = filedialog.askdirectory(title="Selecione a pasta de imagens")
            if folder:
                path_var.set(folder)
    
    def delete_node(self, node: FlowNode):
        """Exclui nó do fluxo"""
        if messagebox.askyesno("Confirmar", f"Excluir nó '{node.name}'?"):
            # Remove conexões
            self.connections = [c for c in self.connections 
                              if c.from_node != node and c.to_node != node]
            
            # Remove nó
            self.nodes.remove(node)
            
            # Remove do canvas
            self.canvas.delete(f"node_{node.id}")
            
            # Limpa propriedades
            for widget in self.properties_frame.winfo_children():
                widget.destroy()
            
            self.selected_node = None
            self.log_message(f"🗑️ Nó excluído: {node.name}")
    
    def duplicate_node(self, node: FlowNode):
        """Duplica nó no fluxo"""
        new_node = FlowNode(node.type, f"{node.name} (cópia)", 
                           node.x + 50, node.y + 50, node.config.copy())
        self.nodes.append(new_node)
        self.draw_node(new_node)
        self.select_node(new_node)
        self.log_message(f"📋 Nó duplicado: {node.name}")
    
    def test_node(self, node: FlowNode):
        """Testa execução individual do nó"""
        self.log_message(f"🧪 Testando nó: {node.name}")
        
        def test_worker():
            try:
                node.status = "running"
                self.draw_node(node)
                
                # Executa baseada no tipo
                if node.type == "read_image":
                    result = self.test_read_image(node)
                elif node.type == "extract_medical":
                    result = self.test_extract_medical(node)
                elif node.type == "connect_sgm":
                    result = self.test_connect_sgm(node)
                else:
                    result = {"status": "success", "message": "Teste simulado"}
                
                node.status = "success" if result["status"] == "success" else "error"
                node.result = result
                self.draw_node(node)
                
                self.log_message(f"✅ Teste concluído: {result.get('message', 'OK')}")
                
            except Exception as e:
                node.status = "error"
                node.result = {"status": "error", "message": str(e)}
                self.draw_node(node)
                self.log_message(f"❌ Erro no teste: {e}")
        
        threading.Thread(target=test_worker, daemon=True).start()
    
    def test_read_image(self, node: FlowNode) -> Dict:
        """Testa leitura de imagem"""
        image_path = node.config.get("path")
        if not image_path or not os.path.exists(image_path):
            return {"status": "error", "message": "Arquivo de imagem não encontrado"}
        
        try:
            # Testa processamento
            medical_data = self.ocr_processor.extract_medical_data(image_path)
            return {
                "status": "success", 
                "message": f"Imagem processada: {len(medical_data)} campos extraídos",
                "data": medical_data
            }
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def test_extract_medical(self, node: FlowNode) -> Dict:
        """Testa extração médica"""
        # Simula extração
        sample_data = {
            "nome_paciente": "João Silva Teste",
            "data_nascimento": "15/03/1985",
            "data_atendimento": "04/03/2025",
            "ultrassom": "Dr. Pedro Souza"
        }
        
        return {
            "status": "success",
            "message": "Extração médica simulada com sucesso",
            "data": sample_data
        }
    
    def test_connect_sgm(self, node: FlowNode) -> Dict:
        """Testa conexão com SGM"""
        try:
            # Tenta conectar ao SGM
            success = self.sgm_automation.connect_to_sgm()
            if success:
                return {"status": "success", "message": "Conectado ao SGM com sucesso"}
            else:
                return {"status": "error", "message": "Não foi possível conectar ao SGM"}
        except Exception as e:
            return {"status": "error", "message": str(e)}
    
    def on_canvas_click(self, event):
        """Handle clique no canvas"""
        # Verifica se clicou em algum nó
        clicked_node = None
        for node in self.nodes:
            x1, y1 = node.x - 60, node.y - 40
            x2, y2 = node.x + 60, node.y + 40
            
            if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                clicked_node = node
                break
        
        if clicked_node:
            self.select_node(clicked_node)
            self.dragging_node = clicked_node
            self.drag_offset = (event.x - clicked_node.x, event.y - clicked_node.y)
        else:
            # Clique vazio - desseleciona
            self.selected_node = None
            for widget in self.properties_frame.winfo_children():
                widget.destroy()
    
    def on_canvas_drag(self, event):
        """Handle arrastar no canvas"""
        if self.dragging_node:
            # Atualiza posição do nó
            self.dragging_node.x = event.x - self.drag_offset[0]
            self.dragging_node.y = event.y - self.drag_offset[1]
            
            # Redesenha nó
            self.draw_node(self.dragging_node)
            
            # Atualiza conexões
            self.draw_connections()
    
    def on_canvas_release(self, event):
        """Handle release do mouse no canvas"""
        self.dragging_node = None
    
    def on_canvas_right_click(self, event):
        """Handle clique direito no canvas"""
        # Menu contextual
        menu = tk.Menu(self.root, tearoff=0)
        menu.add_command(label="➕ Adicionar Conexão", command=self.start_connection)
        menu.add_separator()
        menu.add_command(label="🔄 Auto Layout", command=self.auto_layout)
        menu.add_command(label="🧹 Limpar Tudo", command=self.clear_canvas)
        menu.post(event.x_root, event.y_root)
    
    def start_connection(self):
        """Inicia criação de conexão"""
        if not self.selected_node:
            messagebox.showwarning("Aviso", "Selecione um nó primeiro!")
            return
        
        self.log_message(f"🔗 Clique em outro nó para conectar com {self.selected_node.name}")
        
        def connection_click(event):
            # Encontra nó clicado
            target_node = None
            for node in self.nodes:
                if node == self.selected_node:
                    continue
                    
                x1, y1 = node.x - 60, node.y - 40
                x2, y2 = node.x + 60, node.y + 40
                
                if x1 <= event.x <= x2 and y1 <= event.y <= y2:
                    target_node = node
                    break
            
            if target_node:
                # Cria conexão
                connection = Connection(self.selected_node, target_node)
                self.connections.append(connection)
                self.draw_connections()
                self.log_message(f"🔗 Conexão criada: {self.selected_node.name} → {target_node.name}")
            
            # Remove handler
            self.canvas.unbind("<Button-1>")
            self.canvas.bind("<Button-1>", self.on_canvas_click)
        
        # Substitui handler temporariamente
        self.canvas.unbind("<Button-1>")
        self.canvas.bind("<Button-1>", connection_click)
    
    def draw_connections(self):
        """Desenha todas as conexões"""
        self.canvas.delete("connection")
        
        for connection in self.connections:
            # Calcula pontos de conexão
            from_y = connection.from_node.y + 40  # Saída do nó origem
            to_y = connection.to_node.y - 40     # Entrada do nó destino
            
            # Desenha linha
            self.canvas.create_line(
                connection.from_node.x, from_y,
                connection.to_node.x, to_y,
                width=2, fill="#3498DB", arrow=tk.LAST,
                tags="connection"
            )
    
    def auto_layout(self):
        """Organiza nós automaticamente"""
        if not self.nodes:
            return
        
        # Layout simples em cascata
        level_width = 200
        level_height = 150
        
        # Agrupa nós por nível (baseado em conexões)
        levels = {}
        max_level = 0
        
        # Encontra nós sem entrada (nível 0)
        for node in self.nodes:
            has_input = any(conn.to_node == node for conn in self.connections)
            if not has_input:
                levels.setdefault(0, []).append(node)
        
        # Calcula níveis restantes
        current_level = 0
        while current_level in levels:
            for node in levels[current_level]:
                # Encontra nós conectados a este
                for conn in self.connections:
                    if conn.from_node == node:
                        target_level = current_level + 1
                        if target_level not in levels:
                            levels[target_level] = []
                        if conn.to_node not in levels[target_level]:
                            levels[target_level].append(conn.to_node)
                        max_level = max(max_level, target_level)
            current_level += 1
        
        # Posiciona nós
        canvas_width = self.canvas.winfo_width()
        canvas_height = self.canvas.winfo_height()
        
        for level, nodes_in_level in levels.items():
            x_start = (canvas_width - len(nodes_in_level) * level_width) // 2 + level_width // 2
            y = 100 + level * level_height
            
            for i, node in enumerate(nodes_in_level):
                node.x = x_start + i * level_width
                node.y = y
                self.draw_node(node)
        
        # Redesenha conexões
        self.draw_connections()
        
        self.log_message(f"🔄 Auto layout aplicado: {max_level + 1} níveis")
    
    def clear_canvas(self):
        """Limpa todos os nós e conexões"""
        if messagebox.askyesno("Confirmar", "Limpar todo o fluxo?"):
            self.nodes.clear()
            self.connections.clear()
            self.canvas.delete("all")
            self.draw_grid()
            
            # Limpa propriedades
            for widget in self.properties_frame.winfo_children():
                widget.destroy()
            
            self.selected_node = None
            self.log_message("🧹 Canvas limpo")
    
    def run_flow(self):
        """Executa o fluxo completo"""
        if not self.nodes:
            messagebox.showwarning("Aviso", "Adicione nós ao fluxo primeiro!")
            return
        
        if self.running_flow:
            messagebox.showwarning("Aviso", "Fluxo já está em execução!")
            return
        
        self.running_flow = True
        self.execution_status.configure(text="🚀 Executando...")
        self.execution_progress.set(0)
        
        def flow_worker():
            try:
                # Importa e usa o executor real
                from flow_executor import FlowExecutor
                
                executor = FlowExecutor()
                
                # Define callbacks para atualizar UI
                def status_callback(status):
                    self.root.after(0, lambda: self.execution_status.configure(text=status))
                
                def progress_callback(progress):
                    self.root.after(0, lambda: self.execution_progress.set(progress))
                
                def log_callback(message):
                    self.root.after(0, lambda: self.log_message(message))
                
                def node_status_callback(node_id, status):
                    self.root.after(0, lambda: self.update_node_status(node_id, status))
                
                executor.set_callbacks(status_callback, progress_callback, log_callback, node_status_callback)
                
                # Executa fluxo real
                result = executor.execute_flow(self.nodes, self.connections)
                
                # Atualiza UI com resultado
                if result["status"] == "success":
                    self.root.after(0, lambda: self.execution_status.configure(text="✅ Concluído"))
                    self.root.after(0, lambda: self.log_message("🎉 Fluxo executado com sucesso!"))
                else:
                    self.root.after(0, lambda: self.execution_status.configure(text="❌ Erro"))
                    self.root.after(0, lambda: self.log_message(f"❌ Erro na execução: {result.get('message', 'Erro desconhecido')}"))
                
            except Exception as e:
                self.root.after(0, lambda: self.log_message(f"❌ Erro crítico: {e}"))
                self.root.after(0, lambda: self.execution_status.configure(text="❌ Erro Crítico"))
            
            finally:
                self.running_flow = False
        
        # Executa em thread separada para não travar UI
        threading.Thread(target=flow_worker, daemon=True).start()
    
    def update_node_status(self, node_id, status):
        """Atualiza status visual do nó"""
        for node in self.nodes:
            if node.id == node_id:
                node.status = status
                self.draw_node(node)
                break
    
    def stop_flow(self):
        """Para execução do fluxo"""
        self.running_flow = False
        self.execution_status.configure(text="⏹️ Parado")
        self.log_message("⏹️ Execução do fluxo parada")
    
    def validate_flow(self):
        """Valida fluxo completo"""
        issues = self.validate_flow_internal()
        
        if issues:
            messagebox.showwarning("Validação", "\n".join(issues))
        else:
            messagebox.showinfo("Validação", "Fluxo válido! ✅")
    
    def validate_flow_internal(self) -> List[str]:
        """Validação interna do fluxo"""
        issues = []
        
        if not self.nodes:
            issues.append("Nenhum nó no fluxo")
            return issues
        
        # Verifica nós sem entrada (exceto gatilhos)
        trigger_types = ["file_created", "scheduled", "image_processed", "manual"]
        
        for node in self.nodes:
            if node.type not in trigger_types:
                has_input = any(conn.to_node == node for conn in self.connections)
                if not has_input:
                    issues.append(f"Nó '{node.name}' não tem entrada")
        
        # Verifica configurações obrigatórias
        for node in self.nodes:
            if node.type == "read_image" and not node.config.get("path"):
                issues.append(f"Nó '{node.name}' precisa de um caminho de imagem")
        
        return issues
    
    def show_statistics(self):
        """Mostra estatísticas do fluxo"""
        stats = {
            "total_nodes": len(self.nodes),
            "total_connections": len(self.connections),
            "node_types": {}
        }
        
        for node in self.nodes:
            stats["node_types"][node.type] = stats["node_types"].get(node.type, 0) + 1
        
        # Janela de estatísticas
        stats_window = ctk.CTkToplevel(self.root)
        stats_window.title("📊 Estatísticas do Fluxo")
        stats_window.geometry("400x300")
        
        ctk.CTkLabel(stats_window, text="📊 Estatísticas do Fluxo", 
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)
        
        stats_text = f"""
Total de Nós: {stats['total_nodes']}
Total de Conexões: {stats['total_connections']}

Tipos de Nós:
"""
        
        for node_type, count in stats["node_types"].items():
            stats_text += f"  {node_type}: {count}\n"
        
        ctk.CTkTextbox(stats_window, height=200).pack(pady=10, padx=10)
    
    def create_default_flow(self):
        """Cria fluxo padrão"""
        flow = {
            "id": f"flow_{int(time.time())}",
            "name": "Fluxo Padrão Médico",
            "description": "Fluxo padrão para processamento de documentos médicos",
            "created_at": datetime.now().isoformat(),
            "nodes": [],
            "connections": []
        }
        
        self.flows.append(flow)
        self.current_flow = flow
        self.update_flows_list()
        
        # Adiciona nós padrão
        self.add_default_nodes()
    
    def add_default_nodes(self):
        """Adiciona nós padrão ao fluxo"""
        # Gatilho manual
        manual_node = FlowNode("manual", "Iniciar Manualmente", 400, 100, {"icon": "🔔"})
        self.nodes.append(manual_node)
        self.draw_node(manual_node)
        
        # Ler imagem
        image_node = FlowNode("read_image", "Ler Imagem", 400, 250, {"icon": "🖼️"})
        self.nodes.append(image_node)
        self.draw_node(image_node)
        
        # Extrair dados médicos
        extract_node = FlowNode("extract_medical", "Extrair Dados Médicos", 400, 400, {"icon": "🏥"})
        self.nodes.append(extract_node)
        self.draw_node(extract_node)
        
        # Preencher SGM
        sgm_node = FlowNode("fill_form", "Preencher SGM", 400, 550, {"icon": "📝"})
        self.nodes.append(sgm_node)
        self.draw_node(sgm_node)
        
        # Conexões automáticas
        connections = [
            (manual_node, image_node),
            (image_node, extract_node),
            (extract_node, sgm_node)
        ]
        
        for from_node, to_node in connections:
            conn = Connection(from_node, to_node)
            self.connections.append(conn)
        
        self.draw_connections()
    
    def new_flow(self):
        """Cria novo fluxo"""
        flow = {
            "id": f"flow_{int(time.time())}",
            "name": f"Novo Fluxo {len(self.flows) + 1}",
            "description": "",
            "created_at": datetime.now().isoformat(),
            "nodes": [],
            "connections": []
        }
        
        self.flows.append(flow)
        self.current_flow = flow
        self.update_flows_list()
        
        # Limpa canvas
        self.clear_canvas()
        
        self.flow_name_var.set(flow["name"])
        self.log_message(f"➕ Novo fluxo criado: {flow['name']}")
    
    def delete_flow(self):
        """Exclui fluxo atual"""
        if not self.current_flow:
            return
        
        if messagebox.askyesno("Confirmar", f"Excluir fluxo '{self.current_flow['name']}'?"):
            self.flows.remove(self.current_flow)
            self.current_flow = None
            self.update_flows_list()
            self.clear_canvas()
            self.flow_name_var.set("")
            self.log_message("🗑️ Fluxo excluído")
    
    def save_flow(self):
        """Salva fluxo atual"""
        if not self.current_flow:
            return
        
        # Atualiza dados do fluxo
        self.current_flow["name"] = self.flow_name_var.get()
        self.current_flow["nodes"] = [
            {
                "id": node.id,
                "type": node.type,
                "name": node.name,
                "x": node.x,
                "y": node.y,
                "config": node.config
            }
            for node in self.nodes
        ]
        self.current_flow["connections"] = [
            {
                "from": conn.from_node.id,
                "to": conn.to_node.id
            }
            for conn in self.connections
        ]
        
        # Salva em arquivo
        filename = f"flows/{self.current_flow['id']}.json"
        os.makedirs("flows", exist_ok=True)
        
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.current_flow, f, indent=2, ensure_ascii=False)
        
        self.update_flows_list()
        self.log_message(f"💾 Fluxo salvo: {self.current_flow['name']}")
    
    def load_flows(self):
        """Carrega fluxos salvos"""
        flows_dir = "flows"
        if not os.path.exists(flows_dir):
            return
        
        for filename in os.listdir(flows_dir):
            if filename.endswith(".json"):
                try:
                    with open(os.path.join(flows_dir, filename), 'r', encoding='utf-8') as f:
                        flow = json.load(f)
                        self.flows.append(flow)
                except Exception as e:
                    self.log_message(f"❌ Erro ao carregar fluxo {filename}: {e}")
        
        self.update_flows_list()
    
    def update_flows_list(self):
        """Atualiza lista de fluxos"""
        self.flows_listbox.delete(0, tk.END)
        
        for flow in self.flows:
            self.flows_listbox.insert(tk.END, flow["name"])
    
    def on_flow_select(self, event):
        """Handle seleção de fluxo"""
        selection = self.flows_listbox.curselection()
        if selection:
            index = selection[0]
            self.current_flow = self.flows[index]
            self.flow_name_var.set(self.current_flow["name"])
            
            # Carrega nós do fluxo
            self.load_flow_nodes()
            
            self.log_message(f"📂 Fluxo carregado: {self.current_flow['name']}")
    
    def load_flow_nodes(self):
        """Carrega nós do fluxo selecionado"""
        # Limpa canvas
        self.clear_canvas()
        
        if not self.current_flow:
            return
        
        # Carrega nós
        self.nodes.clear()
        for node_data in self.current_flow.get("nodes", []):
            node = FlowNode(
                node_data["type"],
                node_data["name"],
                node_data["x"],
                node_data["y"],
                node_data.get("config", {})
            )
            node.id = node_data["id"]
            self.nodes.append(node)
            self.draw_node(node)
        
        # Carrega conexões
        self.connections.clear()
        node_map = {node.id: node for node in self.nodes}
        
        for conn_data in self.current_flow.get("connections", []):
            from_node = node_map.get(conn_data["from"])
            to_node = node_map.get(conn_data["to"])
            
            if from_node and to_node:
                conn = Connection(from_node, to_node)
                self.connections.append(conn)
        
        self.draw_connections()
    
    def export_flow(self):
        """Exporta fluxo"""
        if not self.current_flow:
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile=f"{self.current_flow['name'].replace(' ', '_')}.json"
        )
        
        if filename:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(self.current_flow, f, indent=2, ensure_ascii=False)
            
            self.log_message(f"📤 Fluxo exportado: {filename}")
    
    def import_flow(self):
        """Importa fluxo"""
        filename = filedialog.askopenfilename(
            title="Selecione o fluxo para importar",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    flow = json.load(f)
                
                # Gera novo ID para evitar conflitos
                flow["id"] = f"flow_{int(time.time())}"
                
                self.flows.append(flow)
                self.current_flow = flow
                self.update_flows_list()
                self.load_flow_nodes()
                
                self.log_message(f"📥 Fluxo importado: {flow['name']}")
                
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao importar fluxo: {e}")
    
    def sync_flow(self):
        """Sincroniza fluxo (placeholder)"""
        self.log_message("🔄 Sincronização simulada")
    
    def open_mapping_tool(self):
        """Abre ferramenta de mapeamento"""
        subprocess.Popen(["py", "field_mapper_selenium.py"])
        self.log_message("🗺️ Ferramenta de mapeamento aberta")
    
    def on_zoom_change(self, event):
        """Handle mudança de zoom"""
        zoom_value = self.zoom_var.get().replace("%", "")
        zoom_factor = int(zoom_value) / 100
        
        # Aplica zoom (implementar)
        self.log_message(f"🔍 Zoom alterado para {zoom_value}%")
    
    def on_canvas_resize(self, event):
        """Handle redimensionamento do canvas"""
        self.draw_grid()
    
    def log_message(self, message):
        """Adiciona mensagem nos logs"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        self.logs_text.insert("end", f"[{timestamp}] {message}\n")
        self.logs_text.see("end")
        self.root.update_idletasks()
    
    def open_settings(self):
        """Abre janela de configurações"""
        settings_window = ctk.CTkToplevel(self.root)
        settings_window.title("⚙️ Configurações")
        settings_window.geometry("500x400")
        
        # Frame de configurações
        config_frame = ctk.CTkFrame(settings_window)
        config_frame.pack(fill="both", expand=True, padx=20, pady=20)
        
        ctk.CTkLabel(config_frame, text="⚙️ Configurações do Sistema", 
                    font=ctk.CTkFont(size=16, weight="bold")).pack(pady=10)
        
        # Configurações gerais
        general_frame = ctk.CTkFrame(config_frame)
        general_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(general_frame, text="🎨 Tema:").pack(anchor="w", padx=10, pady=5)
        theme_var = tk.StringVar(value="light")
        theme_combo = ctk.CTkComboBox(general_frame, variable=theme_var, 
                                     values=["light", "dark", "system"])
        theme_combo.pack(fill="x", padx=10, pady=5)
        
        ctk.CTkLabel(general_frame, text="🔍 Zoom Padrão:").pack(anchor="w", padx=10, pady=5)
        zoom_var = tk.StringVar(value="100%")
        zoom_combo = ctk.CTkComboBox(general_frame, variable=zoom_var,
                                     values=["50%", "75%", "100%", "125%", "150%"])
        zoom_combo.pack(fill="x", padx=10, pady=5)
        
        # Configurações OCR
        ocr_frame = ctk.CTkFrame(config_frame)
        ocr_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(ocr_frame, text="🔍 Motor OCR:").pack(anchor="w", padx=10, pady=5)
        ocr_var = tk.StringVar(value="easyocr")
        ocr_combo = ctk.CTkComboBox(ocr_frame, variable=ocr_var,
                                   values=["easyocr", "tesseract"])
        ocr_combo.pack(fill="x", padx=10, pady=5)
        
        # Configurações SGM
        sgm_frame = ctk.CTkFrame(config_frame)
        sgm_frame.pack(fill="x", pady=10)
        
        ctk.CTkLabel(sgm_frame, text="🖥️ Título Janela SGM:").pack(anchor="w", padx=10, pady=5)
        sgm_title_var = tk.StringVar(value="SGM - Sistema de Gestão Municipal")
        sgm_entry = ctk.CTkEntry(sgm_frame, textvariable=sgm_title_var)
        sgm_entry.pack(fill="x", padx=10, pady=5)
        
        # Botões
        button_frame = ctk.CTkFrame(config_frame)
        button_frame.pack(fill="x", pady=20)
        
        ctk.CTkButton(button_frame, text="💾 Salvar", 
                     command=lambda: self.save_settings(settings_window)).pack(side="left", padx=5)
        ctk.CTkButton(button_frame, text="❌ Cancelar", 
                     command=settings_window.destroy).pack(side="left", padx=5)
    
    def save_settings(self, window):
        """Salva configurações"""
        settings = {
            "theme": "light",
            "zoom": "100%",
            "ocr_engine": "easyocr",
            "sgm_window_title": "SGM - Sistema de Gestão Municipal"
        }
        
        try:
            with open('power_automate_settings.json', 'w', encoding='utf-8') as f:
                json.dump(settings, f, indent=2, ensure_ascii=False)
            
            self.log_message("💾 Configurações salvas com sucesso")
            window.destroy()
            messagebox.showinfo("Sucesso", "Configurações salvas com sucesso!")
            
        except Exception as e:
            self.log_message(f"❌ Erro ao salvar configurações: {e}")
            messagebox.showerror("Erro", f"Erro ao salvar configurações: {e}")
    
    def run(self):
        """Inicia aplicação"""
        self.root.mainloop()

if __name__ == "__main__":
    app = PowerAutomateSGM()
    app.run()
