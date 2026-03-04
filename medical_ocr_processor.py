#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Processador OCR especializado para documentos médicos
Extrai: Nome do Paciente, Data de Nascimento, Data de Atendimento e Ultrassom (US)
"""

import re
import logging
from typing import Dict, Optional
from datetime import datetime
import cv2
import numpy as np
from PIL import Image, ImageEnhance, ImageFilter
import pytesseract
import easyocr

class MedicalOCRProcessor:
    def __init__(self, use_easyocr=True):
        """
        Inicializa o processador OCR médico
        Args:
            use_easyocr: Se True, usa EasyOCR, senão usa Tesseract
        """
        self.use_easyocr = use_easyocr
        self.logger = logging.getLogger(__name__)
        
        # Padrões específicos para documentos médicos
        self.medical_patterns = {
            # Nomes de paciente (variações)
            'paciente': [
                r'PACIENTE:\s*([A-Z\s]+?)(?=\n|$)',
                r'Nome:\s*([A-Z][a-z\s]+?)(?=\n|$)',
                r'Paciente:\s*([A-Z][a-z\s]+?)(?=\n|$)',
                r'Paciente\s+([A-Z][a-z\s]+?)(?=\n|$)',
                r'Nome\s+do\s+Paciente:\s*([A-Z][a-z\s]+?)(?=\n|$)',
                r'Paciente\s*[:\-]?\s*([A-Z][a-z\s]+?)(?=\n|$)',
            ],
            
            # Data de nascimento
            'data_nascimento': [
                r'Data\s+de\s+Nascimento:\s*(\d{2}[\/\-]\d{2}[\/\-]\d{4})',
                r'DN:\s*(\d{2}[\/\-]\d{2}[\/\-]\d{4})',
                r'Nascimento:\s*(\d{2}[\/\-]\d{2}[\/\-]\d{4})',
                r'Nasc:\s*(\d{2}[\/\-]\d{2}[\/\-]\d{4})',
                r'Data\s+Nascimento:\s*(\d{2}[\/\-]\d{2}[\/\-]\d{4})',
            ],
            
            # Data de atendimento/exame
            'data_atendimento': [
                r'Data\s+do\s+Atendimento:\s*(\d{2}[\/\-]\d{2}[\/\-]\d{4})',
                r'Data\s+de\s+Atendimento:\s*(\d{2}[\/\-]\d{2}[\/\-]\d{4})',
                r'Data:\s*(\d{2}[\/\-]\d{2}[\/\-]\d{4})',
                r'Atendimento:\s*(\d{2}[\/\-]\d{2}[\/\-]\d{4})',
                r'Exame\s+em:\s*(\d{2}[\/\-]\d{2}[\/\-]\d{4})',
                r'Data\s+do\s+Exame:\s*(\d{2}[\/\-]\d{2}[\/\-]\d{4})',
            ],
            
            # Ultrassom/US
            'ultrassom': [
                r'Ultrassom[:\s]*([A-Z\s]+?)(?=\n|$)',
                r'US[:\s]*([A-Z\s]+?)(?=\n|$)',
                r'Ultrassonografia[:\s]*([A-Z\s]+?)(?=\n|$)',
                r'U\.S\.[:\s]*([A-Z\s]+?)(?=\n|$)',
                r'Ultrassom\s*([A-Z\s]+?)(?=\n|$)',
                r'Médico\s+US[:\s]*([A-Z\s]+?)(?=\n|$)',
                r'Executor[:\s]*([A-Z\s]+?)(?=\n|$)',
                r'Profissional[:\s]*([A-Z\s]+?)(?=\n|$)',
                r'Operador[:\s]*([A-Z\s]+?)(?=\n|$)',
            ]
        }
        
        # Inicializa OCR
        if use_easyocr:
            try:
                self.ocr_reader = easyocr.Reader(['pt'], gpu=False)
                self.logger.info("EasyOCR inicializado para processamento médico")
            except Exception as e:
                self.logger.error(f"Erro ao inicializar EasyOCR: {e}")
                self.use_easyocr = False
        
        if not self.use_easyocr:
            try:
                # Configura Tesseract para português
                pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
                self.logger.info("Tesseract configurado para processamento médico")
            except Exception as e:
                self.logger.error(f"Erro ao configurar Tesseract: {e}")
    
    def preprocess_medical_image(self, image_path: str) -> np.ndarray:
        """
        Pré-processamento otimizado para documentos médicos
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
            
            # Melhora de contraste
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8,8))
            enhanced = clahe.apply(gray)
            
            # Redução de ruído
            denoised = cv2.bilateralFilter(enhanced, 9, 75, 75)
            
            # Binarização adaptativa
            binary = cv2.adaptiveThreshold(
                denoised, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
                cv2.THRESH_BINARY, 11, 2
            )
            
            # Morfologia para limpar ruídos
            kernel = np.ones((2,2), np.uint8)
            cleaned = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)
            
            self.logger.info("Imagem médica pré-processada com sucesso")
            return cleaned
            
        except Exception as e:
            self.logger.error(f"Erro no pré-processamento: {e}")
            raise
    
    def extract_text_with_ocr(self, image_path: str) -> str:
        """
        Extrai texto usando OCR configurado
        Args:
            image_path: Caminho da imagem
        Returns:
            Texto extraído
        """
        try:
            if self.use_easyocr:
                # Usa EasyOCR
                result = self.ocr_reader.readtext(image_path)
                text = ' '.join([item[1] for item in result])
            else:
                # Usa Tesseract
                img = cv2.imread(image_path)
                text = pytesseract.image_to_string(img, lang='por', config='--psm 6')
            
            return text.strip()
            
        except Exception as e:
            self.logger.error(f"Erro na extração OCR: {e}")
            return ""
    
    def extract_medical_data(self, image_path: str) -> Dict[str, str]:
        """
        Extrai dados específicos de documento médico
        Args:
            image_path: Caminho da imagem
        Returns:
            Dicionário com dados extraídos
        """
        try:
            self.logger.info(f"Processando documento médico: {image_path}")
            
            # Pré-processa imagem
            processed_img = self.preprocess_medical_image(image_path)
            
            # Salva imagem processada temporariamente
            temp_path = "temp_medical_processed.png"
            cv2.imwrite(temp_path, processed_img)
            
            # Extrai texto
            text = self.extract_text_with_ocr(temp_path)
            
            # Limpa arquivo temporário
            import os
            if os.path.exists(temp_path):
                os.remove(temp_path)
            
            # Extrai dados específicos
            medical_data = {}
            
            # Extrai nome do paciente
            medical_data['nome_paciente'] = self.extract_paciente_name(text)
            
            # Extrai data de nascimento
            medical_data['data_nascimento'] = self.extract_data_nascimento(text)
            
            # Extrai data de atendimento
            medical_data['data_atendimento'] = self.extract_data_atendimento(text)
            
            # Extrai ultrassom/US
            medical_data['ultrassom'] = self.extract_ultrassom(text)
            
            # Adiciona texto bruto para referência
            medical_data['texto_completo'] = text
            
            # Validação básica
            medical_data = self.validate_medical_data(medical_data)
            
            self.logger.info(f"Dados médicos extraídos: {list(medical_data.keys())}")
            return medical_data
            
        except Exception as e:
            self.logger.error(f"Erro na extração de dados médicos: {e}")
            return {}
    
    def extract_paciente_name(self, text: str) -> Optional[str]:
        """Extrai nome do paciente"""
        try:
            for pattern in self.medical_patterns['paciente']:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    name = match.group(1).strip()
                    # Limpa e formata nome
                    name = re.sub(r'\s+', ' ', name)  # Remove espaços múltiplos
                    name = name.title()  # Capitaliza
                    if len(name) > 2:  # Nome válido
                        self.logger.info(f"Nome do paciente encontrado: {name}")
                        return name
            
            # Heurística: procura por linhas com nomes próprios
            lines = text.split('\n')
            for line in lines:
                line = line.strip()
                # Verifica se parece com nome (inicia com maiúscula, tem espaços)
                if re.match(r'^[A-Z][a-z]+\s+[A-Z][a-z]+', line):
                    if len(line) > 5 and len(line) < 50:  # Tamanho razoável
                        self.logger.info(f"Nome encontrado por heurística: {line}")
                        return line.title()
            
            return None
            
        except Exception as e:
            self.logger.error(f"Erro ao extrair nome do paciente: {e}")
            return None
    
    def extract_data_nascimento(self, text: str) -> Optional[str]:
        """Extrai data de nascimento"""
        try:
            for pattern in self.medical_patterns['data_nascimento']:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    date = match.group(1).strip()
                    # Normaliza formato
                    date = self.normalize_date(date)
                    self.logger.info(f"Data de nascimento encontrada: {date}")
                    return date
            
            return None
            
        except Exception as e:
            self.logger.error(f"Erro ao extrair data de nascimento: {e}")
            return None
    
    def extract_data_atendimento(self, text: str) -> Optional[str]:
        """Extrai data de atendimento"""
        try:
            for pattern in self.medical_patterns['data_atendimento']:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    date = match.group(1).strip()
                    # Normaliza formato
                    date = self.normalize_date(date)
                    self.logger.info(f"Data de atendimento encontrada: {date}")
                    return date
            
            return None
            
        except Exception as e:
            self.logger.error(f"Erro ao extrair data de atendimento: {e}")
            return None
    
    def extract_ultrassom(self, text: str) -> Optional[str]:
        """Extrai nome do profissional de ultrassom"""
        try:
            for pattern in self.medical_patterns['ultrassom']:
                match = re.search(pattern, text, re.IGNORECASE)
                if match:
                    us_name = match.group(1).strip()
                    # Limpa e formata
                    us_name = re.sub(r'\s+', ' ', us_name)
                    us_name = us_name.title()
                    if len(us_name) > 2:
                        self.logger.info(f"Ultrassom encontrado: {us_name}")
                        return us_name
            
            return None
            
        except Exception as e:
            self.logger.error(f"Erro ao extrair ultrassom: {e}")
            return None
    
    def normalize_date(self, date_str: str) -> str:
        """Normaliza formato de data"""
        try:
            # Remove espaços extras
            date_str = date_str.strip()
            
            # Padrões comuns
            formats = ['%d/%m/%Y', '%d-%m-%Y', '%d/%m/%y', '%d-%m-%y']
            
            for fmt in formats:
                try:
                    date_obj = datetime.strptime(date_str, fmt)
                    # Retorna formato padrão
                    return date_obj.strftime('%d/%m/%Y')
                except ValueError:
                    continue
            
            # Se não conseguir parsear, retorna original
            return date_str
            
        except Exception:
            return date_str
    
    def validate_medical_data(self, data: Dict[str, str]) -> Dict[str, str]:
        """Valida e limpa dados médicos"""
        try:
            validated = {}
            
            # Nome do paciente
            if 'nome_paciente' in data and data['nome_paciente']:
                name = data['nome_paciente'].strip()
                if len(name) > 2:
                    validated['nome_paciente'] = name
            
            # Data de nascimento
            if 'data_nascimento' in data and data['data_nascimento']:
                birth_date = data['data_nascimento'].strip()
                if self.is_valid_date(birth_date):
                    validated['data_nascimento'] = birth_date
            
            # Data de atendimento
            if 'data_atendimento' in data and data['data_atendimento']:
                attendance_date = data['data_atendimento'].strip()
                if self.is_valid_date(attendance_date):
                    validated['data_atendimento'] = attendance_date
            
            # Ultrassom
            if 'ultrassom' in data and data['ultrassom']:
                us = data['ultrassom'].strip()
                if len(us) > 2:
                    validated['ultrassom'] = us
            
            # Mantém texto completo
            if 'texto_completo' in data:
                validated['texto_completo'] = data['texto_completo']
            
            return validated
            
        except Exception as e:
            self.logger.error(f"Erro na validação: {e}")
            return data
    
    def is_valid_date(self, date_str: str) -> bool:
        """Verifica se a data é válida"""
        try:
            formats = ['%d/%m/%Y', '%d-%m-%Y']
            for fmt in formats:
                try:
                    datetime.strptime(date_str, fmt)
                    return True
                except ValueError:
                    continue
            return False
        except Exception:
            return False
    
    def process_multiple_medical_images(self, image_paths: list) -> list:
        """
        Processa múltiplas imagens médicas
        Args:
            image_paths: Lista de caminhos de imagens
        Returns:
            Lista de dados extraídos
        """
        results = []
        
        for image_path in image_paths:
            try:
                data = self.extract_medical_data(image_path)
                data['arquivo'] = image_path
                results.append(data)
            except Exception as e:
                self.logger.error(f"Erro ao processar {image_path}: {e}")
                results.append({
                    'arquivo': image_path,
                    'erro': str(e)
                })
        
        return results
    
    def generate_medical_report(self, results: list) -> str:
        """
        Gera relatório dos dados médicos extraídos
        Args:
            results: Lista de resultados do processamento
        Returns:
            Relatório formatado
        """
        report = "=== RELATÓRIO DE PROCESSAMENTO MÉDICO ===\n\n"
        
        for i, result in enumerate(results, 1):
            report += f"--- DOCUMENTO {i} ---\n"
            report += f"Arquivo: {result.get('arquivo', 'N/A')}\n"
            
            if 'erro' in result:
                report += f"ERRO: {result['erro']}\n"
            else:
                report += f"Nome do Paciente: {result.get('nome_paciente', 'Não encontrado')}\n"
                report += f"Data de Nascimento: {result.get('data_nascimento', 'Não encontrada')}\n"
                report += f"Data de Atendimento: {result.get('data_atendimento', 'Não encontrada')}\n"
                report += f"Ultrassom (US): {result.get('ultrassom', 'Não encontrado')}\n"
            
            report += "\n" + "="*50 + "\n\n"
        
        return report

# Função de teste
def test_medical_ocr():
    """Testa o processador médico"""
    processor = MedicalOCRProcessor(use_easyocr=True)
    
    # Testa com uma imagem (substitua pelo caminho real)
    test_image = "exemplo_medico.jpg"  # Substitua
    
    if os.path.exists(test_image):
        print("🏥 Testando OCR Médico...")
        result = processor.extract_medical_data(test_image)
        
        print("\n📋 Dados Extraídos:")
        for key, value in result.items():
            print(f"{key}: {value}")
        
        print("\n📄 Relatório:")
        print(processor.generate_medical_report([result]))
    else:
        print(f"❌ Imagem de teste não encontrada: {test_image}")

if __name__ == "__main__":
    import os
    test_medical_ocr()
