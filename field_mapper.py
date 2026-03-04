#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ferramenta de mapeamento de campos do SGM
Permite capturar coordenadas dos campos para automação precisa
"""

import pyautogui
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import json
import time
import threading
from PIL import Image, ImageTk, ImageDraw
import cv2
import numpy as np

class FieldMapper:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🗺️ Mapeador de Campos - SGM")
        self.root.geometry("800x600")
        
        self.fields = {}
        self.current_field = ""
        self.capturing = False
        self.screenshot = None
        
        self.setup_ui()
        
    def setup_ui(self):
        """Configura a interface gráfica"""
        
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill="both", expand=True)
        
        # Título
        title_label = ttk.Label(main_frame, text="🗺️ Mapeador de Campos do SGM", font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # Frame de captura
        capture_frame = ttk.LabelFrame(main_frame, text="📸 Captura de Coordenadas", padding="10")
        capture_frame.pack(fill="x", pady=10)
        
        # Nome do campo
        field_frame = ttk.Frame(capture_frame)
        field_frame.pack(fill="x", pady=5)
        
        ttk.Label(field_frame, text="Nome do Campo:").pack(side="left", padx=5)
        self.field_entry = ttk.Entry(field_frame, width=30)
        self.field_entry.pack(side="left", padx=5)
        
        # Botões de captura
        button_frame = ttk.Frame(capture_frame)
        button_frame.pack(fill="x", pady=10)
        
        self.capture_btn = ttk.Button(button_frame, text="📸 Capturar Coordenada", command=self.start_capture)
        self.capture_btn.pack(side="left", padx=5)
        
        self.test_btn = ttk.Button(button_frame, text="🧪 Testar Campo", command=self.test_field)
        self.test_btn.pack(side="left", padx=5)
        
        self.screenshot_btn = ttk.Button(button_frame, text="📷 Tirar Screenshot", command=self.take_screenshot)
        self.screenshot_btn.pack(side="left", padx=5)
        
        # Lista de campos mapeados
        list_frame = ttk.LabelFrame(main_frame, text="📋 Campos Mapeados", padding="10")
        list_frame.pack(fill="both", expand=True, pady=10)
        
        # Treeview para campos
        columns = ("Campo", "X", "Y", "Tipo", "Testado")
        self.field_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=10)
        
        for col in columns:
            self.field_tree.heading(col, text=col)
            self.field_tree.column(col, width=100)
        
        # Scrollbar
        scrollbar = ttk.Scrollbar(list_frame, orient="vertical", command=self.field_tree.yview)
        self.field_tree.configure(yscrollcommand=scrollbar.set)
        
        self.field_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Frame de ações
        action_frame = ttk.Frame(main_frame)
        action_frame.pack(fill="x", pady=10)
        
        ttk.Button(action_frame, text="💾 Salvar Mapeamento", command=self.save_mapping).pack(side="left", padx=5)
        ttk.Button(action_frame, text="📂 Carregar Mapeamento", command=self.load_mapping).pack(side="left", padx=5)
        ttk.Button(action_frame, text="🗑️ Limpar Tudo", command=self.clear_all).pack(side="left", padx=5)
        ttk.Button(action_frame, text="❌ Remover Selecionado", command=self.remove_selected).pack(side="left", padx=5)
        
        # Frame de instruções
        info_frame = ttk.LabelFrame(main_frame, text="📖 Instruções", padding="10")
        info_frame.pack(fill="x", pady=10)
        
        instructions = """
1. Abra o SGM e vá até a tela de cadastro
2. Digite o nome do campo (ex: nome, cpf, data_nascimento)
3. Clique em "Capturar Coordenada"
4. Mova o mouse sobre o campo e pressione ESPAÇO
5. Repita para todos os campos
6. Salve o mapeamento para usar na automação
        """
        
        info_label = ttk.Label(info_frame, text=instructions.strip(), justify="left")
        info_label.pack()
        
    def start_capture(self):
        """Inicia a captura de coordenadas"""
        field_name = self.field_entry.get().strip()
        
        if not field_name:
            messagebox.showwarning("Aviso", "Digite o nome do campo primeiro!")
            return
        
        self.current_field = field_name
        self.capturing = True
        
        # Esconde a janela principal
        self.root.withdraw()
        
        # Inicia captura em thread separada
        capture_thread = threading.Thread(target=self.capture_coordinates, daemon=True)
        capture_thread.start()
        
    def capture_coordinates(self):
        """Captura coordenadas do mouse"""
        print("🎯 Movimente o mouse sobre o campo desejado e pressione ESPAÇO para capturar...")
        print("❌ Pressione ESC para cancelar")
        
        while self.capturing:
            try:
                # Obtém posição atual do mouse
                x, y = pyautogui.position()
                
                # Mostra coordenadas em tempo real
                print(f"\r📍 Mouse: ({x}, {y})", end="", flush=True)
                
                # Verifica teclas
                if pyautogui.press('space') == None:  # ESPAÇO para capturar
                    self.capturing = False
                    print(f"\n✅ Coordenada capturada: ({x}, {y})")
                    
                    # Salva coordenada
                    self.fields[self.current_field] = {
                        'x': x,
                        'y': y,
                        'type': 'click',
                        'tested': False
                    }
                    
                    # Mostra janela novamente
                    self.root.after(0, self.show_window)
                    self.root.after(0, self.update_field_list)
                    break
                    
                elif pyautogui.press('esc') == None:  # ESC para cancelar
                    self.capturing = False
                    print("\n❌ Captura cancelada")
                    self.root.after(0, self.show_window)
                    break
                
                time.sleep(0.1)
                
            except KeyboardInterrupt:
                self.capturing = False
                break
    
    def show_window(self):
        """Mostra a janela principal"""
        self.root.deiconify()
        
    def take_screenshot(self):
        """Tira screenshot para referência"""
        try:
            screenshot = pyautogui.screenshot()
            screenshot.save("field_reference.png")
            messagebox.showinfo("Sucesso", "Screenshot salvo como 'field_reference.png'")
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao tirar screenshot: {e}")
    
    def test_field(self):
        """Testa preenchimento de um campo"""
        selection = self.field_tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione um campo para testar!")
            return
        
        item = self.field_tree.item(selection[0])
        field_name = item['values'][0]
        
        if field_name not in self.fields:
            messagebox.showerror("Erro", "Campo não encontrado!")
            return
        
        field_data = self.fields[field_name]
        x, y = field_data['x'], field_data['y']
        
        try:
            print(f"🧪 Testando campo '{field_name}' na posição ({x}, {y})")
            
            # Move o mouse e clica
            pyautogui.moveTo(x, y, duration=0.5)
            time.sleep(0.2)
            pyautogui.click()
            time.sleep(0.2)
            
            # Digita texto de teste
            pyautogui.hotkey('ctrl', 'a')  # Seleciona tudo
            pyautogui.typewrite(f"TESTE_{field_name.upper()}")
            
            # Marca como testado
            self.fields[field_name]['tested'] = True
            self.update_field_list()
            
            messagebox.showinfo("Sucesso", f"Campo '{field_name}' testado com sucesso!")
            
        except Exception as e:
            messagebox.showerror("Erro", f"Erro ao testar campo: {e}")
    
    def update_field_list(self):
        """Atualiza a lista de campos"""
        # Limpa árvore
        for item in self.field_tree.get_children():
            self.field_tree.delete(item)
        
        # Adiciona campos
        for field_name, field_data in self.fields.items():
            tested = "✅ Sim" if field_data.get('tested', False) else "❌ Não"
            values = (
                field_name,
                field_data['x'],
                field_data['y'],
                field_data.get('type', 'click'),
                tested
            )
            self.field_tree.insert("", "end", values=values)
    
    def save_mapping(self):
        """Salva o mapeamento em arquivo JSON"""
        if not self.fields:
            messagebox.showwarning("Aviso", "Nenhum campo mapeado para salvar!")
            return
        
        filename = filedialog.asksaveasfilename(
            defaultextension=".json",
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")],
            initialfile="sgm_field_mapping.json"
        )
        
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(self.fields, f, indent=2, ensure_ascii=False)
                
                messagebox.showinfo("Sucesso", f"Mapeamento salvo em:\n{filename}")
                
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao salvar mapeamento: {e}")
    
    def load_mapping(self):
        """Carrega mapeamento de arquivo JSON"""
        filename = filedialog.askopenfilename(
            filetypes=[("JSON files", "*.json"), ("All files", "*.*")]
        )
        
        if filename:
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    self.fields = json.load(f)
                
                self.update_field_list()
                messagebox.showinfo("Sucesso", f"Mapeamento carregado de:\n{filename}")
                
            except Exception as e:
                messagebox.showerror("Erro", f"Erro ao carregar mapeamento: {e}")
    
    def clear_all(self):
        """Limpa todos os campos"""
        if messagebox.askyesno("Confirmar", "Deseja limpar todos os campos mapeados?"):
            self.fields = {}
            self.update_field_list()
    
    def remove_selected(self):
        """Remove campo selecionado"""
        selection = self.field_tree.selection()
        if not selection:
            messagebox.showwarning("Aviso", "Selecione um campo para remover!")
            return
        
        item = self.field_tree.item(selection[0])
        field_name = item['values'][0]
        
        if messagebox.askyesno("Confirmar", f"Deseja remover o campo '{field_name}'?"):
            if field_name in self.fields:
                del self.fields[field_name]
                self.update_field_list()
    
    def run(self):
        """Inicia a aplicação"""
        self.root.mainloop()

if __name__ == "__main__":
    mapper = FieldMapper()
    mapper.run()
