#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Carregador assíncrono de imagens para evitar travamentos
"""

import threading
import queue
import time
from PIL import Image, ImageTk
from pathlib import Path
import logging

class AsyncImageLoader:
    def __init__(self, max_size=400):
        self.max_size = max_size
        self.loading_queue = queue.Queue()
        self.loaded_images = {}
        self.loading_thread = None
        self.is_loading = False
        
        # Inicia thread de carregamento
        self.start_loading_thread()
    
    def start_loading_thread(self):
        """Inicia thread de carregamento de imagens"""
        self.loading_thread = threading.Thread(target=self._loading_worker, daemon=True)
        self.loading_thread.start()
    
    def _loading_worker(self):
        """Worker que carrega imagens em background"""
        while True:
            try:
                # Aguarda por trabalho
                task = self.loading_queue.get(timeout=0.1)
                
                if task is None:  # Sinal para parar
                    break
                
                image_id, image_path, callback = task
                
                try:
                    # Carrega imagem
                    image = self._load_image_safe(image_path)
                    
                    # Armazena resultado
                    self.loaded_images[image_id] = {
                        'image': image,
                        'photo': None,
                        'path': image_path,
                        'loaded_at': time.time()
                    }
                    
                    # Chama callback se fornecido
                    if callback:
                        callback(image_id, True, None)
                        
                except Exception as e:
                    logging.error(f"Erro ao carregar imagem {image_path}: {e}")
                    if callback:
                        callback(image_id, False, str(e))
                
                self.loading_queue.task_done()
                
            except queue.Empty:
                continue
            except Exception as e:
                logging.error(f"Erro no worker de carregamento: {e}")
    
    def _load_image_safe(self, image_path):
        """Carrega imagem de forma segura"""
        # Verifica se o arquivo existe
        if not Path(image_path).exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {image_path}")
        
        # Carrega imagem
        image = Image.open(image_path)
        
        # Verifica se a imagem é válida
        if image.size[0] <= 0 or image.size[1] <= 0:
            raise ValueError(f"Imagem inválida: {image_path}")
        
        # Converte para RGB se necessário
        if image.mode not in ('RGB', 'RGBA'):
            image = image.convert('RGB')
        
        # Redimensiona
        image.thumbnail((self.max_size, self.max_size), Image.Resampling.LANCZOS)
        
        return image
    
    def load_image_async(self, image_id, image_path, callback=None):
        """Carrega imagem de forma assíncrona"""
        task = (image_id, image_path, callback)
        self.loading_queue.put(task)
    
    def get_image(self, image_id):
        """Obtém imagem carregada"""
        if image_id in self.loaded_images:
            return self.loaded_images[image_id]
        return None
    
    def create_photo_image(self, image_id):
        """Cria PhotoImage para Tkinter"""
        if image_id in self.loaded_images:
            image_data = self.loaded_images[image_id]
            if image_data['photo'] is None:
                image_data['photo'] = ImageTk.PhotoImage(image_data['image'])
            return image_data['photo']
        return None
    
    def preload_images(self, image_paths, callback=None):
        """Pré-carrega múltiplas imagens"""
        for i, path in enumerate(image_paths):
            self.load_image_async(f"preload_{i}", path, callback)
    
    def clear_cache(self, max_age=300):
        """Limpa cache de imagens antigas"""
        current_time = time.time()
        to_remove = []
        
        for image_id, image_data in self.loaded_images.items():
            if current_time - image_data['loaded_at'] > max_age:
                to_remove.append(image_id)
        
        for image_id in to_remove:
            del self.loaded_images[image_id]
        
        logging.info(f"Cache limpo: {len(to_remove)} imagens removidas")
    
    def stop(self):
        """Para o carregador"""
        self.loading_queue.put(None)  # Sinal para parar
        if self.loading_thread:
            self.loading_thread.join(timeout=5)

# Instância global
_image_loader = None

def get_image_loader():
    """Obtém instância global do carregador"""
    global _image_loader
    if _image_loader is None:
        _image_loader = AsyncImageLoader()
    return _image_loader
