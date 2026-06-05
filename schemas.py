from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class EntityRelationships(BaseModel):
    universe_id: int
    entity_a_id: int
    entity_b_id: int
    relationship_type: str
    strength: float
    started_tick: int
    ended_tick: Optional[Union[int, float]]=None
    data: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadEntityRelationships(BaseModel):
    universe_id: int
    entity_a_id: int
    entity_b_id: int
    relationship_type: str
    strength: float
    started_tick: int
    ended_tick: Optional[Union[int, float]]=None
    data: Optional[str]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class GodInterventions(BaseModel):
    universe_id: int
    user_id: int
    action_type: str
    target_entity_id: Optional[Union[int, float]]=None
    tick: int
    divine_energy_cost: int
    parameters: Optional[str]=None
    consequences: Optional[str]=None
    triggered_event_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadGodInterventions(BaseModel):
    universe_id: int
    user_id: int
    action_type: str
    target_entity_id: Optional[Union[int, float]]=None
    tick: int
    divine_energy_cost: int
    parameters: Optional[str]=None
    consequences: Optional[str]=None
    triggered_event_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PhysicsLawPresets(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str
    description: Optional[str]=None
    gravity: float
    mutation_rate: float
    resource_abundance: float
    disaster_frequency: float
    tech_speed: float
    faith_rate: float
    sim_awareness_threshold: float
    is_system_preset: int
    created_at_dt: Optional[Any]=None


class ReadPhysicsLawPresets(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str
    description: Optional[str]=None
    gravity: float
    mutation_rate: float
    resource_abundance: float
    disaster_frequency: float
    tech_speed: float
    faith_rate: float
    sim_awareness_threshold: float
    is_system_preset: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class PublicRecapSettings(BaseModel):
    universe_id: int
    show_god_interventions: int
    show_extinction_events: int
    show_civilization_rankings: int
    show_species_profiles: int
    show_timeline_highlights: int
    show_physics_laws: int
    custom_tagline: Optional[str]=None
    published_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadPublicRecapSettings(BaseModel):
    universe_id: int
    show_god_interventions: int
    show_extinction_events: int
    show_civilization_rankings: int
    show_species_profiles: int
    show_timeline_highlights: int
    show_physics_laws: int
    custom_tagline: Optional[str]=None
    published_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SimulationEntities(BaseModel):
    universe_id: int
    entity_type: str
    name: str
    status: str
    data: Optional[str]=None
    parent_entity_id: Optional[Union[int, float]]=None
    born_tick: int
    died_tick: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadSimulationEntities(BaseModel):
    universe_id: int
    entity_type: str
    name: str
    status: str
    data: Optional[str]=None
    parent_entity_id: Optional[Union[int, float]]=None
    born_tick: int
    died_tick: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SimulationEvents(BaseModel):
    universe_id: int
    tick: int
    event_type: str
    title: str
    description: Optional[str]=None
    severity: str
    entity_ids: Optional[str]=None
    god_action_data: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadSimulationEvents(BaseModel):
    universe_id: int
    tick: int
    event_type: str
    title: str
    description: Optional[str]=None
    severity: str
    entity_ids: Optional[str]=None
    god_action_data: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class SimulationTickLogs(BaseModel):
    universe_id: int
    tick: int
    tick_duration_ms: Optional[Union[int, float]]=None
    entities_updated: int
    events_generated: int
    metrics_snapshot: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadSimulationTickLogs(BaseModel):
    universe_id: int
    tick: int
    tick_duration_ms: Optional[Union[int, float]]=None
    entities_updated: int
    events_generated: int
    metrics_snapshot: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Snapshots(BaseModel):
    universe_id: int
    user_id: int
    name: str
    tick: int
    universe_state: str
    branch_parent_id: Optional[Union[int, float]]=None
    is_branch_root: int
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadSnapshots(BaseModel):
    universe_id: int
    user_id: int
    name: str
    tick: int
    universe_state: str
    branch_parent_id: Optional[Union[int, float]]=None
    is_branch_root: int
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class UniverseBranches(BaseModel):
    parent_universe_id: int
    child_universe_id: int
    branch_snapshot_id: int
    branch_tick: int
    created_at_dt: Optional[Any]=None


class ReadUniverseBranches(BaseModel):
    parent_universe_id: int
    child_universe_id: int
    branch_snapshot_id: int
    branch_tick: int
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Universes(BaseModel):
    user_id: int
    name: str
    seed: str
    status: str
    current_tick: int
    age_years: float
    starting_condition: str
    is_public: int
    public_slug: Optional[str]=None
    physics_laws: Optional[str]=None
    metrics: Optional[str]=None
    last_simulated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadUniverses(BaseModel):
    user_id: int
    name: str
    seed: str
    status: str
    current_tick: int
    age_years: float
    starting_condition: str
    is_public: int
    public_slug: Optional[str]=None
    physics_laws: Optional[str]=None
    metrics: Optional[str]=None
    last_simulated_at_dt: Optional[Any]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Users(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None


class ReadUsers(BaseModel):
    email: str
    password: str
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostPhysicsLawPresets(BaseModel):
    user_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    gravity: Any = Field(...)
    mutation_rate: Any = Field(...)
    resource_abundance: Any = Field(...)
    disaster_frequency: Any = Field(...)
    tech_speed: Any = Field(...)
    faith_rate: Any = Field(...)
    sim_awareness_threshold: Any = Field(...)
    is_system_preset: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostEntityRelationships(BaseModel):
    universe_id: Union[int, float] = Field(...)
    entity_a_id: Union[int, float] = Field(...)
    entity_b_id: Union[int, float] = Field(...)
    relationship_type: str = Field(..., max_length=40)
    strength: Any = Field(...)
    started_tick: Union[int, float] = Field(...)
    ended_tick: Optional[Union[int, float]]=None
    data: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPublicRecapSettings(BaseModel):
    universe_id: int = Field(...)
    show_god_interventions: int = Field(...)
    show_extinction_events: int = Field(...)
    show_civilization_rankings: int = Field(...)
    show_species_profiles: int = Field(...)
    show_timeline_highlights: int = Field(...)
    show_physics_laws: int = Field(...)
    custom_tagline: Optional[str]=None
    published_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPublicRecapSettingsId(BaseModel):
    id: str = Field(..., max_length=100)
    universe_id: Union[int, float] = Field(...)
    show_god_interventions: Union[int, float] = Field(...)
    show_extinction_events: Union[int, float] = Field(...)
    show_civilization_rankings: Union[int, float] = Field(...)
    show_species_profiles: Union[int, float] = Field(...)
    show_timeline_highlights: Union[int, float] = Field(...)
    show_physics_laws: Union[int, float] = Field(...)
    custom_tagline: Optional[str]=None
    published_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSnapshots(BaseModel):
    universe_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    tick: Union[int, float] = Field(...)
    universe_state: str = Field(..., max_length=100)
    branch_parent_id: Optional[Union[int, float]]=None
    is_branch_root: Union[int, float] = Field(...)
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSnapshotsId(BaseModel):
    id: str = Field(..., max_length=100)
    universe_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    tick: Union[int, float] = Field(...)
    universe_state: str = Field(..., max_length=100)
    branch_parent_id: Optional[Union[int, float]]=None
    is_branch_root: Union[int, float] = Field(...)
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUniverses(BaseModel):
    user_id: int = Field(...)
    name: str = Field(..., max_length=100)
    seed: str = Field(..., max_length=64)
    status: str = Field(..., max_length=20)
    current_tick: int = Field(...)
    age_years: Any = Field(...)
    starting_condition: str = Field(..., max_length=40)
    is_public: int = Field(...)
    public_slug: Optional[str]=None
    physics_laws: Optional[str]=None
    metrics: Optional[str]=None
    last_simulated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUniversesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: str = Field(..., max_length=100)
    seed: str = Field(..., max_length=64)
    status: str = Field(..., max_length=20)
    current_tick: Union[int, float] = Field(...)
    age_years: Any = Field(...)
    starting_condition: str = Field(..., max_length=40)
    is_public: Union[int, float] = Field(...)
    public_slug: Optional[str]=None
    physics_laws: Optional[str]=None
    metrics: Optional[str]=None
    last_simulated_at_dt: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSimulationTickLogs(BaseModel):
    universe_id: Union[int, float] = Field(...)
    tick: Union[int, float] = Field(...)
    tick_duration_ms: Optional[Union[int, float]]=None
    entities_updated: Union[int, float] = Field(...)
    events_generated: Union[int, float] = Field(...)
    metrics_snapshot: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSimulationTickLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    universe_id: Union[int, float] = Field(...)
    tick: Union[int, float] = Field(...)
    tick_duration_ms: Optional[Union[int, float]]=None
    entities_updated: Union[int, float] = Field(...)
    events_generated: Union[int, float] = Field(...)
    metrics_snapshot: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUsers(BaseModel):
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUsersId(BaseModel):
    id: str = Field(..., max_length=100)
    email: str = Field(..., max_length=255)
    password: str = Field(..., max_length=255)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutEntityRelationshipsId(BaseModel):
    id: str = Field(..., max_length=100)
    universe_id: Union[int, float] = Field(...)
    entity_a_id: Union[int, float] = Field(...)
    entity_b_id: Union[int, float] = Field(...)
    relationship_type: str = Field(..., max_length=40)
    strength: Any = Field(...)
    started_tick: Union[int, float] = Field(...)
    ended_tick: Optional[Union[int, float]]=None
    data: Optional[str]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostSimulationEntities(BaseModel):
    universe_id: Union[int, float] = Field(...)
    entity_type: str = Field(..., max_length=30)
    name: str = Field(..., max_length=100)
    status: str = Field(..., max_length=30)
    data: Optional[str]=None
    parent_entity_id: Optional[Union[int, float]]=None
    born_tick: Union[int, float] = Field(...)
    died_tick: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSimulationEntitiesId(BaseModel):
    id: str = Field(..., max_length=100)
    universe_id: Union[int, float] = Field(...)
    entity_type: str = Field(..., max_length=30)
    name: str = Field(..., max_length=100)
    status: str = Field(..., max_length=30)
    data: Optional[str]=None
    parent_entity_id: Optional[Union[int, float]]=None
    born_tick: Union[int, float] = Field(...)
    died_tick: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostGodInterventions(BaseModel):
    universe_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    action_type: str = Field(..., max_length=60)
    target_entity_id: Optional[Union[int, float]]=None
    tick: Union[int, float] = Field(...)
    divine_energy_cost: Union[int, float] = Field(...)
    parameters: Optional[str]=None
    consequences: Optional[str]=None
    triggered_event_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutGodInterventionsId(BaseModel):
    id: str = Field(..., max_length=100)
    universe_id: Union[int, float] = Field(...)
    user_id: Union[int, float] = Field(...)
    action_type: str = Field(..., max_length=60)
    target_entity_id: Optional[Union[int, float]]=None
    tick: Union[int, float] = Field(...)
    divine_energy_cost: Union[int, float] = Field(...)
    parameters: Optional[str]=None
    consequences: Optional[str]=None
    triggered_event_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostSimulationEvents(BaseModel):
    universe_id: Union[int, float] = Field(...)
    tick: Union[int, float] = Field(...)
    event_type: str = Field(..., max_length=40)
    title: str = Field(..., max_length=200)
    description: Optional[str]=None
    severity: str = Field(..., max_length=20)
    entity_ids: Optional[str]=None
    god_action_data: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutSimulationEventsId(BaseModel):
    id: str = Field(..., max_length=100)
    universe_id: Union[int, float] = Field(...)
    tick: Union[int, float] = Field(...)
    event_type: str = Field(..., max_length=40)
    title: str = Field(..., max_length=200)
    description: Optional[str]=None
    severity: str = Field(..., max_length=20)
    entity_ids: Optional[str]=None
    god_action_data: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutPhysicsLawPresetsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Optional[Union[int, float]]=None
    name: str = Field(..., max_length=100)
    description: Optional[str]=None
    gravity: Any = Field(...)
    mutation_rate: Any = Field(...)
    resource_abundance: Any = Field(...)
    disaster_frequency: Any = Field(...)
    tech_speed: Any = Field(...)
    faith_rate: Any = Field(...)
    sim_awareness_threshold: Any = Field(...)
    is_system_preset: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostUniverseBranches(BaseModel):
    parent_universe_id: Union[int, float] = Field(...)
    child_universe_id: Union[int, float] = Field(...)
    branch_snapshot_id: Union[int, float] = Field(...)
    branch_tick: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutUniverseBranchesId(BaseModel):
    id: str = Field(..., max_length=100)
    parent_universe_id: Union[int, float] = Field(...)
    child_universe_id: Union[int, float] = Field(...)
    branch_snapshot_id: Union[int, float] = Field(...)
    branch_tick: Union[int, float] = Field(...)
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetPhysicsLawPresetsIdQueryParams(BaseModel):
    """Query parameter validation for get_physics_law_presets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetEntityRelationshipsIdQueryParams(BaseModel):
    """Query parameter validation for get_entity_relationships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetPublicRecapSettingsIdQueryParams(BaseModel):
    """Query parameter validation for get_public_recap_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePublicRecapSettingsIdQueryParams(BaseModel):
    """Query parameter validation for delete_public_recap_settings_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for get_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSnapshotsIdQueryParams(BaseModel):
    """Query parameter validation for delete_snapshots_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUniversesIdQueryParams(BaseModel):
    """Query parameter validation for get_universes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUniversesIdQueryParams(BaseModel):
    """Query parameter validation for delete_universes_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSimulationTickLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_simulation_tick_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSimulationTickLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_simulation_tick_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteEntityRelationshipsIdQueryParams(BaseModel):
    """Query parameter validation for delete_entity_relationships_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSimulationEntitiesIdQueryParams(BaseModel):
    """Query parameter validation for get_simulation_entities_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSimulationEntitiesIdQueryParams(BaseModel):
    """Query parameter validation for delete_simulation_entities_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetGodInterventionsIdQueryParams(BaseModel):
    """Query parameter validation for get_god_interventions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteGodInterventionsIdQueryParams(BaseModel):
    """Query parameter validation for delete_god_interventions_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetSimulationEventsIdQueryParams(BaseModel):
    """Query parameter validation for get_simulation_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteSimulationEventsIdQueryParams(BaseModel):
    """Query parameter validation for delete_simulation_events_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeletePhysicsLawPresetsIdQueryParams(BaseModel):
    """Query parameter validation for delete_physics_law_presets_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUniverseBranchesIdQueryParams(BaseModel):
    """Query parameter validation for get_universe_branches_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUniverseBranchesIdQueryParams(BaseModel):
    """Query parameter validation for delete_universe_branches_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
