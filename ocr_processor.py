#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Módulo de processamento OCR para extração de dados de imagens
Responsável por ler imagens e extrair informações textuais
"""

import cv2
import numpy as np
import pytesseract
import easyocr
import re
import logging
from PIL import Image, ImageEnhance, ImageFilter
from typing import Dict, List, Tuple, Optional
import os

class OCRProcessor:
    def __init__(self, use_easyocr=True):
        """
        Inicializa o processador OCR
        Args:
            use_easyocr: Se True, usa EasyOCR, senão usa Tesseract
        """
        self.use_easyocr = use_easyocr
        self.logger = logging.getLogger(__name__)
        
        # Configuração do Tesseract
        pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
        
        # Inicializa EasyOCR se selecionado
        if use_easyocr:
            try:
                self.reader = easyocr.Reader(['pt'], gpu=False)
                self.logger.info("EasyOCR inicializado com sucesso")
            except Exception as e:
                self.logger.error(f"Erro ao inicializar EasyOCR: {e}")
                self.use_easyocr = False
        
        # Padrões regex para extração
        self.patterns = {
            'cpf': r'\b\d{3}\.?\d{3}\.?\d{3}-?\d{2}\b',
            'rg': r'\b\d{1,2}\.?\d{3}\.?\d{3}-?[A-Z0-9]\b|\b\d{7,9}\b',
            'data_nascimento': r'\b\d{2}[\/\-]\d{2}[\/\-]\d{4}\b',
            'telefone': r'\(?\d{2}\)?\s?\d{4,5}-?\d{4}',
            'cep': r'\b\d{5}-?\d{3}\b',
            'matricula': r'\b[A-Z]{0,3}\d{6,10}\b|\b\d{6,10}\b'
        }
        
    def preprocess_image(self, image_path: str) -> np.ndarray:
        """
        Pré-processa a imagem para melhorar OCR
        Args:
            image_path: Caminho da imagem
        Returns:
            Imagem pré-processada
        """
        try:
            # Carrega imagem
            img = cv2.imread(image_path)
            if img is None:
                raise ValueError(f"Não foi possível carregar a imagem: {image_path}")
            
            # Converte para escala de cinza
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Aplica filtro de ruído
            denoised = cv2.fastNlMeansDenoising(gray)
            
            # Aumenta contraste
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
            enhanced = clahe.apply(denoised)
            
            # Binarização adaptativa
            binary = cv2.adaptiveThreshold(
                enhanced, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                cv2.THRESH_BINARY, 11, 2
            )
            
            # Correção de rotação (skew correction)
            corrected = self.correct_skew(binary)
            
            self.logger.info(f"Imagem pré-processada: {image_path}")
            return corrected
            
        except Exception as e:
            self.logger.error(f"Erro no pré-processamento: {e}")
            return cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
    
    def correct_skew(self, image: np.ndarray) -> np.ndarray:
        """
        Corrige rotação da imagem
        Args:
            image: Imagem em escala de cinza
        Returns:
            Imagem com rotação corrigida
        """
        try:
            # Detecta bordas
            edges = cv2.Canny(image, 50, 150, apertureSize=3)
            
            # Detecta linhas usando Hough Transform
            lines = cv2.HoughLinesP(edges, 1, np.pi/180, 100, minLineLength=100, maxLineGap=10)
            
            if lines is not None:
                angles = []
                for line in lines:
                    x1, y1, x2, y2 = line[0]
                    angle = np.arctan2(y2 - y1, x2 - x1) * 180 / np.pi
                    angles.append(angle)
                
                # Calcula mediana dos ângulos
                median_angle = np.median(angles)
                
                # Corrige rotação
                if abs(median_angle) > 1:
                    (h, w) = image.shape[:2]
                    center = (w // 2, h // 2)
                    M = cv2.getRotationMatrix2D(center, median_angle, 1.0)
                    rotated = cv2.warpAffine(image, M, (w, h), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
                    return rotated
            
            return image
            
        except Exception as e:
            self.logger.warning(f"Erro na correção de rotação: {e}")
            return image
    
    def extract_text_tesseract(self, image: np.ndarray) -> str:
        """
        Extrai texto usando Tesseract
        Args:
            image: Imagem pré-processada
        Returns:
            Texto extraído
        """
        try:
            # Configuração do Tesseract para português
            custom_config = r'--oem 3 --psm 6 -l por+eng'
            text = pytesseract.image_to_string(image, config=custom_config)
            return text.strip()
        except Exception as e:
            self.logger.error(f"Erro no Tesseract: {e}")
            return ""
    
    def extract_text_easyocr(self, image: np.ndarray) -> str:
        """
        Extrai texto usando EasyOCR
        Args:
            image: Imagem pré-processada
        Returns:
            Texto extraído
        """
        try:
            results = self.reader.readtext(image)
            text = " ".join([result[1] for result in results])
            return text.strip()
        except Exception as e:
            self.logger.error(f"Erro no EasyOCR: {e}")
            return ""
    
    def extract_text(self, image_path: str) -> str:
        """
        Extrai texto da imagem
        Args:
            image_path: Caminho da imagem
        Returns:
            Texto extraído
        """
        try:
            # Pré-processa imagem
            processed_img = self.preprocess_image(image_path)
            
            # Extrai texto
            if self.use_easyocr:
                text = self.extract_text_easyocr(processed_img)
            else:
                text = self.extract_text_tesseract(processed_img)
            
            self.logger.info(f"Texto extraído de {os.path.basename(image_path)}: {len(text)} caracteres")
            return text
            
        except Exception as e:
            self.logger.error(f"Erro ao extrair texto de {image_path}: {e}")
            return ""
    
    def extract_structured_data(self, text: str) -> Dict[str, str]:
        """
        Extrai dados estruturados do texto
        Args:
            text: Texto extraído da imagem
        Returns:
            Dicionário com dados estruturados
        """
        data = {}
        
        try:
            # Extrai CPF
            cpf_match = re.search(self.patterns['cpf'], text)
            if cpf_match:
                data['cpf'] = self.clean_cpf(cpf_match.group())
            
            # Extrai RG
            rg_match = re.search(self.patterns['rg'], text)
            if rg_match:
                data['rg'] = rg_match.group()
            
            # Extrai data de nascimento
            date_match = re.search(self.patterns['data_nascimento'], text)
            if date_match:
                data['data_nascimento'] = self.normalize_date(date_match.group())
            
            # Extrai telefone
            phone_match = re.search(self.patterns['telefone'], text)
            if phone_match:
                data['telefone'] = self.normalize_phone(phone_match.group())
            
            # Extrai CEP
            cep_match = re.search(self.patterns['cep'], text)
            if cep_match:
                data['cep'] = cep_match.group()
            
            # Extrai matrícula
            matricula_match = re.search(self.patterns['matricula'], text)
            if matricula_match:
                data['matricula'] = matricula_match.group()
            
            # Extrai nome (heurística simples)
            data['nome'] = self.extract_name(text)
            
            # Extrai endereço (heurística simples)
            data['endereco'] = self.extract_address(text)
            
            # Extrai email
            email_match = re.search(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b', text)
            if email_match:
                data['email'] = email_match.group()
            
            self.logger.info(f"Dados estruturados extraídos: {list(data.keys())}")
            return data
            
        except Exception as e:
            self.logger.error(f"Erro na extração estruturada: {e}")
            return {}
    
    def extract_name(self, text: str) -> str:
        """
        Extrai nome do texto usando heurística
        Args:
            text: Texto completo
        Returns:
            Nome extraído
        """
        try:
            # Procura por padrões comuns de nome
            lines = text.split('\n')
            for line in lines:
                line = line.strip()
                # Ignora linhas muito curtas ou muito longas
                if 5 <= len(line) <= 50:
                    # Verifica se contém apenas letras e espaços
                    if re.match(r'^[A-Za-zÀ-ÿ\s]+$', line):
                        # Verifica se tem pelo menos duas palavras
                        words = line.split()
                        if len(words) >= 2:
                            return line.title()
            
            return ""
            
        except Exception as e:
            self.logger.error(f"Erro na extração de nome: {e}")
            return ""
    
    def extract_address(self, text: str) -> str:
        """
        Extrai endereço do texto
        Args:
            text: Texto completo
        Returns:
            Endereço extraído
        """
        try:
            # Procura por padrões de endereço
            address_patterns = [
                r'(?:Rua|Avenida|Alameda|Travessa|Praia|Praça)\s+[A-Za-zÀ-ÿ\s\d\.,-]+',
                r'[A-Za-zÀ-ÿ\s]+\s+\d+[\s\-,A-Za-zÀ-ÿ]*',
                r'\b\d{5}-?\d{3}\b.*'  # Linha que começa com CEP
            ]
            
            for pattern in address_patterns:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    return match.group().strip()
            
            return ""
            
        except Exception as e:
            self.logger.error(f"Erro na extração de endereço: {e}")
            return ""
    
    def clean_cpf(self, cpf: str) -> str:
        """
        Limpa e formata CPF
        Args:
            cpf: CPF bruto
        Returns:
            CPF formatado
        """
        # Remove caracteres não numéricos
        numbers = re.sub(r'[^\d]', '', cpf)
        
        # Verifica se tem 11 dígitos
        if len(numbers) == 11:
            return f"{numbers[:3]}.{numbers[3:6]}.{numbers[6:9]}-{numbers[9:]}"
        
        return cpf
    
    def normalize_date(self, date_str: str) -> str:
        """
        Normaliza formato de data
        Args:
            date_str: Data bruta
        Returns:
            Data normalizada (DD/MM/YYYY)
        """
        # Remove caracteres não numéricos
        numbers = re.sub(r'[^\d]', '', date_str)
        
        if len(numbers) == 8:
            return f"{numbers[:2]}/{numbers[2:4]}/{numbers[4:]}"
        
        return date_str
    
    def normalize_phone(self, phone: str) -> str:
        """
        Normaliza formato de telefone
        Args:
            phone: Telefone bruto
        Returns:
            Telefone formatado
        """
        # Remove caracteres não numéricos
        numbers = re.sub(r'[^\d]', '', phone)
        
        if len(numbers) == 10:
            return f"({numbers[:2]}) {numbers[2:6]}-{numbers[6:]}"
        elif len(numbers) == 11:
            return f"({numbers[:2]}) {numbers[2:7]}-{numbers[7:]}"
        
        return phone
    
    def validate_cpf(self, cpf: str) -> bool:
        """
        Valida CPF
        Args:
            cpf: CPF a ser validado
        Returns:
            True se válido, False caso contrário
        """
        try:
            # Remove caracteres não numéricos
            numbers = re.sub(r'[^\d]', '', cpf)
            
            # Verifica se tem 11 dígitos
            if len(numbers) != 11:
                return False
            
            # Verifica se todos os dígitos são iguais
            if numbers == numbers[0] * 11:
                return False
            
            # Cálculo dos dígitos verificadores
            sum1 = sum(int(numbers[i]) * (10 - i) for i in range(9))
            digit1 = 11 - (sum1 % 11)
            if digit1 > 9:
                digit1 = 0
            
            sum2 = sum(int(numbers[i]) * (11 - i) for i in range(10))
            digit2 = 11 - (sum2 % 11)
            if digit2 > 9:
                digit2 = 0
            
            return numbers[-2:] == f"{digit1}{digit2}"
            
        except Exception as e:
            self.logger.error(f"Erro na validação de CPF: {e}")
            return False
    
    def process_image(self, image_path: str) -> Dict[str, str]:
        """
        Processa imagem completa e extrai dados
        Args:
            image_path: Caminho da imagem
        Returns:
            Dicionário com dados extraídos
        """
        try:
            # Extrai texto
            text = self.extract_text(image_path)
            
            if not text:
                self.logger.warning(f"Nenhum texto extraído de {image_path}")
                return {}
            
            # Extrai dados estruturados
            data = self.extract_structured_data(text)
            
            # Adiciona metadados
            data['arquivo_origem'] = os.path.basename(image_path)
            data['texto_completo'] = text
            
            # Valida CPF se presente
            if 'cpf' in data:
                data['cpf_valido'] = self.validate_cpf(data['cpf'])
            
            self.logger.info(f"Processamento concluído: {os.path.basename(image_path)}")
            return data
            
        except Exception as e:
            self.logger.error(f"Erro no processamento da imagem {image_path}: {e}")
            return {'error': str(e), 'arquivo_origem': os.path.basename(image_path)}
