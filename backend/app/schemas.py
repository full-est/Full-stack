from pydantic import BaseModel, EmailStr, validator, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


# Enums для Pydantic
class TournamentSystem(str, Enum):
    SINGLE_ELIMINATION = "single_elimination"
    DOUBLE_ELIMINATION = "double_elimination"
    SWISS = "swiss"
    ROUND_ROBIN = "round_robin"


class TournamentStatus(str, Enum):
    PLANNED = "planned"
    REGISTRATION = "registration"
    ONGOING = "ongoing"
    FINISHED = "finished"


class UserRole(str, Enum):
    PARTICIPANT = "participant"
    REFEREE = "referee"


class MatchStatus(str, Enum):
    SCHEDULED = "scheduled"
    LIVE = "live"
    FINISHED = "finished"
    CANCELLED = "cancelled"


class ParticipantStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    DISQUALIFIED = "disqualified"
    WITHDRAWN = "withdrawn"


# ========== USER SCHEMAS ==========
class UserBase(BaseModel):
    username: str = Field(..., min_length=3, max_length=50)
    email: EmailStr
    role: UserRole = UserRole.PARTICIPANT


class UserCreate(UserBase):
    password: str = Field(..., min_length=6)


class UserUpdate(BaseModel):
    username: Optional[str] = Field(None, min_length=3, max_length=50)
    email: Optional[EmailStr] = None
    role: Optional[UserRole] = None

class UserOut(UserBase):
    id: int
    is_active: bool
    created_at: datetime

    class Config:
        from_attributes = True


class UserLogin(BaseModel):
    username: str
    password: str


# ========== TOKEN SCHEMAS ==========
class Token(BaseModel):
    access_token: str
    token_type: str = "bearer"

class TokenData(BaseModel):
    username: Optional[str] = None
    user_id: Optional[int] = None
    role: Optional[str] = None

class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"

# ========== TOURNAMENT SCHEMAS ==========
class TournamentBase(BaseModel):
    name: str = Field(..., min_length=3, max_length=100)
    description: Optional[str] = None
    system: TournamentSystem
    max_participants: Optional[int] = Field(None, gt=0)
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    is_public: bool = True
    rules: Optional[str] = None

    @validator('end_date')
    def validate_dates(cls, end_date, values):
        if 'start_date' in values and end_date and values['start_date']:
            if end_date <= values['start_date']:
                raise ValueError('end_date must be after start_date')
        return end_date

    @validator('max_participants')
    def validate_max_participants(cls, v):
        if v is not None and v < 2:
            raise ValueError('max_participants must be at least 2')
        return v


class TournamentCreate(TournamentBase):
    pass


class TournamentUpdate(BaseModel):
    name: Optional[str] = Field(None, min_length=3, max_length=100)
    description: Optional[str] = None
    status: Optional[TournamentStatus] = None
    max_participants: Optional[int] = Field(None, gt=0)
    start_date: Optional[datetime] = None
    end_date: Optional[datetime] = None
    is_public: Optional[bool] = None
    rules: Optional[str] = None


class TournamentOut(TournamentBase):
    id: int
    creator_id: int
    status: TournamentStatus
    current_participants: int
    created_at: datetime

    class Config:
        from_attributes = True


class TournamentDetailOut(TournamentOut):
    creator: UserOut
    participants: List['ParticipantOut'] = []
    referees: List[UserOut] = []

    class Config:
        from_attributes = True


# ========== PARTICIPANT SCHEMAS ==========
class ParticipantBase(BaseModel):
    rating: Optional[int] = Field(1000, ge=0)


class ParticipantCreate(BaseModel):
    tournament_id: int


class ParticipantUpdate(BaseModel):
    status: Optional[ParticipantStatus] = None
    rating: Optional[int] = Field(None, ge=0)
    seed: Optional[int] = Field(None, ge=1)


class ParticipantOut(ParticipantBase):
    id: int
    user_id: int
    tournament_id: int
    status: ParticipantStatus
    seed: Optional[int] = None
    joined_at: datetime

    class Config:
        from_attributes = True


class ParticipantDetailOut(ParticipantOut):
    user: UserOut
    tournament: TournamentOut

    class Config:
        from_attributes = True


# ========== MATCH SCHEMAS ==========
class MatchBase(BaseModel):
    tournament_id: int
    round: int = Field(..., ge=1)
    match_number: int = Field(..., ge=1)
    bracket: Optional[str] = None
    participant1_id: Optional[int] = None
    participant2_id: Optional[int] = None
    next_match_id: Optional[int] = None
    next_match_position: Optional[int] = Field(None, ge=1, le=2)


class MatchCreate(MatchBase):
    pass


class MatchUpdate(BaseModel):
    participant1_id: Optional[int] = None
    participant2_id: Optional[int] = None
    score1: Optional[int] = Field(None, ge=0)
    score2: Optional[int] = Field(None, ge=0)
    status: Optional[MatchStatus] = None
    winner_id: Optional[int] = None
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    notes: Optional[str] = None


class MatchOut(MatchBase):
    id: int
    score1: Optional[int] = None
    score2: Optional[int] = None
    winner_id: Optional[int] = None
    status: MatchStatus
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None

    class Config:
        from_attributes = True


class MatchDetailOut(MatchOut):
    participant1: Optional[ParticipantOut] = None
    participant2: Optional[ParticipantOut] = None
    winner: Optional[ParticipantOut] = None
    tournament: TournamentOut

    class Config:
        from_attributes = True


# ========== RESULT SUBMISSION ==========
class ResultSubmit(BaseModel):
    score1: int = Field(..., ge=0)
    score2: int = Field(..., ge=0)
    notes: Optional[str] = None


# ========== BRACKET GENERATION ==========
class BracketGenerate(BaseModel):
    seed_type: str = Field("random", regex="^(random|rating)$")


# Forward references для рекурсивных схем
TournamentDetailOut.update_forward_refs()
ParticipantDetailOut.update_forward_refs()
MatchDetailOut.update_forward_refs()