#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Ferramenta de mapeamento de campos estilo Selenium
Captura contínua de coordenadas do mouse durante um período de tempo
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
from datetime import datetime
import math

class SeleniumFieldMapper:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("🎯 Mapeador Selenium - Captura Contínua")
        self.root.geometry("1000x700")
        
        self.fields = {}
        self.current_field = ""
        self.capturing = False
        self.recording = False
        self.coordinates_history = []
        self.start_time = None
        self.recording_duration = 10  # segundos padrão
        
        self.setup_ui()
        
    def setup_ui(self):
        """Configura a interface gráfica"""
        
        # Frame principal
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill="both", expand=True)
        
        # Título
        title_label = ttk.Label(main_frame, text="🎯 Mapeador de Campos - Modo Selenium", font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # Frame de captura contínua
        capture_frame = ttk.LabelFrame(main_frame, text="📹 Captura Contínua de Coordenadas", padding="10")
        capture_frame.pack(fill="x", pady=10)
        
        # Nome do campo
        field_frame = ttk.Frame(capture_frame)
        field_frame.pack(fill="x", pady=5)
        
        ttk.Label(field_frame, text="Nome do Campo:").pack(side="left", padx=5)
        self.field_entry = ttk.Entry(field_frame, width=30)
        self.field_entry.pack(side="left", padx=5)
        
        # Duração da captura
        duration_frame = ttk.Frame(capture_frame)
        duration_frame.pack(fill="x", pady=5)
        
        ttk.Label(duration_frame, text="Duração (segundos):").pack(side="left", padx=5)
        self.duration_var = tk.StringVar(value="10")
        self.duration_spinbox = ttk.Spinbox(duration_frame, from_=5, to=60, textvariable=self.duration_var, width=10)
        self.duration_spinbox.pack(side="left", padx=5)
        
        ttk.Label(duration_frame, text="Intervalo (ms):").pack(side="left", padx=20)
        self.interval_var = tk.StringVar(value="100")
        self.interval_spinbox = ttk.Spinbox(duration_frame, from_=50, to=1000, increment=50, textvariable=self.interval_var, width=10)
        self.interval_spinbox.pack(side="left", padx=5)
        
        # Botões de captura
        button_frame = ttk.Frame(capture_frame)
        button_frame.pack(fill="x", pady=10)
        
        self.start_capture_btn = ttk.Button(button_frame, text="▶️ START - Iniciar Captura", command=self.start_continuous_capture, style="Accent.TButton")
        self.start_capture_btn.pack(side="left", padx=5)
        
        self.stop_capture_btn = ttk.Button(button_frame, text="⏹️ STOP - Parar Captura", command=self.stop_continuous_capture, state="disabled")
        self.stop_capture_btn.pack(side="left", padx=5)
        
        self.test_field_btn = ttk.Button(button_frame, text="🧪 Testar Campo", command=self.test_field)
        self.test_field_btn.pack(side="left", padx=5)
        
        self.visualize_btn = ttk.Button(button_frame, text="👁️ Visualizar Trajetória", command=self.visualize_trajectory)
        self.visualize_btn.pack(side="left", padx=5)
        
        # Frame de status
        status_frame = ttk.LabelFrame(main_frame, text="📊 Status da Captura", padding="10")
        status_frame.pack(fill="x", pady=10)
        
        # Indicadores
        indicators_frame = ttk.Frame(status_frame)
        indicators_frame.pack(fill="x", pady=5)
        
        ttk.Label(indicators_frame, text="Status:").pack(side="left", padx=5)
        self.status_label = ttk.Label(indicators_frame, text="⏸️ Parado", foreground="red")
        self.status_label.pack(side="left", padx=5)
        
        ttk.Label(indicators_frame, text="Coordenadas:").pack(side="left", padx=20)
        self.coords_label = ttk.Label(indicators_frame, text="(0, 0)")
        self.coords_label.pack(side="left", padx=5)
        
        ttk.Label(indicators_frame, text="Tempo:").pack(side="left", padx=20)
        self.time_label = ttk.Label(indicators_frame, text="00:00")
        self.time_label.pack(side="left", padx=5)
        
        ttk.Label(indicators_frame, text="Pontos:").pack(side="left", padx=20)
        self.points_label = ttk.Label(indicators_frame, text="0")
        self.points_label.pack(side="left", padx=5)
        
        # Barra de progresso
        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(status_frame, variable=self.progress_var, maximum=100)
        self.progress_bar.pack(fill="x", pady=10)
        
        # Frame de análise
        analysis_frame = ttk.LabelFrame(main_frame, text="🔍 Análise de Coordenadas", padding="10")
        analysis_frame.pack(fill="x", pady=10)
        
        analysis_buttons_frame = ttk.Frame(analysis_frame)
        analysis_buttons_frame.pack(fill="x", pady=5)
        
        ttk.Button(analysis_buttons_frame, text="📊 Calcular Ponto Central", command=self.calculate_center).pack(side="left", padx=5)
        ttk.Button(analysis_buttons_frame, text="🎯 Encontrar Ponto de Parada", command=self.find_stop_point).pack(side="left", padx=5)
        ttk.Button(analysis_buttons_frame, text="📍 Usar Última Posição", command=self.use_last_position).pack(side="left", padx=5)
        ttk.Button(analysis_buttons_frame, text="📈 Filtrar por Área", command=self.filter_by_area).pack(side="left", padx=5)
        
        # Resultado da análise
        self.result_label = ttk.Label(analysis_frame, text="Nenhuma coordenada analisada", foreground="gray")
        self.result_label.pack(pady=5)
        
        # Lista de campos mapeados
        list_frame = ttk.LabelFrame(main_frame, text="📋 Campos Mapeados", padding="10")
        list_frame.pack(fill="both", expand=True, pady=10)
        
        # Treeview para campos
        columns = ("Campo", "X", "Y", "Pontos", "Duração", "Método")
        self.field_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=8)
        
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
        info_frame = ttk.LabelFrame(main_frame, text="📖 Modo Selenium - Instruções", padding="10")
        info_frame.pack(fill="x", pady=10)
        
        instructions = """
        🎯 MODO SELENIUM - Captura Contínua:
        
        1️⃣ Digite o nome do campo (ex: nome, cpf, data_nascimento)
        2️⃣ Defina a duração da captura (5-60 segundos)
        3️⃣ Clique em "START - Iniciar Captura"
        4️⃣ Mova o mouse livremente sobre o campo desejado
        5️⃣ O sistema registrará todas as coordenadas durante o período
        6️⃣ Clique em "STOP - Parar Captura" ou aguarde o tempo acabar
        7️⃣ Use as ferramentas de análise para encontrar a melhor coordenada
        8️⃣ Repita para todos os campos necessários
        
        💡 DICA: Mantenha o mouse parado sobre o campo por alguns segundos
        para garantir que a coordenada seja capturada com precisão.
        """
        
        info_label = ttk.Label(info_frame, text=instructions.strip(), justify="left")
        info_label.pack()
        
        # Inicia atualização de coordenadas
        self.update_coordinates()
        
    def update_coordinates(self):
        """Atualiza coordenadas do mouse em tempo real"""
        try:
            x, y = pyautogui.position()
            self.coords_label.configure(text=f"({x}, {y})")
            
            if self.recording:
                # Registra coordenada se estiver gravando
                current_time = time.time()
                if self.start_time:
                    elapsed = current_time - self.start_time
                    self.time_label.configure(text=f"{int(elapsed//60):02d}:{int(elapsed%60):02d}")
                    
                    # Atualiza progresso
                    duration = float(self.duration_var.get())
                    progress = min((elapsed / duration) * 100, 100)
                    self.progress_var.set(progress)
                    
                    # Para automaticamente se atingir o tempo
                    if elapsed >= duration:
                        self.stop_continuous_capture()
            
        except Exception as e:
            pass
        
        # Agenda próxima atualização
        self.root.after(50, self.update_coordinates)
    
    def start_continuous_capture(self):
        """Inicia captura contínua de coordenadas"""
        field_name = self.field_entry.get().strip()
        
        if not field_name:
            messagebox.showwarning("Aviso", "Digite o nome do campo primeiro!")
            return
        
        self.current_field = field_name
        self.coordinates_history = []
        self.start_time = time.time()
        self.recording = True
        
        # Atualiza interface
        self.start_capture_btn.configure(state="disabled")
        self.stop_capture_btn.configure(state="normal")
        self.status_label.configure(text="🔴 Gravando", foreground="red")
        self.points_label.configure(text="0")
        
        # Inicia thread de captura
        capture_thread = threading.Thread(target=self.continuous_capture, daemon=True)
        capture_thread.start()
        
        self.log_message(f"🔴 Iniciando captura contínua para '{field_name}'")
    
    def continuous_capture(self):
        """Captura coordenadas continuamente"""
        interval = int(self.interval_var.get()) / 1000  # Converte ms para segundos
        duration = float(self.duration_var.get())
        
        while self.recording:
            try:
                # Obtém posição atual do mouse
                x, y = pyautogui.position()
                current_time = time.time()
                
                # Registra coordenada com timestamp
                coord_data = {
                    'x': x,
                    'y': y,
                    'timestamp': current_time,
                    'relative_time': current_time - self.start_time
                }
                
                self.coordinates_history.append(coord_data)
                
                # Atualiza contador
                self.root.after(0, lambda: self.points_label.configure(text=str(len(self.coordinates_history))))
                
                # Verifica se atingiu o tempo limite
                if current_time - self.start_time >= duration:
                    self.root.after(0, self.stop_continuous_capture)
                    break
                
                time.sleep(interval)
                
            except Exception as e:
                self.log_message(f"Erro na captura: {e}")
                break
    
    def stop_continuous_capture(self):
        """Para a captura contínua"""
        self.recording = False
        
        # Atualiza interface
        self.start_capture_btn.configure(state="normal")
        self.stop_capture_btn.configure(state="disabled")
        self.status_label.configure(text="⏸️ Parado", foreground="green")
        
        if self.coordinates_history:
            self.log_message(f"⏹️ Captura finalizada: {len(self.coordinates_history)} pontos registrados")
            
            # Análise automática
            self.auto_analyze_coordinates()
        else:
            self.log_message("⚠️ Nenhuma coordenada capturada")
    
    def auto_analyze_coordinates(self):
        """Analisa automaticamente as coordenadas capturadas"""
        if not self.coordinates_history:
            return
        
        # Calcula ponto central
        center_x = sum(coord['x'] for coord in self.coordinates_history) / len(self.coordinates_history)
        center_y = sum(coord['y'] for coord in self.coordinates_history) / len(self.coordinates_history)
        
        # Calcula desvio padrão
        x_values = [coord['x'] for coord in self.coordinates_history]
        y_values = [coord['y'] for coord in self.coordinates_history]
        
        std_x = np.std(x_values) if len(x_values) > 1 else 0
        std_y = np.std(y_values) if len(y_values) > 1 else 0
        
        # Encontra ponto mais estável (menor movimento)
        stable_point = self.find_most_stable_point()
        
        # Mostra resultado
        result_text = f"📍 Centro: ({int(center_x)}, {int(center_y)}) | "
        result_text += f"📏 Desvio: ({int(std_x)}, {int(std_y)}) | "
        result_text += f"🎯 Estável: ({stable_point['x']}, {stable_point['y']})"
        
        self.result_label.configure(text=result_text, foreground="blue")
        
        # Salva automaticamente o ponto central
        self.save_field_coordinates(int(center_x), int(center_y), "center")
    
    def find_most_stable_point(self):
        """Encontra o ponto mais estável (onde o mouse ficou mais tempo)"""
        if not self.coordinates_history:
            return {'x': 0, 'y': 0}
        
        # Agrupa pontos próximos
        tolerance = 10  # pixels
        point_groups = {}
        
        for coord in self.coordinates_history:
            # Encontra grupo existente
            found_group = None
            for group_key, group_data in point_groups.items():
                gx, gy = map(int, group_key.split(','))
                if abs(coord['x'] - gx) <= tolerance and abs(coord['y'] - gy) <= tolerance:
                    found_group = group_key
                    break
            
            if found_group:
                point_groups[found_group].append(coord)
            else:
                key = f"{int(coord['x'])},{int(coord['y'])}"
                point_groups[key] = [coord]
        
        # Encontra o grupo com mais pontos
        best_group = max(point_groups.items(), key=lambda x: len(x[1]))
        group_coords = best_group[1]
        
        # Calcula média do grupo
        avg_x = sum(coord['x'] for coord in group_coords) / len(group_coords)
        avg_y = sum(coord['y'] for coord in group_coords) / len(group_coords)
        
        return {'x': int(avg_x), 'y': int(avg_y), 'count': len(group_coords)}
    
    def calculate_center(self):
        """Calcula o ponto central das coordenadas"""
        if not self.coordinates_history:
            messagebox.showwarning("Aviso", "Nenhuma coordenada capturada!")
            return
        
        center_x = sum(coord['x'] for coord in self.coordinates_history) / len(self.coordinates_history)
        center_y = sum(coord['y'] for coord in self.coordinates_history) / len(self.coordinates_history)
        
        self.save_field_coordinates(int(center_x), int(center_y), "center")
        self.result_label.configure(text=f"📍 Centro calculado: ({int(center_x)}, {int(center_y)})", foreground="blue")
    
    def find_stop_point(self):
        """Encontra o ponto onde o mouse parou por mais tempo"""
        stable_point = self.find_most_stable_point()
        self.save_field_coordinates(stable_point['x'], stable_point['y'], "stable")
        self.result_label.configure(
            text=f"🎯 Ponto estável: ({stable_point['x']}, {stable_point['y']}) - {stable_point['count']} ocorrências", 
            foreground="green"
        )
    
    def use_last_position(self):
        """Usa a última posição capturada"""
        if not self.coordinates_history:
            messagebox.showwarning("Aviso", "Nenhuma coordenada capturada!")
            return
        
        last_coord = self.coordinates_history[-1]
        self.save_field_coordinates(last_coord['x'], last_coord['y'], "last")
        self.result_label.configure(
            text=f"📍 Última posição: ({last_coord['x']}, {last_coord['y']})", 
            foreground="orange"
        )
    
    def filter_by_area(self):
        """Filtra coordenadas por área de maior concentração"""
        if not self.coordinates_history:
            messagebox.showwarning("Aviso", "Nenhuma coordenada capturada!")
            return
        
        # Implementação simples de clustering
        stable_point = self.find_most_stable_point()
        self.save_field_coordinates(stable_point['x'], stable_point['y'], "area")
        self.result_label.configure(
            text=f"📈 Área de concentração: ({stable_point['x']}, {stable_point['y']})", 
            foreground="purple"
        )
    
    def save_field_coordinates(self, x, y, method):
        """Salva coordenadas do campo"""
        field_name = self.field_entry.get().strip()
        
        if not field_name:
            return
        
        self.fields[field_name] = {
            'x': x,
            'y': y,
            'type': 'click',
            'method': method,
            'points_count': len(self.coordinates_history),
            'duration': self.duration_var.get(),
            'interval': self.interval_var.get(),
            'tested': False,
            'created_at': datetime.now().isoformat(),
            'coordinates_history': self.coordinates_history.copy()
        }
        
        self.update_field_list()
        self.log_message(f"✅ Campo '{field_name}' salvo: ({x}, {y}) - Método: {method}")
    
    def visualize_trajectory(self):
        """Visualiza a trajetória do mouse"""
        if not self.coordinates_history:
            messagebox.showwarning("Aviso", "Nenhuma coordenada capturada!")
            return
        
        # Cria janela de visualização
        viz_window = tk.Toplevel(self.root)
        viz_window.title(f"👁️ Trajetória - {self.current_field}")
        viz_window.geometry("800x600")
        
        # Canvas para desenho
        canvas = tk.Canvas(viz_window, bg="white")
        canvas.pack(fill="both", expand=True)
        
        # Desenha trajetória
        if len(self.coordinates_history) > 1:
            for i in range(len(self.coordinates_history) - 1):
                coord1 = self.coordinates_history[i]
                coord2 = self.coordinates_history[i + 1]
                
                # Cor baseada no tempo (gradiente)
                intensity = int(255 * (i / len(self.coordinates_history)))
                color = f"#{intensity:02x}00{255-intensity:02x}"
                
                canvas.create_line(
                    coord1['x'], coord1['y'], coord2['x'], coord2['y'],
                    fill=color, width=2
                )
        
        # Marca pontos especiais
        if self.coordinates_history:
            # Ponto inicial
            start = self.coordinates_history[0]
            canvas.create_oval(
                start['x']-5, start['y']-5, start['x']+5, start['y']+5,
                fill="green", outline="darkgreen", width=2
            )
            canvas.create_text(
                start['x'], start['y']-15, text="INÍCIO",
                fill="green", font=("Arial", 10, "bold")
            )
            
            # Ponto final
            end = self.coordinates_history[-1]
            canvas.create_oval(
                end['x']-5, end['y']-5, end['x']+5, end['y']+5,
                fill="red", outline="darkred", width=2
            )
            canvas.create_text(
                end['x'], end['y']+15, text="FIM",
                fill="red", font=("Arial", 10, "bold")
            )
            
            # Ponto mais estável
            stable = self.find_most_stable_point()
            canvas.create_oval(
                stable['x']-7, stable['y']-7, stable['x']+7, stable['y']+7,
                fill="blue", outline="darkblue", width=3
            )
            canvas.create_text(
                stable['x'], stable['y']-20, text="ESTÁVEL",
                fill="blue", font=("Arial", 10, "bold")
            )
        
        # Informações
        info_text = f"Total de pontos: {len(self.coordinates_history)}\n"
        info_text += f"Duração: {self.duration_var.get()}s\n"
        info_text += f"Intervalo: {self.interval_var.get()}ms"
        
        canvas.create_text(
            10, 10, text=info_text, anchor="nw",
            fill="black", font=("Arial", 10)
        )
    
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
            tested = "✅" if field_data.get('tested', False) else "❌"
            values = (
                field_name,
                field_data['x'],
                field_data['y'],
                field_data.get('points_count', 0),
                f"{field_data.get('duration', 0)}s",
                field_data.get('method', 'unknown')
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
            initialfile="sgm_field_mapping_selenium.json"
        )
        
        if filename:
            try:
                # Remove o histórico de coordenadas para economizar espaço
                compact_fields = {}
                for field_name, field_data in self.fields.items():
                    compact_data = field_data.copy()
                    if 'coordinates_history' in compact_data:
                        del compact_data['coordinates_history']
                    compact_fields[field_name] = compact_data
                
                with open(filename, 'w', encoding='utf-8') as f:
                    json.dump(compact_fields, f, indent=2, ensure_ascii=False)
                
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
            self.coordinates_history = []
            self.update_field_list()
            self.result_label.configure(text="Nenhuma coordenada analisada", foreground="gray")
    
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
    
    def log_message(self, message):
        """Registra mensagem (poderia ser implementado com widget de log)"""
        print(f"[{datetime.now().strftime('%H:%M:%S')}] {message}")
    
    def run(self):
        """Inicia a aplicação"""
        self.root.mainloop()

if __name__ == "__main__":
    mapper = SeleniumFieldMapper()
    mapper.run()
