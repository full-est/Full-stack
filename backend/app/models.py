from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, Boolean, Enum, Text
from sqlalchemy.orm import relationship
from backend.app.database import Base
import datetime
import enum


# Enums для базы данных
class TournamentSystem(str, enum.Enum):
    SINGLE_ELIMINATION = "single_elimination"
    DOUBLE_ELIMINATION = "double_elimination"
    SWISS = "swiss"
    ROUND_ROBIN = "round_robin"


class TournamentStatus(str, enum.Enum):
    PLANNED = "planned"
    REGISTRATION = "registration"
    ONGOING = "ongoing"
    FINISHED = "finished"


class UserRole(str, enum.Enum):
    PARTICIPANT = "participant"
    REFEREE = "referee"


class MatchStatus(str, enum.Enum):
    SCHEDULED = "scheduled"
    LIVE = "live"
    FINISHED = "finished"
    CANCELLED = "cancelled"


class ParticipantStatus(str, enum.Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    DISQUALIFIED = "disqualified"
    WITHDRAWN = "withdrawn"


class User(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    username = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.PARTICIPANT)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)

    # Relationships
    created_tournaments = relationship("Tournament", back_populates="creator")
    participations = relationship("Participant", back_populates="user")
    refereed_tournaments = relationship("Tournament", secondary="tournament_referees", back_populates="referees")


class Tournament(Base):
    __tablename__ = "tournaments"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String, nullable=False)
    description = Column(Text)
    system = Column(Enum(TournamentSystem), nullable=False)
    status = Column(Enum(TournamentStatus), default=TournamentStatus.PLANNED)
    creator_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    max_participants = Column(Integer)
    current_participants = Column(Integer, default=0)
    start_date = Column(DateTime, nullable=True)
    end_date = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)
    is_public = Column(Boolean, default=True)
    rules = Column(Text, nullable=True)

    # Relationships
    creator = relationship("User", back_populates="created_tournaments")
    participants = relationship("Participant", back_populates="tournament")
    matches = relationship("Match", back_populates="tournament")
    referees = relationship("User", secondary="tournament_referees", back_populates="refereed_tournaments")


class TournamentReferee(Base):
    __tablename__ = "tournament_referees"

    tournament_id = Column(Integer, ForeignKey("tournaments.id"), primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id"), primary_key=True)


class Participant(Base):
    __tablename__ = "participants"

    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)
    tournament_id = Column(Integer, ForeignKey("tournaments.id"), nullable=False)
    rating = Column(Integer, default=1000)
    status = Column(Enum(ParticipantStatus), default=ParticipantStatus.PENDING)
    joined_at = Column(DateTime, default=datetime.datetime.utcnow)
    seed = Column(Integer, nullable=True)  # Для жеребьевки

    # Relationships
    user = relationship("User", back_populates="participations")
    tournament = relationship("Tournament", back_populates="participants")
    matches_as_p1 = relationship("Match", foreign_keys="Match.participant1_id", back_populates="participant1")
    matches_as_p2 = relationship("Match", foreign_keys="Match.participant2_id", back_populates="participant2")
    matches_won = relationship("Match", foreign_keys="Match.winner_id", back_populates="winner")


class Match(Base):
    __tablename__ = "matches"

    id = Column(Integer, primary_key=True, index=True)
    tournament_id = Column(Integer, ForeignKey("tournaments.id"), nullable=False)

    # Участники (могут быть null до жеребьевки)
    participant1_id = Column(Integer, ForeignKey("participants.id"), nullable=True)
    participant2_id = Column(Integer, ForeignKey("participants.id"), nullable=True)
    winner_id = Column(Integer, ForeignKey("participants.id"), nullable=True)

    # Для построения сетки
    round = Column(Integer)  # Раунд: 1, 2, 3... или для Swiss: раунд 1, 2, 3
    match_number = Column(Integer)  # Номер матча в раунде
    bracket = Column(String, nullable=True)  # 'upper', 'lower', 'final' для двойного выбывания
    next_match_id = Column(Integer, ForeignKey("matches.id"), nullable=True)
    next_match_position = Column(Integer, nullable=True)  # 1 или 2 в следующем матче

    # Результаты
    score1 = Column(Integer, nullable=True)
    score2 = Column(Integer, nullable=True)
    status = Column(Enum(MatchStatus), default=MatchStatus.SCHEDULED)
    start_time = Column(DateTime, nullable=True)
    end_time = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)

    # Relationships
    tournament = relationship("Tournament", back_populates="matches")
    participant1 = relationship("Participant", foreign_keys=[participant1_id], back_populates="matches_as_p1")
    participant2 = relationship("Participant", foreign_keys=[participant2_id], back_populates="matches_as_p2")
    winner = relationship("Participant", foreign_keys=[winner_id], back_populates="matches_won")