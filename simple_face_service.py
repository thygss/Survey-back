import numpy as np
import cv2
from PIL import Image
import json
import os
from typing import List, Tuple
import logging

logger = logging.getLogger(__name__)


class SimpleFaceRecognitionService:
    """Serviço simplificado para detecção de faces usando OpenCV"""

    def __init__(self, tolerance: float = 0.6):
        self.tolerance = tolerance
        # Carrega o classificador de faces do OpenCV
        self.face_cascade = cv2.CascadeClassifier(
            cv2.data.haarcascades + "haarcascade_frontalface_default.xml"
        )

    def extract_face_encodings(self, image_path: str) -> List[Tuple[np.ndarray, Tuple]]:
        """
        Extrai "encodings" simples de faces de uma imagem usando OpenCV
        Nota: Esta é uma versão simplificada que não faz reconhecimento real
        """
        try:
            # Carrega a imagem
            image = cv2.imread(image_path)
            if image is None:
                logger.error(f"Não foi possível carregar a imagem: {image_path}")
                return []

            # Converte para escala de cinza
            gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

            # Detecta faces
            faces = self.face_cascade.detectMultiScale(
                gray, scaleFactor=1.1, minNeighbors=5, minSize=(30, 30)
            )

            results = []
            for x, y, w, h in faces:
                # Extrai a região da face
                face_region = gray[y : y + h, x : x + w]

                # Cria um "encoding" simples baseado em histograma
                hist = cv2.calcHist([face_region], [0], None, [256], [0, 256])
                hist = hist.flatten()
                hist = hist / np.linalg.norm(hist)  # Normaliza

                # Converte coordenadas para o formato esperado (top, right, bottom, left)
                location = (y, x + w, y + h, x)

                results.append((hist, location))

            logger.info(f"Encontradas {len(results)} faces em {image_path}")
            return results

        except Exception as e:
            logger.error(f"Erro ao processar imagem {image_path}: {str(e)}")
            return []

    def compare_faces(
        self, known_encoding: np.ndarray, unknown_encoding: np.ndarray
    ) -> Tuple[bool, float]:
        """
        Compara duas faces usando correlação de histogramas
        Nota: Esta é uma versão simplificada
        """
        try:
            # Calcula correlação entre os histogramas
            correlation = cv2.compareHist(
                known_encoding.astype(np.float32),
                unknown_encoding.astype(np.float32),
                cv2.HISTCMP_CORREL,
            )

            # Converte correlação para score de similaridade
            similarity_score = max(0, correlation)

            # Determina se é um match baseado na tolerância
            is_match = similarity_score >= self.tolerance

            return is_match, similarity_score

        except Exception as e:
            logger.error(f"Erro ao comparar faces: {str(e)}")
            return False, 0.0

    def validate_image(self, image_path: str) -> bool:
        """Valida se o arquivo é uma imagem válida"""
        try:
            with Image.open(image_path) as img:
                img.verify()
            return True
        except Exception as e:
            logger.error(f"Imagem inválida {image_path}: {str(e)}")
            return False

    def preprocess_image(self, image_path: str, output_path: str = None) -> str:
        """Pré-processa a imagem para melhorar a detecção de faces"""
        try:
            if output_path is None:
                name, ext = os.path.splitext(image_path)
                output_path = f"{name}_processed{ext}"

            # Carrega a imagem com OpenCV
            image = cv2.imread(image_path)

            if image is None:
                logger.error(f"Não foi possível carregar a imagem: {image_path}")
                return image_path

            # Melhora o contraste
            lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
            l, a, b = cv2.split(lab)
            clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
            l = clahe.apply(l)
            enhanced = cv2.merge([l, a, b])
            enhanced_bgr = cv2.cvtColor(enhanced, cv2.COLOR_LAB2BGR)

            # Salva a imagem processada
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
face_service = SimpleFaceRecognitionService()
