from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.orm import Session
from typing import List, Optional
from backend.app.database import get_db
from backend.app import models, schemas
from backend.app.routes.auth import get_current_user

router = APIRouter(prefix="/users", tags=["Users"])


# Только для администраторов (в будущем можно добавить роль admin)
async def get_current_admin(current_user: models.User = Depends(get_current_user)):
    # Временная проверка - только создатель первого пользователя или рефери
    if current_user.id != 1 and current_user.role != models.UserRole.REFEREE:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Not authorized"
        )
    return current_user


@router.get("/", response_model=List[schemas.UserOut])
def get_users(
        db: Session = Depends(get_db),
        skip: int = 0,
        limit: int = 100,
        role: Optional[schemas.UserRole] = None,
        is_active: Optional[bool] = None,
        search: Optional[str] = Query(None, min_length=1),
        current_user: models.User = Depends(get_current_user)
):
    query = db.query(models.User)

    if role:
        query = query.filter(models.User.role == role)
    if is_active is not None:
        query = query.filter(models.User.is_active == is_active)
    if search:
        query = query.filter(
            (models.User.username.ilike(f"%{search}%")) |
            (models.User.email.ilike(f"%{search}%"))
        )

    users = query.offset(skip).limit(limit).all()

    result = []
    for user in users:
        result.append({
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": user.role.value if hasattr(user.role, 'value') else user.role,
            "is_active": user.is_active,
            "created_at": user.created_at
        })

    return result


@router.get("/{user_id}", response_model=schemas.UserOut)
def get_user(
        user_id: int,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_admin)
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role.value if hasattr(user.role, 'value') else user.role,
        "is_active": user.is_active,
        "created_at": user.created_at
    }


@router.put("/{user_id}", response_model=schemas.UserOut)
def update_user(
        user_id: int,
        user_update: schemas.UserUpdate,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_admin)
):
    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Нельзя деактивировать себя
    if user_id == current_user.id and user_update.is_active is False:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot deactivate yourself"
        )

    update_data = user_update.dict(exclude_unset=True)

    # Если меняется username или email, проверяем уникальность
    if 'username' in update_data and update_data['username'] != user.username:
        existing = db.query(models.User).filter(
            models.User.username == update_data['username']
        ).first()
        if existing and existing.id != user_id:
            raise HTTPException(400, "Username already taken")

    if 'email' in update_data and update_data['email'] != user.email:
        existing = db.query(models.User).filter(
            models.User.email == update_data['email']
        ).first()
        if existing and existing.id != user_id:
            raise HTTPException(400, "Email already registered")

    for field, value in update_data.items():
        setattr(user, field, value)

    db.commit()
    db.refresh(user)
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role.value if hasattr(user.role, 'value') else user.role,
        "is_active": user.is_active,
        "created_at": user.created_at
    }


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_user(
        user_id: int,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_admin)
):
    # Нельзя удалить себя
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot delete yourself"
        )

    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    db.delete(user)
    db.commit()
    return None


@router.post("/{user_id}/toggle-active", response_model=schemas.UserOut)
def toggle_user_active(
        user_id: int,
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_admin)
):
    # Нельзя деактивировать себя
    if user_id == current_user.id:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="Cannot deactivate yourself"
        )

    user = db.query(models.User).filter(models.User.id == user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    user.is_active = not user.is_active
    db.commit()
    db.refresh(user)
    return {
        "id": user.id,
        "username": user.username,
        "email": user.email,
        "role": user.role.value if hasattr(user.role, 'value') else user.role,
        "is_active": user.is_active,
        "created_at": user.created_at
    }


@router.get("/stats/overview")
def get_user_stats(
        db: Session = Depends(get_db),
        current_user: models.User = Depends(get_current_user)
):
    from sqlalchemy import func

    total_users = db.query(func.count(models.User.id)).scalar()
    active_users = db.query(func.count(models.User.id)).filter(
        models.User.is_active == True
    ).scalar()

    referees = db.query(func.count(models.User.id)).filter(
        models.User.role == models.UserRole.REFEREE,
        models.User.is_active == True
    ).scalar()

    participants = db.query(func.count(models.User.id)).filter(
        models.User.role == models.UserRole.PARTICIPANT,
        models.User.is_active == True
    ).scalar()

    return {
        "total_users": total_users,
        "active_users": active_users,
        "referees": referees,
        "participants": participants,
        "inactive_users": total_users - active_users
    }