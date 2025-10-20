import face_recognition
import numpy as np
import cv2
from PIL import Image
import json
import os
from typing import List, Tuple, Optional
import logging

logger = logging.getLogger(__name__)


class FaceRecognitionService:
    """Serviço para reconhecimento e matching de faces"""

    def __init__(self, tolerance: float = 0.6):
        self.tolerance = tolerance

    def extract_face_encodings(self, image_path: str) -> List[Tuple[np.ndarray, Tuple]]:
        """
        Extrai encodings de faces de uma imagem

        Args:
            image_path: Caminho para a imagem

        Returns:
            Lista de tuplas (encoding, location) para cada face encontrada
        """
        try:
            # Carrega a imagem
            image = face_recognition.load_image_file(image_path)

            # Encontra localizações das faces
            face_locations = face_recognition.face_locations(image)

            if not face_locations:
                logger.info(f"Nenhuma face encontrada em {image_path}")
                return []

            # Extrai encodings das faces
            face_encodings = face_recognition.face_encodings(image, face_locations)

            results = []
            for encoding, location in zip(face_encodings, face_locations):
                results.append((encoding, location))

            logger.info(f"Encontradas {len(results)} faces em {image_path}")
            return results

        except Exception as e:
            logger.error(f"Erro ao processar imagem {image_path}: {str(e)}")
            return []

    def compare_faces(
        self, known_encoding: np.ndarray, unknown_encoding: np.ndarray
    ) -> Tuple[bool, float]:
        """
        Compara duas faces e retorna se são a mesma pessoa

        Args:
            known_encoding: Encoding da face conhecida
            unknown_encoding: Encoding da face a ser comparada

        Returns:
            Tupla (is_match, distance)
        """
        try:
            # Calcula a distância entre as faces
            distance = face_recognition.face_distance(
                [known_encoding], unknown_encoding
            )[0]

            # Determina se é um match baseado na tolerância
            is_match = distance <= self.tolerance

            # Converte distância para score de similaridade (0-1, onde 1 é idêntico)
            similarity_score = max(0, 1 - distance)

            return is_match, similarity_score

        except Exception as e:
            logger.error(f"Erro ao comparar faces: {str(e)}")
            return False, 0.0

    def validate_image(self, image_path: str) -> bool:
        """
        Valida se o arquivo é uma imagem válida

        Args:
            image_path: Caminho para a imagem

        Returns:
            True se a imagem for válida
        """
        try:
            with Image.open(image_path) as img:
                img.verify()
            return True
        except Exception as e:
            logger.error(f"Imagem inválida {image_path}: {str(e)}")
            return False

    def preprocess_image(self, image_path: str, output_path: str = None) -> str:
        """
        Pré-processa a imagem para melhorar a detecção de faces

        Args:
            image_path: Caminho da imagem original
            output_path: Caminho para salvar a imagem processada

        Returns:
            Caminho da imagem processada
        """
        try:
            if output_path is None:
                name, ext = os.path.splitext(image_path)
                output_path = f"{name}_processed{ext}"

            # Carrega a imagem com OpenCV
            image = cv2.imread(image_path)

            if image is None:
                logger.error(f"Não foi possível carregar a imagem: {image_path}")
                return image_path

            # Converte para RGB
            image_rgb = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)

            # Melhora o contraste
            lab = cv2.cvtColor(image_rgb, cv2.COLOR_RGB2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            l = clahe.apply(l)
            enhanced = cv2.merge([l, a, b])
            enhanced_rgb = cv2.cvtColor(enhanced, cv2.COLOR_LAB2RGB)

            # Salva a imagem processada
            enhanced_bgr = cv2.cvtColor(enhanced_rgb, cv2.COLOR_RGB2BGR)
            cv2.imwrite(output_path, enhanced_bgr)

            return output_path

        except Exception as e:
            logger.error(f"Erro ao pré-processar imagem {image_path}: {str(e)}")
            return image_path

    @staticmethod
    def encoding_to_json(encoding: np.ndarray) -> str:
        """Converte encoding numpy para JSON string"""
        return json.dumps(encoding.tolist())

    @staticmethod
    def json_to_encoding(json_str: str) -> np.ndarray:
        """Converte JSON string para encoding numpy"""
        return np.array(json.loads(json_str))

    @staticmethod
    def location_to_json(location: Tuple) -> str:
        """Converte localização da face para JSON string"""
        return json.dumps(
            {
                "top": location[0],
                "right": location[1],
                "bottom": location[2],
                "left": location[3],
            }
        )


# Instância global do serviço
face_service = FaceRecognitionService()
