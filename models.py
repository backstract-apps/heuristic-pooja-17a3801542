from sqlalchemy.ext.declarative import as_declarative, declared_attr
from sqlalchemy.orm import class_mapper
import uuid
from datetime import datetime
from decimal import Decimal

from sqlalchemy import Column, Integer, String, Boolean, DateTime, Time, Float, Text, ForeignKey, JSON, Numeric, Date, \
    TIMESTAMP, UUID, LargeBinary, text as text_sql, Interval
from sqlalchemy.types import Enum
from sqlalchemy.ext.declarative import declarative_base


@as_declarative()
class Base:
    id: int
    __name__: str

    # Auto-generate table name if not provided
    @declared_attr
    def __tablename__(cls):
        return cls.__name__.lower()

    # Generic to_dict() method
    def to_dict(self):
        """
        Converts the SQLAlchemy model instance to a dictionary, ensuring UUID fields are converted to strings.
        """
        result = {}
        for column in class_mapper(self.__class__).columns:
            value = getattr(self, column.key)
                # Handle UUID fields
            if isinstance(value, uuid.UUID):
                value = str(value)
            # Handle datetime fields
            elif isinstance(value, datetime):
                value = value.isoformat()  # Convert to ISO 8601 string
            # Handle Decimal fields
            elif isinstance(value, Decimal):
                value = float(value)

            result[column.key] = value
        return result




class EntityRelationships(Base):
    __tablename__ = "entity_relationships"

    id = Column(Integer, primary_key=True, autoincrement=True)
    universe_id = Column(Integer)
    entity_a_id = Column(Integer)
    entity_b_id = Column(Integer)
    relationship_type = Column(String)
    strength = Column(Float)
    started_tick = Column(Integer)
    ended_tick = Column(Integer, nullable=True)
    data = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class GodInterventions(Base):
    __tablename__ = "god_interventions"

    id = Column(Integer, primary_key=True, autoincrement=True)
    universe_id = Column(Integer)
    user_id = Column(Integer)
    action_type = Column(String)
    target_entity_id = Column(Integer, nullable=True)
    tick = Column(Integer)
    divine_energy_cost = Column(Integer)
    parameters = Column(String, nullable=True)
    consequences = Column(String, nullable=True)
    triggered_event_id = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PhysicsLawPresets(Base):
    __tablename__ = "physics_law_presets"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, nullable=True)
    name = Column(String)
    description = Column(String, nullable=True)
    gravity = Column(Float)
    mutation_rate = Column(Float)
    resource_abundance = Column(Float)
    disaster_frequency = Column(Float)
    tech_speed = Column(Float)
    faith_rate = Column(Float)
    sim_awareness_threshold = Column(Float)
    is_system_preset = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class PublicRecapSettings(Base):
    __tablename__ = "public_recap_settings"

    id = Column(Integer, primary_key=True, autoincrement=True)
    universe_id = Column(Integer)
    show_god_interventions = Column(Integer)
    show_extinction_events = Column(Integer)
    show_civilization_rankings = Column(Integer)
    show_species_profiles = Column(Integer)
    show_timeline_highlights = Column(Integer)
    show_physics_laws = Column(Integer)
    custom_tagline = Column(String, nullable=True)
    published_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SimulationEntities(Base):
    __tablename__ = "simulation_entities"

    id = Column(Integer, primary_key=True, autoincrement=True)
    universe_id = Column(Integer)
    entity_type = Column(String)
    name = Column(String)
    status = Column(String)
    data = Column(String, nullable=True)
    parent_entity_id = Column(Integer, nullable=True)
    born_tick = Column(Integer)
    died_tick = Column(Integer, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SimulationEvents(Base):
    __tablename__ = "simulation_events"

    id = Column(Integer, primary_key=True, autoincrement=True)
    universe_id = Column(Integer)
    tick = Column(Integer)
    event_type = Column(String)
    title = Column(String)
    description = Column(String, nullable=True)
    severity = Column(String)
    entity_ids = Column(String, nullable=True)
    god_action_data = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class SimulationTickLogs(Base):
    __tablename__ = "simulation_tick_logs"

    id = Column(Integer, primary_key=True, autoincrement=True)
    universe_id = Column(Integer)
    tick = Column(Integer)
    tick_duration_ms = Column(Integer, nullable=True)
    entities_updated = Column(Integer)
    events_generated = Column(Integer)
    metrics_snapshot = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Snapshots(Base):
    __tablename__ = "snapshots"

    id = Column(Integer, primary_key=True, autoincrement=True)
    universe_id = Column(Integer)
    user_id = Column(Integer)
    name = Column(String)
    tick = Column(Integer)
    universe_state = Column(String)
    branch_parent_id = Column(Integer, nullable=True)
    is_branch_root = Column(Integer)
    notes = Column(String, nullable=True)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class UniverseBranches(Base):
    __tablename__ = "universe_branches"

    id = Column(Integer, primary_key=True, autoincrement=True)
    parent_universe_id = Column(Integer)
    child_universe_id = Column(Integer)
    branch_snapshot_id = Column(Integer)
    branch_tick = Column(Integer)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Universes(Base):
    __tablename__ = "universes"

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer)
    name = Column(String)
    seed = Column(String)
    status = Column(String)
    current_tick = Column(Integer)
    age_years = Column(Float)
    starting_condition = Column(String)
    is_public = Column(Integer)
    public_slug = Column(String, nullable=True)
    physics_laws = Column(String, nullable=True)
    metrics = Column(String, nullable=True)
    last_simulated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))
    updated_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


class Users(Base):
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, autoincrement=True)
    email = Column(String)
    password = Column(String)
    created_at_dt = Column(DateTime, nullable=True, server_default=text_sql("now()"))


