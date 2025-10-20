import os
import uuid
import shutil
from pathlib import Path
from typing import Optional
import magic
from PIL import Image
import logging

logger = logging.getLogger(__name__)

# Configurações de upload
UPLOAD_DIR = "uploads"
PHOTOS_DIR = os.path.join(UPLOAD_DIR, "photos")
MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB
ALLOWED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".gif", ".bmp", ".webp"}
ALLOWED_MIME_TYPES = {"image/jpeg", "image/png", "image/gif", "image/bmp", "image/webp"}


class FileManager:
    """Gerenciador de arquivos para upload e armazenamento"""

    def __init__(self):
        self.ensure_directories()

    def ensure_directories(self):
        """Cria os diretórios necessários se não existirem"""
        os.makedirs(PHOTOS_DIR, exist_ok=True)

    def validate_file(self, file_path: str, max_size: int = MAX_FILE_SIZE) -> dict:
        """
        Valida se o arquivo é uma imagem válida

        Args:
            file_path: Caminho do arquivo
            max_size: Tamanho máximo permitido em bytes

        Returns:
            Dict com resultado da validação
        """
        result = {
            "valid": False,
            "error": None,
            "file_size": 0,
            "mime_type": None,
            "extension": None,
        }

        try:
            # Verifica se o arquivo existe
            if not os.path.exists(file_path):
                result["error"] = "Arquivo não encontrado"
                return result

            # Verifica o tamanho do arquivo
            file_size = os.path.getsize(file_path)
            result["file_size"] = file_size

            if file_size > max_size:
                result["error"] = (
                    f"Arquivo muito grande. Máximo: {max_size/1024/1024:.1f}MB"
                )
                return result

            if file_size == 0:
                result["error"] = "Arquivo vazio"
                return result

            # Verifica a extensão
            extension = Path(file_path).suffix.lower()
            result["extension"] = extension

            if extension not in ALLOWED_EXTENSIONS:
                result["error"] = (
                    f"Extensão não permitida. Permitidas: {', '.join(ALLOWED_EXTENSIONS)}"
                )
                return result

            # Verifica o tipo MIME
            try:
                mime_type = magic.from_file(file_path, mime=True)
                result["mime_type"] = mime_type

                if mime_type not in ALLOWED_MIME_TYPES:
                    result["error"] = f"Tipo de arquivo não permitido: {mime_type}"
                    return result
            except Exception as e:
                logger.warning(f"Não foi possível determinar o tipo MIME: {e}")
                # Se não conseguir determinar o MIME, tenta validar como imagem

            # Valida se é uma imagem válida
            try:
                with Image.open(file_path) as img:
                    img.verify()
            except Exception as e:
                result["error"] = f"Arquivo não é uma imagem válida: {str(e)}"
                return result

            result["valid"] = True
            return result

        except Exception as e:
            result["error"] = f"Erro ao validar arquivo: {str(e)}"
            return result

    def generate_unique_filename(self, original_filename: str) -> str:
        """
        Gera um nome único para o arquivo

        Args:
            original_filename: Nome original do arquivo

        Returns:
            Nome único do arquivo
        """
        extension = Path(original_filename).suffix.lower()
        unique_id = str(uuid.uuid4())
        return f"{unique_id}{extension}"

    def save_file(self, source_path: str, original_filename: str) -> dict:
        """
        Salva o arquivo no diretório de uploads

        Args:
            source_path: Caminho do arquivo temporário
            original_filename: Nome original do arquivo

        Returns:
            Dict com informações do arquivo salvo
        """
        result = {"success": False, "filename": None, "file_path": None, "error": None}

        try:
            # Valida o arquivo
            validation = self.validate_file(source_path)
            if not validation["valid"]:
                result["error"] = validation["error"]
                return result

            # Gera nome único
            unique_filename = self.generate_unique_filename(original_filename)
            destination_path = os.path.join(PHOTOS_DIR, unique_filename)

            # Copia o arquivo
            shutil.copy2(source_path, destination_path)

            # Verifica se foi copiado corretamente
            if not os.path.exists(destination_path):
                result["error"] = "Falha ao salvar o arquivo"
                return result

            result.update(
                {
                    "success": True,
                    "filename": unique_filename,
                    "file_path": destination_path,
                    "file_size": validation["file_size"],
                    "mime_type": validation["mime_type"],
                }
            )

            return result

        except Exception as e:
            result["error"] = f"Erro ao salvar arquivo: {str(e)}"
            return result

    def delete_file(self, file_path: str) -> bool:
        """
        Remove um arquivo do sistema

        Args:
            file_path: Caminho do arquivo

        Returns:
            True se removido com sucesso
        """
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                return True
            return False
        except Exception as e:
            logger.error(f"Erro ao remover arquivo {file_path}: {e}")
            return False

    def get_file_url(self, filename: str) -> str:
        """
        Retorna a URL para acessar o arquivo

        Args:
            filename: Nome do arquivo

        Returns:
            URL do arquivo
        """
        return f"/photos/{filename}"


# Instância global do gerenciador de arquivos
file_manager = FileManager()
