from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, status
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from database import get_db
import models
import schemas
from auth import get_current_user
from file_manager import file_manager
from simple_face_service import face_service
import tempfile
import os
import json
from typing import List

router = APIRouter(prefix="/photos", tags=["photos"])


@router.post("/upload", response_model=schemas.PhotoUploadResponse)
async def upload_photo(
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Upload de uma foto e extração de face encodings"""

    # Valida o tipo de arquivo
    if not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400, detail="Apenas arquivos de imagem são permitidos"
        )

    # Cria arquivo temporário
    with tempfile.NamedTemporaryFile(delete=False, suffix=".jpg") as temp_file:
        content = await file.read()
        temp_file.write(content)
        temp_path = temp_file.name

    try:
        # Salva o arquivo
        save_result = file_manager.save_file(temp_path, file.filename)

        if not save_result["success"]:
            raise HTTPException(status_code=400, detail=save_result["error"])

        # Cria registro da foto no banco
        db_photo = models.Photo(
            filename=save_result["filename"],
            original_filename=file.filename,
            file_path=save_result["file_path"],
            file_size=save_result["file_size"],
            content_type=save_result["mime_type"],
            user_id=current_user.id,
        )
        db.add(db_photo)
        db.commit()
        db.refresh(db_photo)

        # Extrai face encodings
        face_encodings = face_service.extract_face_encodings(save_result["file_path"])

        # Salva os encodings no banco
        for encoding, location in face_encodings:
            face_encoding = models.FaceEncoding(
                photo_id=db_photo.id,
                encoding_data=face_service.encoding_to_json(encoding),
                confidence=1.0,  # Pode ser calculado de forma mais sofisticada
                face_location=face_service.location_to_json(location),
            )
            db.add(face_encoding)

        db.commit()

        return schemas.PhotoUploadResponse(
            id=db_photo.id,
            filename=db_photo.filename,
            original_filename=db_photo.original_filename,
            file_size=db_photo.file_size,
            content_type=db_photo.content_type,
            uploaded_at=db_photo.uploaded_at,
            face_detected=len(face_encodings) > 0,
            face_count=len(face_encodings),
        )

    finally:
        # Remove arquivo temporário
        if os.path.exists(temp_path):
            os.unlink(temp_path)


@router.get("/", response_model=List[schemas.PhotoOut])
def get_user_photos(
    db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)
):
    """Lista todas as fotos do usuário atual"""
    photos = (
        db.query(models.Photo).filter(models.Photo.user_id == current_user.id).all()
    )
    return photos


@router.get("/{photo_id}")
async def get_photo(photo_id: int, db: Session = Depends(get_db)):
    """Retorna o arquivo da foto"""
    photo = db.query(models.Photo).filter(models.Photo.id == photo_id).first()

    if not photo:
        raise HTTPException(status_code=404, detail="Foto não encontrada")

    if not os.path.exists(photo.file_path):
        raise HTTPException(status_code=404, detail="Arquivo da foto não encontrado")

    return FileResponse(
        photo.file_path, media_type=photo.content_type, filename=photo.original_filename
    )


@router.delete("/{photo_id}")
def delete_photo(
    photo_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Remove uma foto"""
    photo = (
        db.query(models.Photo)
        .filter(models.Photo.id == photo_id, models.Photo.user_id == current_user.id)
        .first()
    )

    if not photo:
        raise HTTPException(status_code=404, detail="Foto não encontrada")

    # Remove arquivo físico
    file_manager.delete_file(photo.file_path)

    # Remove do banco (cascade remove os encodings)
    db.delete(photo)
    db.commit()

    return {"message": "Foto removida com sucesso"}


@router.post("/compare", response_model=schemas.FaceMatchResponse)
def compare_faces(
    match_request: schemas.FaceMatchRequest,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Compara duas fotos e verifica se são da mesma pessoa"""

    # Busca as fotos
    photo1 = (
        db.query(models.Photo)
        .filter(models.Photo.id == match_request.photo1_id)
        .first()
    )

    photo2 = (
        db.query(models.Photo)
        .filter(models.Photo.id == match_request.photo2_id)
        .first()
    )

    if not photo1 or not photo2:
        raise HTTPException(
            status_code=404, detail="Uma ou ambas as fotos não foram encontradas"
        )

    # Busca os face encodings
    encoding1 = (
        db.query(models.FaceEncoding)
        .filter(models.FaceEncoding.photo_id == photo1.id)
        .first()
    )

    encoding2 = (
        db.query(models.FaceEncoding)
        .filter(models.FaceEncoding.photo_id == photo2.id)
        .first()
    )

    if not encoding1 or not encoding2:
        raise HTTPException(
            status_code=400,
            detail="Não foi possível encontrar faces em uma ou ambas as fotos",
        )

    # Converte encodings de JSON para numpy
    enc1 = face_service.json_to_encoding(encoding1.encoding_data)
    enc2 = face_service.json_to_encoding(encoding2.encoding_data)

    # Atualiza tolerância se fornecida
    original_tolerance = face_service.tolerance
    if match_request.threshold:
        face_service.tolerance = match_request.threshold

    try:
        # Compara as faces
        is_match, similarity_score = face_service.compare_faces(enc1, enc2)

        # Salva o resultado no banco
        face_match = models.FaceMatch(
            photo1_id=photo1.id,
            photo2_id=photo2.id,
            similarity_score=similarity_score,
            is_match=is_match,
            threshold_used=face_service.tolerance,
        )
        db.add(face_match)
        db.commit()

        # Determina nível de confiança
        if similarity_score >= 0.9:
            confidence = "muito alta"
        elif similarity_score >= 0.8:
            confidence = "alta"
        elif similarity_score >= 0.7:
            confidence = "média"
        elif similarity_score >= 0.6:
            confidence = "baixa"
        else:
            confidence = "muito baixa"

        return schemas.FaceMatchResponse(
            photo1_id=photo1.id,
            photo2_id=photo2.id,
            similarity_score=similarity_score,
            is_match=is_match,
            threshold_used=face_service.tolerance,
            confidence=confidence,
        )

    finally:
        # Restaura tolerância original
        face_service.tolerance = original_tolerance


@router.get("/{photo_id}/faces", response_model=List[schemas.FaceEncodingOut])
def get_photo_faces(
    photo_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Lista todas as faces detectadas em uma foto"""
    photo = (
        db.query(models.Photo)
        .filter(models.Photo.id == photo_id, models.Photo.user_id == current_user.id)
        .first()
    )

    if not photo:
        raise HTTPException(status_code=404, detail="Foto não encontrada")

    faces = (
        db.query(models.FaceEncoding)
        .filter(models.FaceEncoding.photo_id == photo_id)
        .all()
    )

    return faces


@router.get("/{photo_id}/matches")
def get_photo_matches(
    photo_id: int,
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    """Lista todos os matches de uma foto"""
    photo = (
        db.query(models.Photo)
        .filter(models.Photo.id == photo_id, models.Photo.user_id == current_user.id)
        .first()
    )

    if not photo:
        raise HTTPException(status_code=404, detail="Foto não encontrada")

    matches = (
        db.query(models.FaceMatch)
        .filter(
            (models.FaceMatch.photo1_id == photo_id)
            | (models.FaceMatch.photo2_id == photo_id)
        )
        .all()
    )

    return matches
