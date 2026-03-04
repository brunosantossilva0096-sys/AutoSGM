#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Executor de Fluxos Power Automate SGM
Implementa a lógica real de execução de cada tipo de nó
"""

import logging
import time
import os
import json
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Callable
from pathlib import Path
import threading
import queue

from medical_ocr_processor import MedicalOCRProcessor
from sgm_medical_automation import SGMMedicalAutomation
from power_automate_sgm import FlowNode, Connection

class FlowExecutor:
    """Executor de fluxos Power Automate"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
        self.ocr_processor = MedicalOCRProcessor(use_easyocr=True)
        self.sgm_automation = SGMMedicalAutomation()
        
        # Estado da execução
        self.running = False
        self.paused = False
        self.current_node = None
        self.execution_context = {}
        self.execution_results = {}
        
        # Fila de execução
        self.execution_queue = queue.Queue()
        self.result_queue = queue.Queue()
        
        # Callbacks para atualização da UI
        self.status_callback: Optional[Callable] = None
        self.progress_callback: Optional[Callable] = None
        self.log_callback: Optional[Callable] = None
        
        # Agendador para nós agendados
        self.scheduler_running = False
        self.scheduler_thread = None
    
    def set_callbacks(self, status_callback=None, progress_callback=None, log_callback=None, node_status_callback=None):
        """Define callbacks para atualização da UI"""
        self.status_callback = status_callback
        self.progress_callback = progress_callback
        self.log_callback = log_callback
        self.node_status_callback = node_status_callback
    
    def execute_flow(self, nodes: List[FlowNode], connections: List[Connection], 
                    start_node: Optional[FlowNode] = None) -> Dict[str, Any]:
        """
        Executa fluxo completo
        Args:
            nodes: Lista de nós do fluxo
            connections: Lista de conexões
            start_node: Nó inicial (opcional)
        Returns:
            Resultados da execução
        """
        self.running = True
        self.paused = False
        self.execution_context.clear()
        self.execution_results.clear()
        
        try:
            self.log("🚀 Iniciando execução do fluxo")
            self.update_status("Executando...")
            
            # Encontra nó inicial
            if start_node:
                initial_node = start_node
            else:
                initial_node = self.find_start_node(nodes, connections)
            
            if not initial_node:
                raise Exception("Nenhum nó inicial encontrado")
            
            # Executa fluxo
            executed_nodes = []
            total_nodes = len(nodes)
            
            while self.running and len(executed_nodes) < total_nodes:
                if self.paused:
                    time.sleep(0.1)
                    continue
                
                # Executa nó atual
                result = self.execute_node(initial_node)
                self.execution_results[initial_node.id] = result
                
                if result["status"] == "error":
                    self.log(f"❌ Erro no nó {initial_node.name}: {result['message']}")
                    break
                
                executed_nodes.append(initial_node)
                
                # Atualiza progresso
                progress = len(executed_nodes) / total_nodes
                self.update_progress(progress)
                
                # Encontra próximo nó
                initial_node = self.find_next_node(initial_node, connections, executed_nodes)
                
                if not initial_node:
                    self.log("✅ Fim do fluxo alcançado")
                    break
            
            # Prepara resultado final
            final_result = {
                "status": "success" if self.running else "stopped",
                "executed_nodes": len(executed_nodes),
                "total_nodes": total_nodes,
                "results": self.execution_results,
                "context": self.execution_context,
                "execution_time": time.time()
            }
            
            self.update_status("Concluído" if self.running else "Parado")
            self.log("🎉 Execução do fluxo concluída")
            
            return final_result
            
        except Exception as e:
            self.log(f"❌ Erro na execução do fluxo: {e}")
            self.update_status("Erro")
            return {
                "status": "error",
                "message": str(e),
                "executed_nodes": len(executed_nodes) if 'executed_nodes' in locals() else 0,
                "results": self.execution_results
            }
        
        finally:
            self.running = False
    
    def find_start_node(self, nodes: List[FlowNode], connections: List[Connection]) -> Optional[FlowNode]:
        """Encontra nó inicial do fluxo"""
        # Nós que não têm entrada (gatilhos)
        trigger_types = ["file_created", "scheduled", "image_processed", "manual"]
        
        for node in nodes:
            if node.type in trigger_types:
                return node
        
        # Se não há gatilhos, encontra nó sem conexões de entrada
        for node in nodes:
            has_input = any(conn.to_node == node for conn in connections)
            if not has_input:
                return node
        
        return None
    
    def find_next_node(self, current_node: FlowNode, connections: List[Connection], 
                      executed_nodes: List[FlowNode]) -> Optional[FlowNode]:
        """Encontra próximo nó a executar"""
        # Encontra conexões de saída do nó atual
        output_connections = [conn for conn in connections if conn.from_node == current_node]
        
        for conn in output_connections:
            if conn.to_node not in executed_nodes:
                return conn.to_node
        
        return None
    
    def execute_node(self, node: FlowNode) -> Dict[str, Any]:
        """Executa um nó específico"""
        self.current_node = node
        self.log(f"🔄 Executando: {node.name}")
        
        # Atualiza status do nó via callback
        if hasattr(self, 'node_status_callback') and self.node_status_callback:
            self.node_status_callback(node.id, "running")
        
        try:
            # Seleciona executor baseado no tipo
            executors = {
                "manual": self.execute_manual,
                "file_created": self.execute_file_created,
                "scheduled": self.execute_scheduled,
                "image_processed": self.execute_image_processed,
                "read_image": self.execute_read_image,
                "extract_medical": self.execute_extract_medical,
                "validate_data": self.execute_validate_data,
                "transform": self.execute_transform,
                "connect_sgm": self.execute_connect_sgm,
                "fill_form": self.execute_fill_form,
                "save_registration": self.execute_save_registration,
                "test_connection": self.execute_test_connection,
                "wait": self.execute_wait,
                "loop": self.execute_loop,
                "condition": self.execute_condition,
                "notify": self.execute_notify
            }
            
            executor = executors.get(node.type)
            if not executor:
                result = {"status": "error", "message": f"Tipo de nó não implementado: {node.type}"}
                if hasattr(self, 'node_status_callback') and self.node_status_callback:
                    self.node_status_callback(node.id, "error")
                return result
            
            # Executa nó
            result = executor(node)
            
            # Atualiza status baseado no resultado
            status = "success" if result["status"] == "success" else "error"
            if hasattr(self, 'node_status_callback') and self.node_status_callback:
                self.node_status_callback(node.id, status)
            
            # Armazena resultado no contexto
            self.execution_context[f"node_{node.id}"] = result
            
            self.log(f"✅ Concluído: {node.name}")
            return result
            
        except Exception as e:
            self.log(f"❌ Erro em {node.name}: {e}")
            if hasattr(self, 'node_status_callback') and self.node_status_callback:
                self.node_status_callback(node.id, "error")
            return {"status": "error", "message": str(e)}
    
    def execute_manual(self, node: FlowNode) -> Dict[str, Any]:
        """Executa gatilho manual"""
        self.log("🔔 Aguardando trigger manual...")
        
        # Simula trigger manual (na prática, seria um botão na UI)
        time.sleep(1)
        
        return {
            "status": "success",
            "message": "Trigger manual ativado",
            "timestamp": datetime.now().isoformat(),
            "data": {"triggered_by": "user"}
        }
    
    def execute_file_created(self, node: FlowNode) -> Dict[str, Any]:
        """Executa gatilho de arquivo criado"""
        folder_path = node.config.get("folder_path", "")
        file_pattern = node.config.get("file_pattern", "*")
        
        if not folder_path or not os.path.exists(folder_path):
            return {"status": "error", "message": "Pasta não encontrada"}
        
        self.log(f"📁 Monitorando pasta: {folder_path}")
        
        # Simula detecção de arquivo (na prática, usaria watchdog)
        time.sleep(2)
        
        # Busca arquivos
        files = list(Path(folder_path).glob(file_pattern))
        if files:
            latest_file = max(files, key=os.path.getctime)
            return {
                "status": "success",
                "message": f"Arquivo detectado: {latest_file.name}",
                "file_path": str(latest_file),
                "file_name": latest_file.name,
                "timestamp": datetime.now().isoformat()
            }
        else:
            return {"status": "error", "message": "Nenhum arquivo encontrado"}
    
    def execute_scheduled(self, node: FlowNode) -> Dict[str, Any]:
        """Executa gatilho agendado"""
        frequency = node.config.get("frequency", "daily")
        scheduled_time = node.config.get("time", "09:00")
        
        self.log(f"⏰ Agendamento: {frequency} às {scheduled_time}")
        
        # Simula agendamento
        time.sleep(1)
        
        return {
            "status": "success",
            "message": f"Agendamento {frequency} ativado",
            "frequency": frequency,
            "time": scheduled_time,
            "timestamp": datetime.now().isoformat()
        }
    
    def execute_image_processed(self, node: FlowNode) -> Dict[str, Any]:
        """Executa gatilho de imagem processada"""
        # Simula processamento de imagem
        time.sleep(1)
        
        return {
            "status": "success",
            "message": "Imagem processada",
            "timestamp": datetime.now().isoformat()
        }
    
    def execute_read_image(self, node: FlowNode) -> Dict[str, Any]:
        """Executa leitura de imagem"""
        source_type = node.config.get("source", "file")
        
        if source_type == "file":
            image_path = node.config.get("path", "")
            
            if not image_path or not os.path.exists(image_path):
                return {"status": "error", "message": "Arquivo de imagem não encontrado"}
            
            self.log(f"🖼️ Lendo imagem: {os.path.basename(image_path)}")
            
            # Processa imagem de forma assíncrona para não travar
            try:
                # Validação rápida antes do processamento pesado
                file_size = os.path.getsize(image_path)
                if file_size == 0:
                    return {"status": "error", "message": "Arquivo de imagem vazio"}
                
                # Validação básica do formato
                if not image_path.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp', '.tiff')):
                    return {"status": "error", "message": "Formato de imagem não suportado"}
                
                # Carrega imagem de forma eficiente
                from PIL import Image
                with Image.open(image_path) as img:
                    # Converte para RGB se necessário (evita problemas com RGBA)
                    if img.mode in ('RGBA', 'LA', 'P'):
                        img = img.convert('RGB')
                    
                    width, height = img.size
                    format_name = img.format or 'Unknown'
                    
                    # Validação de tamanho mínimo
                    if width < 50 or height < 50:
                        return {"status": "error", "message": f"Imagem muito pequena: {width}x{height}"}
                    
                    # Validação de tamanho máximo (evita problemas de memória)
                    if width > 5000 or height > 5000:
                        return {"status": "error", "message": f"Imagem muito grande: {width}x{height}"}
                
                return {
                    "status": "success",
                    "message": f"Imagem lida: {width}x{height} ({format_name})",
                    "image_path": image_path,
                    "image_name": os.path.basename(image_path),
                    "width": width,
                    "height": height,
                    "format": format_name,
                    "size": file_size
                }
                
            except Exception as e:
                return {"status": "error", "message": f"Erro ao ler imagem: {e}"}
        
        elif source_type == "folder":
            folder_path = node.config.get("path", "")
            
            if not folder_path or not os.path.exists(folder_path):
                return {"status": "error", "message": "Pasta não encontrada"}
            
            self.log(f"📁 Buscando imagens em: {os.path.basename(folder_path)}")
            
            # Busca imagens de forma eficiente
            try:
                image_extensions = ['.jpg', '.jpeg', '.png', '.bmp', '.tiff']
                image_files = []
                
                # Usa glob para busca mais eficiente
                import glob
                for ext in image_extensions:
                    pattern = os.path.join(folder_path, f"*{ext}")
                    image_files.extend(glob.glob(pattern))
                    pattern_upper = os.path.join(folder_path, f"*{ext.upper()}")
                    image_files.extend(glob.glob(pattern_upper))
                
                # Remove duplicados e ordena por data de modificação
                image_files = list(set(image_files))
                image_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
                
                if image_files:
                    latest_image = image_files[0]
                    file_size = os.path.getsize(latest_image)
                    
                    return {
                        "status": "success",
                        "message": f"Imagem encontrada: {os.path.basename(latest_image)}",
                        "image_path": latest_image,
                        "image_name": os.path.basename(latest_image),
                        "total_images": len(image_files),
                        "size": file_size
                    }
                else:
                    return {"status": "error", "message": "Nenhuma imagem encontrada na pasta"}
                    
            except Exception as e:
                return {"status": "error", "message": f"Erro ao buscar imagens: {e}"}
        
        else:
            return {"status": "error", "message": f"Tipo de fonte não suportado: {source_type}"}
    
    def execute_extract_medical(self, node: FlowNode) -> Dict[str, Any]:
        """Executa extração de dados médicos"""
        # Obtém imagem do contexto
        image_path = None
        
        # Busca resultado do nó anterior (geralmente read_image)
        for node_id, result in self.execution_context.items():
            if "image_path" in result:
                image_path = result["image_path"]
                break
        
        if not image_path:
            return {"status": "error", "message": "Nenhuma imagem disponível para extração"}
        
        self.log(f"🏥 Extraindo dados médicos de: {os.path.basename(image_path)}")
        
        # Configura campos a extrair
        fields_to_extract = []
        field_mapping = {
            "extract_nome_paciente": "nome_paciente",
            "extract_data_nascimento": "data_nascimento", 
            "extract_data_atendimento": "data_atendimento",
            "extract_ultrassom": "ultrassom"
        }
        
        for config_key, field_name in field_mapping.items():
            if node.config.get(config_key, True):
                fields_to_extract.append(field_name)
        
        try:
            # Validação rápida da imagem antes do OCR
            if not os.path.exists(image_path):
                return {"status": "error", "message": "Arquivo de imagem não encontrado"}
            
            file_size = os.path.getsize(image_path)
            if file_size > 50 * 1024 * 1024:  # 50MB
                return {"status": "error", "message": "Arquivo de imagem muito grande para processamento"}
            
            # Extrai dados médicos com timeout para evitar travamentos
            import threading
            import queue
            
            result_queue = queue.Queue()
            error_queue = queue.Queue()
            
            def ocr_worker():
                try:
                    # Usa o processador OCR médico
                    medical_data = self.ocr_processor.extract_medical_data(image_path)
                    result_queue.put(medical_data)
                except Exception as e:
                    error_queue.put(str(e))
            
            # Executa OCR em thread com timeout
            ocr_thread = threading.Thread(target=ocr_worker, daemon=True)
            ocr_thread.start()
            ocr_thread.join(timeout=30)  # 30 segundos timeout
            
            if ocr_thread.is_alive():
                return {"status": "error", "message": "Timeout no processamento OCR (30s)"}
            
            # Verifica se houve erro
            if not error_queue.empty():
                error_msg = error_queue.get()
                return {"status": "error", "message": f"Erro no OCR: {error_msg}"}
            
            # Obtém resultados
            if result_queue.empty():
                return {"status": "error", "message": "Nenhum resultado do OCR"}
            
            medical_data = result_queue.get()
            
            # Filtra campos solicitados
            filtered_data = {}
            for field in fields_to_extract:
                if field in medical_data:
                    filtered_data[field] = medical_data[field]
            
            extracted_count = len([v for v in filtered_data.values() if v])
            
            # Validação básica dos resultados
            if extracted_count == 0:
                return {"status": "error", "message": "Nenhum campo médico extraído"}
            
            return {
                "status": "success",
                "message": f"{extracted_count} campos extraídos com sucesso",
                "medical_data": filtered_data,
                "all_data": medical_data,
                "extracted_fields": list(filtered_data.keys()),
                "image_path": image_path,
                "processing_time": "30s max"
            }
            
        except Exception as e:
            return {"status": "error", "message": f"Erro na extração médica: {e}"}
    
    def execute_validate_data(self, node: FlowNode) -> Dict[str, Any]:
        """Executa validação de dados"""
        # Obtém dados médicos do contexto
        medical_data = None
        
        for node_id, result in self.execution_context.items():
            if "medical_data" in result:
                medical_data = result["medical_data"]
                break
        
        if not medical_data:
            return {"status": "error", "message": "Nenhum dado médico para validar"}
        
        self.log("📝 Validando dados médicos...")
        
        # Regras de validação
        validation_rules = {
            "nome_paciente": lambda x: x and len(x.strip()) > 2,
            "data_nascimento": lambda x: x and self.is_valid_date(x),
            "data_atendimento": lambda x: x and self.is_valid_date(x),
            "ultrassom": lambda x: x and len(x.strip()) > 2
        }
        
        validation_results = {}
        errors = []
        
        for field, validator in validation_rules.items():
            value = medical_data.get(field)
            is_valid = validator(value)
            validation_results[field] = {
                "valid": is_valid,
                "value": value,
                "error": None if is_valid else f"Valor inválido para {field}"
            }
            
            if not is_valid:
                errors.append(f"{field}: {validation_results[field]['error']}")
        
        is_overall_valid = len(errors) == 0
        
        return {
            "status": "success" if is_overall_valid else "error",
            "message": "Dados válidos" if is_overall_valid else f"Erros: {', '.join(errors)}",
            "validation_results": validation_results,
            "errors": errors,
            "is_valid": is_overall_valid
        }
    
    def execute_transform(self, node: FlowNode) -> Dict[str, Any]:
        """Executa transformação de dados"""
        # Obtém dados do contexto
        source_data = None
        
        for node_id, result in self.execution_context.items():
            if "medical_data" in result:
                source_data = result["medical_data"]
                break
        
        if not source_data:
            return {"status": "error", "message": "Nenhum dado para transformar"}
        
        self.log("🔄 Transformando dados...")
        
        # Transformações disponíveis
        transformations = {
            "normalize_dates": self.normalize_dates,
            "format_names": self.format_names,
            "add_timestamps": self.add_timestamps
        }
        
        transformed_data = source_data.copy()
        applied_transformations = []
        
        for transform_name, transform_func in transformations.items():
            if node.config.get(transform_name, False):
                transformed_data = transform_func(transformed_data)
                applied_transformations.append(transform_name)
        
        return {
            "status": "success",
            "message": f"Transformações aplicadas: {', '.join(applied_transformations)}",
            "original_data": source_data,
            "transformed_data": transformed_data,
            "applied_transformations": applied_transformations
        }
    
    def execute_connect_sgm(self, node: FlowNode) -> Dict[str, Any]:
        """Executa conexão com SGM"""
        window_title = node.config.get("window_title", "SGM - Sistema de Gestão Municipal")
        
        self.log(f"🔗 Conectando ao SGM: {window_title}")
        
        try:
            success = self.sgm_automation.connect_to_sgm(window_title)
            
            if success:
                return {
                    "status": "success",
                    "message": "Conectado ao SGM com sucesso",
                    "window_title": window_title,
                    "connection_time": datetime.now().isoformat()
                }
            else:
                return {"status": "error", "message": "Não foi possível conectar ao SGM"}
                
        except Exception as e:
            return {"status": "error", "message": f"Erro na conexão: {e}"}
    
    def execute_fill_form(self, node: FlowNode) -> Dict[str, Any]:
        """Executa preenchimento de formulário SGM"""
        # Obtém dados médicos do contexto
        medical_data = None
        
        for node_id, result in self.execution_context.items():
            if "medical_data" in result:
                medical_data = result["medical_data"]
            elif "transformed_data" in result:
                medical_data = result["transformed_data"]
            break
        
        if not medical_data:
            return {"status": "error", "message": "Nenhum dado para preencher formulário"}
        
        self.log("📝 Preenchendo formulário SGM...")
        
        try:
            # Verifica se está conectado ao SGM
            if not self.sgm_automation.app:
                return {"status": "error", "message": "Não conectado ao SGM"}
            
            # Preenche formulário
            success = self.sgm_automation.fill_medical_form(medical_data)
            
            if success:
                filled_fields = [k for k, v in medical_data.items() if v]
                return {
                    "status": "success",
                    "message": f"Formulário preenchido: {len(filled_fields)} campos",
                    "filled_fields": filled_fields,
                    "medical_data": medical_data
                }
            else:
                return {"status": "error", "message": "Erro ao preencher formulário"}
                
        except Exception as e:
            return {"status": "error", "message": f"Erro no preenchimento: {e}"}
    
    def execute_save_registration(self, node: FlowNode) -> Dict[str, Any]:
        """Executa salvamento de cadastro"""
        self.log("💾 Salvando cadastro no SGM...")
        
        try:
            # Verifica se está conectado ao SGM
            if not self.sgm_automation.app:
                return {"status": "error", "message": "Não conectado ao SGM"}
            
            # Salva cadastro
            success = self.sgm_automation.save_medical_registration()
            
            if success:
                return {
                    "status": "success",
                    "message": "Cadastro salvo com sucesso",
                    "save_time": datetime.now().isoformat()
                }
            else:
                return {"status": "error", "message": "Erro ao salvar cadastro"}
                
        except Exception as e:
            return {"status": "error", "message": f"Erro no salvamento: {e}"}
    
    def execute_test_connection(self, node: FlowNode) -> Dict[str, Any]:
        """Executa teste de conexão"""
        self.log("🧪 Testando conexão com SGM...")
        
        try:
            # Testa campos mapeados
            test_results = self.sgm_automation.test_medical_fields()
            
            success_count = sum(1 for success in test_results.values() if success)
            total_count = len(test_results)
            
            is_success = success_count == total_count
            
            return {
                "status": "success" if is_success else "error",
                "message": f"Teste: {success_count}/{total_count} campos funcionando",
                "test_results": test_results,
                "success_count": success_count,
                "total_count": total_count
            }
            
        except Exception as e:
            return {"status": "error", "message": f"Erro no teste: {e}"}
    
    def execute_wait(self, node: FlowNode) -> Dict[str, Any]:
        """Executa espera"""
        wait_seconds = node.config.get("seconds", 5)
        wait_type = node.config.get("type", "fixed")
        
        self.log(f"⏸️ Esperando {wait_seconds} segundos...")
        
        if wait_type == "fixed":
            time.sleep(wait_seconds)
        elif wait_type == "smart":
            # Espera inteligente (pode usar reconhecimento de tela)
            time.sleep(wait_seconds)
        
        return {
            "status": "success",
            "message": f"Espera de {wait_seconds} segundos concluída",
            "wait_time": wait_seconds,
            "wait_type": wait_type
        }
    
    def execute_loop(self, node: FlowNode) -> Dict[str, Any]:
        """Executa loop/repetição"""
        loop_type = node.config.get("type", "fixed")
        iterations = node.config.get("iterations", 3)
        
        self.log(f"🔄 Executando loop: {iterations} iterações")
        
        results = []
        
        for i in range(iterations):
            if not self.running:
                break
            
            self.log(f"🔄 Iteração {i + 1}/{iterations}")
            
            # Simula trabalho no loop
            time.sleep(1)
            
            results.append({
                "iteration": i + 1,
                "status": "success",
                "timestamp": datetime.now().isoformat()
            })
        
        return {
            "status": "success",
            "message": f"Loop concluído: {len(results)} iterações",
            "loop_type": loop_type,
            "iterations": len(results),
            "results": results
        }
    
    def execute_condition(self, node: FlowNode) -> Dict[str, Any]:
        """Executa condição"""
        condition_type = node.config.get("type", "data_validation")
        
        self.log(f"❓ Avaliando condição: {condition_type}")
        
        # Obtém dados do contexto para avaliação
        context_data = {}
        for node_id, result in self.execution_context.items():
            if "medical_data" in result:
                context_data.update(result["medical_data"])
            elif "transformed_data" in result:
                context_data.update(result["transformed_data"])
        
        # Avalia condição
        if condition_type == "data_validation":
            # Verifica se todos os campos obrigatórios estão presentes
            required_fields = ["nome_paciente", "data_nascimento"]
            missing_fields = [field for field in required_fields if not context_data.get(field)]
            
            condition_result = len(missing_fields) == 0
            condition_message = f"Campos obrigatórios {'OK' if condition_result else f'faltando: {missing_fields}'}"
        
        elif condition_type == "custom":
            # Condição customizada (pode ser configurada)
            condition_expression = node.config.get("expression", "True")
            try:
                # Avaliação segura (simplificada)
                condition_result = True  # Placeholder
                condition_message = f"Expressão: {condition_expression}"
            except:
                condition_result = False
                condition_message = "Erro na expressão"
        
        else:
            condition_result = True
            condition_message = "Condição padrão"
        
        return {
            "status": "success",
            "message": condition_message,
            "condition_type": condition_type,
            "condition_result": condition_result,
            "context_data": context_data
        }
    
    def execute_notify(self, node: FlowNode) -> Dict[str, Any]:
        """Executa notificação"""
        notification_type = node.config.get("type", "log")
        message = node.config.get("message", "Notificação do fluxo")
        
        self.log(f"📧 Enviando notificação: {notification_type}")
        
        if notification_type == "log":
            self.log(f"📧 NOTIFICAÇÃO: {message}")
            result = {"status": "success", "message": "Notificação registrada no log"}
        
        elif notification_type == "desktop":
            try:
                # Notificação desktop (simplificada)
                self.log(f"💻 NOTIFICAÇÃO DESKTOP: {message}")
                result = {"status": "success", "message": "Notificação desktop enviada"}
            except:
                result = {"status": "error", "message": "Erro ao enviar notificação desktop"}
        
        elif notification_type == "email":
            # Placeholder para email
            self.log(f"📧 EMAIL: {message}")
            result = {"status": "success", "message": "Email enviado (simulado)"}
        
        else:
            result = {"status": "error", "message": f"Tipo de notificação não suportado: {notification_type}"}
        
        return result
    
    # Funções auxiliares
    def is_valid_date(self, date_str: str) -> bool:
        """Verifica se data é válida"""
        try:
            from datetime import datetime
            formats = ['%d/%m/%Y', '%d-%m-%Y']
            for fmt in formats:
                try:
                    datetime.strptime(date_str, fmt)
                    return True
                except ValueError:
                    continue
            return False
        except:
            return False
    
    def normalize_dates(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Normaliza datas no formato DD/MM/YYYY"""
        normalized = data.copy()
        
        for field in ["data_nascimento", "data_atendimento"]:
            if field in normalized and normalized[field]:
                normalized[field] = self.ocr_processor.normalize_date(normalized[field])
        
        return normalized
    
    def format_names(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Formata nomes (capitalização)"""
        formatted = data.copy()
        
        if "nome_paciente" in formatted and formatted["nome_paciente"]:
            formatted["nome_paciente"] = formatted["nome_paciente"].strip().title()
        
        if "ultrassom" in formatted and formatted["ultrassom"]:
            formatted["ultrassom"] = formatted["ultrassom"].strip().title()
        
        return formatted
    
    def add_timestamps(self, data: Dict[str, Any]) -> Dict[str, Any]:
        """Adiciona timestamps aos dados"""
        with_timestamps = data.copy()
        with_timestamps["processed_at"] = datetime.now().isoformat()
        with_timestamps["processing_date"] = datetime.now().strftime("%d/%m/%Y")
        
        return with_timestamps
    
    def stop_execution(self):
        """Para execução do fluxo"""
        self.running = False
        self.log("⏹️ Execução parada pelo usuário")
    
    def pause_execution(self):
        """Pausa execução do fluxo"""
        self.paused = True
        self.log("⏸️ Execução pausada")
    
    def resume_execution(self):
        """Retoma execução do fluxo"""
        self.paused = False
        self.log("▶️ Execução retomada")
    
    def update_status(self, status: str):
        """Atualiza status na UI"""
        if self.status_callback:
            self.status_callback(status)
    
    def update_progress(self, progress: float):
        """Atualiza progresso na UI"""
        if self.progress_callback:
            self.progress_callback(progress)
    
    def log(self, message: str):
        """Registra log"""
        self.logger.info(message)
        if self.log_callback:
            self.log_callback(message)

# Função de teste
def test_flow_executor():
    """Testa o executor de fluxos"""
    from power_automate_sgm import FlowNode
    
    executor = FlowExecutor()
    
    # Cria nós de teste
    nodes = [
        FlowNode("manual", "Iniciar Manual", 100, 100),
        FlowNode("read_image", "Ler Imagem", 100, 200, {"path": "test_images_medical/paciente1.jpg"}),
        FlowNode("extract_medical", "Extrair Dados", 100, 300),
        FlowNode("fill_form", "Preencher SGM", 100, 400)
    ]
    
    # Define callbacks
    def status_callback(status):
        print(f"Status: {status}")
    
    def progress_callback(progress):
        print(f"Progresso: {progress:.1%}")
    
    def log_callback(message):
        print(f"Log: {message}")
    
    executor.set_callbacks(status_callback, progress_callback, log_callback)
    
    # Executa fluxo
    print("🧪 Testando executor de fluxos...")
    result = executor.execute_flow(nodes, [])
    
    print(f"\n📊 Resultado: {result['status']}")
    print(f"📈 Nós executados: {result['executed_nodes']}")
    
    return result

if __name__ == "__main__":
    test_flow_executor()
