"""
Script de configuração inicial para o sistema de face matching
"""

import os
import logging
from database import Base, engine

# Configura logging
logging.basicConfig(
    level=logging.INFO, format="%(asctime)s - %(name)s - %(levelname)s - %(message)s"
)

logger = logging.getLogger(__name__)


def setup_directories():
    """Cria os diretórios necessários"""
    directories = ["uploads", "uploads/photos", "logs"]

    for directory in directories:
        os.makedirs(directory, exist_ok=True)
        logger.info(f"Diretório criado/verificado: {directory}")


def setup_database():
    """Cria as tabelas no banco de dados"""
    try:
        Base.metadata.create_all(bind=engine)
        logger.info("Tabelas do banco de dados criadas/verificadas com sucesso")
    except Exception as e:
        logger.error(f"Erro ao criar tabelas: {e}")
        raise


def main():
    """Função principal de configuração"""
    logger.info("Iniciando configuração do sistema...")

    try:
        setup_directories()
        setup_database()
        logger.info("Configuração concluída com sucesso!")

        print("\n" + "=" * 50)
        print("SISTEMA CONFIGURADO COM SUCESSO!")
        print("=" * 50)
        print("\nPróximos passos:")
        print("1. Instalar dependências: pip install -r requirements.txt")
        print("2. Iniciar o servidor: uvicorn main:app --reload")
        print("3. Acessar documentação: http://localhost:8000/docs")
        print("\nEndpoints principais:")
        print("- POST /photos/upload - Upload de fotos")
        print("- POST /photos/compare - Comparar faces")
        print("- GET /photos/ - Listar fotos do usuário")
        print("=" * 50)

    except Exception as e:
        logger.error(f"Erro durante a configuração: {e}")
        raise


if __name__ == "__main__":
    main()
