from sqlalchemy.orm import Session, aliased
from database import SessionLocal
from sqlalchemy import and_, or_
from typing import *
from loguru import logger
from fastapi import Request, UploadFile, HTTPException, status
from fastapi.responses import RedirectResponse, StreamingResponse
import models, schemas
import boto3
import jwt
from datetime import datetime, timezone, date, time
import requests
import math
import os
import json
import random
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from agents import (
    Agent,
    Runner,
    RunConfig,
    ModelSettings,
    InputGuardrail,
    OutputGuardrail,
)
import agent_session_store as store


load_dotenv()


def convert_to_datetime(date_string):
    if date_string is None:
        return datetime.now()
    if not date_string.strip():
        return datetime.now()
    if "T" in date_string:
        try:
            return datetime.fromisoformat(date_string.replace("Z", "+00:00"))
        except ValueError:
            date_part = date_string.split("T")[0]
            try:
                return datetime.strptime(date_part, "%Y-%m-%d")
            except ValueError:
                return datetime.now()
    else:
        # Try to determine format based on first segment
        parts = date_string.split("-")
        if len(parts[0]) == 4:
            # Likely YYYY-MM-DD format
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        # Try DD-MM-YYYY format
        try:
            return datetime.strptime(date_string, "%d-%m-%Y")
        except ValueError:
            return datetime.now()

        # Fallback: try YYYY-MM-DD if not already tried
        if len(parts[0]) != 4:
            try:
                return datetime.strptime(date_string, "%Y-%m-%d")
            except ValueError:
                return datetime.now()

        return datetime.now()


class SessionStoreAdapter:

    def load_session(self, session_id: str) -> dict:
        return store.load_session_memory(session_id)

    def save_session(self, session_id: str, data: dict) -> None:
        store.save_session_memory(session_id, data)


_memory_adapter = SessionStoreAdapter()


async def agent_create_session(body: str):
    """Start a new chat session."""
    meta = store.create_session(title=body, session_id=body)
    return meta


async def agent_get_history(session_id: str):
    """Return the human-readable message history for a session."""
    if not store.get_session(session_id):
        raise HTTPException(404, "Session not found")
    messages = store.get_chat_history(session_id)
    return {"session_id": session_id, "messages": messages}


async def _agent_generate_title(
    first_message: str, run_config: RunConfig, agent: Agent
) -> str:
    """Ask the LLM for a short 4-word session title from the first user message."""
    try:
        result = await asyncio.wait_for(
            Runner.run(
                agent,
                f"Give a 4-word title (no quotes, no punctuation) that summarises this message: {first_message[:300]}",
                run_config=run_config,
            ),
            timeout=15,
        )
        title = str(result.final_output).strip()[:60]
        return title if title else first_message[:40]
    except Exception:
        return first_message[:40]


async def get_universe_branches(
    request: Request,
    db: Session,
):

    query = db.query(models.UniverseBranches)

    universe_branches_all = query.all()
    universe_branches_all = (
        [new_data.to_dict() for new_data in universe_branches_all]
        if universe_branches_all
        else universe_branches_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"universe_branches_all": universe_branches_all},
    }
    return res


async def get_simulation_entities(
    request: Request,
    db: Session,
):

    query = db.query(models.SimulationEntities)

    simulation_entities_all = query.all()
    simulation_entities_all = (
        [new_data.to_dict() for new_data in simulation_entities_all]
        if simulation_entities_all
        else simulation_entities_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"simulation_entities_all": simulation_entities_all},
    }
    return res


async def get_god_interventions(
    request: Request,
    db: Session,
):

    query = db.query(models.GodInterventions)

    god_interventions_all = query.all()
    god_interventions_all = (
        [new_data.to_dict() for new_data in god_interventions_all]
        if god_interventions_all
        else god_interventions_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"god_interventions_all": god_interventions_all},
    }
    return res


async def get_simulation_events(
    request: Request,
    db: Session,
):

    query = db.query(models.SimulationEvents)

    simulation_events_all = query.all()
    simulation_events_all = (
        [new_data.to_dict() for new_data in simulation_events_all]
        if simulation_events_all
        else simulation_events_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"simulation_events_all": simulation_events_all},
    }
    return res


async def get_snapshots(
    request: Request,
    db: Session,
):

    query = db.query(models.Snapshots)

    snapshots_all = query.all()
    snapshots_all = (
        [new_data.to_dict() for new_data in snapshots_all]
        if snapshots_all
        else snapshots_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snapshots_all": snapshots_all},
    }
    return res


async def get_universes(
    request: Request,
    db: Session,
):

    query = db.query(models.Universes)

    universes_all = query.all()
    universes_all = (
        [new_data.to_dict() for new_data in universes_all]
        if universes_all
        else universes_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"universes_all": universes_all},
    }
    return res


async def get_users(
    request: Request,
    db: Session,
):

    query = db.query(models.Users)

    users_all = query.all()
    users_all = (
        [new_data.to_dict() for new_data in users_all] if users_all else users_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_all": users_all},
    }
    return res


async def get_physics_law_presets(
    request: Request,
    db: Session,
):

    query = db.query(models.PhysicsLawPresets)

    physics_law_presets_all = query.all()
    physics_law_presets_all = (
        [new_data.to_dict() for new_data in physics_law_presets_all]
        if physics_law_presets_all
        else physics_law_presets_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"physics_law_presets_all": physics_law_presets_all},
    }
    return res


async def get_physics_law_presets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PhysicsLawPresets)
    query = query.filter(and_(models.PhysicsLawPresets.id == id))

    physics_law_presets_one = query.first()

    physics_law_presets_one = (
        (
            physics_law_presets_one.to_dict()
            if hasattr(physics_law_presets_one, "to_dict")
            else vars(physics_law_presets_one)
        )
        if physics_law_presets_one
        else physics_law_presets_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"physics_law_presets_one": physics_law_presets_one},
    }
    return res


async def post_physics_law_presets(
    request: Request,
    db: Session,
    raw_data: schemas.PostPhysicsLawPresets,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    description: str = raw_data.description
    gravity: float = raw_data.gravity
    mutation_rate: float = raw_data.mutation_rate
    resource_abundance: float = raw_data.resource_abundance
    disaster_frequency: float = raw_data.disaster_frequency
    tech_speed: float = raw_data.tech_speed
    faith_rate: float = raw_data.faith_rate
    sim_awareness_threshold: float = raw_data.sim_awareness_threshold
    is_system_preset: Union[int, float] = raw_data.is_system_preset
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "gravity": gravity,
        "user_id": user_id,
        "faith_rate": faith_rate,
        "tech_speed": tech_speed,
        "description": description,
        "created_at_dt": created_at_dt,
        "mutation_rate": mutation_rate,
        "is_system_preset": is_system_preset,
        "disaster_frequency": disaster_frequency,
        "resource_abundance": resource_abundance,
        "sim_awareness_threshold": sim_awareness_threshold,
    }
    new_physics_law_presets = models.PhysicsLawPresets(**record_to_be_added)
    db.add(new_physics_law_presets)
    db.commit()
    db.refresh(new_physics_law_presets)
    physics_law_presets_inserted_record = new_physics_law_presets.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "physics_law_presets_inserted_record": physics_law_presets_inserted_record
        },
    }
    return res


async def get_entity_relationships(
    request: Request,
    db: Session,
):

    query = db.query(models.EntityRelationships)

    entity_relationships_all = query.all()
    entity_relationships_all = (
        [new_data.to_dict() for new_data in entity_relationships_all]
        if entity_relationships_all
        else entity_relationships_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"entity_relationships_all": entity_relationships_all},
    }
    return res


async def get_entity_relationships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EntityRelationships)
    query = query.filter(and_(models.EntityRelationships.id == id))

    entity_relationships_one = query.first()

    entity_relationships_one = (
        (
            entity_relationships_one.to_dict()
            if hasattr(entity_relationships_one, "to_dict")
            else vars(entity_relationships_one)
        )
        if entity_relationships_one
        else entity_relationships_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"entity_relationships_one": entity_relationships_one},
    }
    return res


async def post_entity_relationships(
    request: Request,
    db: Session,
    raw_data: schemas.PostEntityRelationships,
):
    universe_id: Union[int, float] = raw_data.universe_id
    entity_a_id: Union[int, float] = raw_data.entity_a_id
    entity_b_id: Union[int, float] = raw_data.entity_b_id
    relationship_type: str = raw_data.relationship_type
    strength: float = raw_data.strength
    started_tick: Union[int, float] = raw_data.started_tick
    ended_tick: Union[int, float] = raw_data.ended_tick
    data: str = raw_data.data
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "data": data,
        "strength": strength,
        "ended_tick": ended_tick,
        "entity_a_id": entity_a_id,
        "entity_b_id": entity_b_id,
        "universe_id": universe_id,
        "started_tick": started_tick,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "relationship_type": relationship_type,
    }
    new_entity_relationships = models.EntityRelationships(**record_to_be_added)
    db.add(new_entity_relationships)
    db.commit()
    db.refresh(new_entity_relationships)
    entity_relationships_inserted_record = new_entity_relationships.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "entity_relationships_inserted_record": entity_relationships_inserted_record
        },
    }
    return res


async def get_public_recap_settings(
    request: Request,
    db: Session,
):

    query = db.query(models.PublicRecapSettings)

    public_recap_settings_all = query.all()
    public_recap_settings_all = (
        [new_data.to_dict() for new_data in public_recap_settings_all]
        if public_recap_settings_all
        else public_recap_settings_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"public_recap_settings_all": public_recap_settings_all},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_login_google(
    request: Request,
    db: Session,
):

    # define client

    try:
        import httpx

        async def google_login():
            async with httpx.AsyncClient() as client:
                headers = {
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJ1eGF5dXNoc290aUBnbWFpbC5jb20iLCAidXNlcl9pZCI6ICI4YjU3N2U5ODk3MDM0NTJhYTU3NTY4OTM5MGI1MDA1ZSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTAxIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICJBeXVzaCIsICJzaWdudXBfcXVlc3Rpb24iOiAwLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4MTI4NjQzOSwgImV4cGlyeV90aW1lIjogMTc4MTI4NjQzOX2ARPLgvDMtbWO3rCrDLiNr48gh7oawMeWudofXtRLkLmQ22FyMLdwEABFCYyY5A8c9tiYAqncFwBfCG6aOKkQC",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_ab73b2760a814b5987f1610b4e587024",
                    headers=headers,
                )

            res.raise_for_status()

            try:
                response_obj = dict(res.json())
                final_url = response_obj.get("value")
                return final_url
            except Exception as e:
                return f"https://mayson.dev/not-found?reason={str(e)}"

        return RedirectResponse(url=await google_login())
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_me(
    request: Request,
    db: Session,
):

    # get auth header

    try:
        auth_header = request.headers.get("authorization")
        auth_header = (
            auth_header[7:]
            if auth_header and auth_header.lower().startswith("bearer ")
            else auth_header
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    import jwt

    try:
        user_profile = jwt.decode(
            auth_header,
            """twTSZtMeuoW5onTPeBfjGrjJyp7LbGTIfvkoCq8L2g0=""",
            algorithms=["HS256"],
        )
    except jwt.ExpiredSignatureError:
        raise HTTPException(status_code=401, detail="Token has expired.")
    except jwt.InvalidTokenError:
        raise HTTPException(status_code=401, detail="Invalid token.")

    # profile_data = user_profile["data"]

    try:
        profile_data = user_profile["data"]
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"user_profile": profile_data},
    }
    return res


async def get_simulation_tick_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.SimulationTickLogs)

    simulation_tick_logs_all = query.all()
    simulation_tick_logs_all = (
        [new_data.to_dict() for new_data in simulation_tick_logs_all]
        if simulation_tick_logs_all
        else simulation_tick_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"simulation_tick_logs_all": simulation_tick_logs_all},
    }
    return res


async def get_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    users_one = query.first()

    users_one = (
        (users_one.to_dict() if hasattr(users_one, "to_dict") else vars(users_one))
        if users_one
        else users_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_one": users_one},
    }
    return res


async def get_public_recap_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PublicRecapSettings)
    query = query.filter(and_(models.PublicRecapSettings.id == id))

    public_recap_settings_one = query.first()

    public_recap_settings_one = (
        (
            public_recap_settings_one.to_dict()
            if hasattr(public_recap_settings_one, "to_dict")
            else vars(public_recap_settings_one)
        )
        if public_recap_settings_one
        else public_recap_settings_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"public_recap_settings_one": public_recap_settings_one},
    }
    return res


async def post_public_recap_settings(
    request: Request,
    db: Session,
    raw_data: schemas.PostPublicRecapSettings,
):
    universe_id: Union[int, float] = raw_data.universe_id
    show_god_interventions: Union[int, float] = raw_data.show_god_interventions
    show_extinction_events: Union[int, float] = raw_data.show_extinction_events
    show_civilization_rankings: Union[int, float] = raw_data.show_civilization_rankings
    show_species_profiles: Union[int, float] = raw_data.show_species_profiles
    show_timeline_highlights: Union[int, float] = raw_data.show_timeline_highlights
    show_physics_laws: Union[int, float] = raw_data.show_physics_laws
    custom_tagline: str = raw_data.custom_tagline
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "universe_id": universe_id,
        "updated_at_dt": updated_at_dt,
        "custom_tagline": custom_tagline,
        "published_at_dt": published_at_dt,
        "show_physics_laws": show_physics_laws,
        "show_species_profiles": show_species_profiles,
        "show_extinction_events": show_extinction_events,
        "show_god_interventions": show_god_interventions,
        "show_timeline_highlights": show_timeline_highlights,
        "show_civilization_rankings": show_civilization_rankings,
    }
    new_public_recap_settings = models.PublicRecapSettings(**record_to_be_added)
    db.add(new_public_recap_settings)
    db.commit()
    db.refresh(new_public_recap_settings)
    public_recap_settings_inserted_record = new_public_recap_settings.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "public_recap_settings_inserted_record": public_recap_settings_inserted_record
        },
    }
    return res


async def put_public_recap_settings_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPublicRecapSettingsId,
):
    id: str = raw_data.id
    universe_id: Union[int, float] = raw_data.universe_id
    show_god_interventions: Union[int, float] = raw_data.show_god_interventions
    show_extinction_events: Union[int, float] = raw_data.show_extinction_events
    show_civilization_rankings: Union[int, float] = raw_data.show_civilization_rankings
    show_species_profiles: Union[int, float] = raw_data.show_species_profiles
    show_timeline_highlights: Union[int, float] = raw_data.show_timeline_highlights
    show_physics_laws: Union[int, float] = raw_data.show_physics_laws
    custom_tagline: str = raw_data.custom_tagline
    published_at_dt: str = convert_to_datetime(raw_data.published_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.PublicRecapSettings)
    query = query.filter(and_(models.PublicRecapSettings.id == id))
    public_recap_settings_edited_record = query.first()

    if public_recap_settings_edited_record:
        for key, value in {
            "id": id,
            "universe_id": universe_id,
            "updated_at_dt": updated_at_dt,
            "custom_tagline": custom_tagline,
            "published_at_dt": published_at_dt,
            "show_physics_laws": show_physics_laws,
            "show_species_profiles": show_species_profiles,
            "show_extinction_events": show_extinction_events,
            "show_god_interventions": show_god_interventions,
            "show_timeline_highlights": show_timeline_highlights,
            "show_civilization_rankings": show_civilization_rankings,
        }.items():
            setattr(public_recap_settings_edited_record, key, value)

        db.commit()

        db.refresh(public_recap_settings_edited_record)

        public_recap_settings_edited_record = (
            public_recap_settings_edited_record.to_dict()
            if hasattr(public_recap_settings_edited_record, "to_dict")
            else vars(public_recap_settings_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "public_recap_settings_edited_record": public_recap_settings_edited_record
        },
    }
    return res


async def delete_public_recap_settings_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PublicRecapSettings)
    query = query.filter(and_(models.PublicRecapSettings.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        public_recap_settings_deleted = record_to_delete.to_dict()
    else:
        public_recap_settings_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"public_recap_settings_deleted": public_recap_settings_deleted},
    }
    return res


async def get_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Snapshots)
    query = query.filter(and_(models.Snapshots.id == id))

    snapshots_one = query.first()

    snapshots_one = (
        (
            snapshots_one.to_dict()
            if hasattr(snapshots_one, "to_dict")
            else vars(snapshots_one)
        )
        if snapshots_one
        else snapshots_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snapshots_one": snapshots_one},
    }
    return res


async def post_snapshots(
    request: Request,
    db: Session,
    raw_data: schemas.PostSnapshots,
):
    universe_id: Union[int, float] = raw_data.universe_id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    tick: Union[int, float] = raw_data.tick
    universe_state: str = raw_data.universe_state
    branch_parent_id: Union[int, float] = raw_data.branch_parent_id
    is_branch_root: Union[int, float] = raw_data.is_branch_root
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "tick": tick,
        "notes": notes,
        "user_id": user_id,
        "universe_id": universe_id,
        "created_at_dt": created_at_dt,
        "is_branch_root": is_branch_root,
        "universe_state": universe_state,
        "branch_parent_id": branch_parent_id,
    }
    new_snapshots = models.Snapshots(**record_to_be_added)
    db.add(new_snapshots)
    db.commit()
    db.refresh(new_snapshots)
    snapshots_inserted_record = new_snapshots.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snapshots_inserted_record": snapshots_inserted_record},
    }
    return res


async def put_snapshots_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSnapshotsId,
):
    id: str = raw_data.id
    universe_id: Union[int, float] = raw_data.universe_id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    tick: Union[int, float] = raw_data.tick
    universe_state: str = raw_data.universe_state
    branch_parent_id: Union[int, float] = raw_data.branch_parent_id
    is_branch_root: Union[int, float] = raw_data.is_branch_root
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Snapshots)
    query = query.filter(and_(models.Snapshots.id == id))
    snapshots_edited_record = query.first()

    if snapshots_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "tick": tick,
            "notes": notes,
            "user_id": user_id,
            "universe_id": universe_id,
            "created_at_dt": created_at_dt,
            "is_branch_root": is_branch_root,
            "universe_state": universe_state,
            "branch_parent_id": branch_parent_id,
        }.items():
            setattr(snapshots_edited_record, key, value)

        db.commit()

        db.refresh(snapshots_edited_record)

        snapshots_edited_record = (
            snapshots_edited_record.to_dict()
            if hasattr(snapshots_edited_record, "to_dict")
            else vars(snapshots_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snapshots_edited_record": snapshots_edited_record},
    }
    return res


async def delete_snapshots_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Snapshots)
    query = query.filter(and_(models.Snapshots.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        snapshots_deleted = record_to_delete.to_dict()
    else:
        snapshots_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"snapshots_deleted": snapshots_deleted},
    }
    return res


async def get_platform_auth_package_mayson_sso_auth_callback(
    request: Request,
    db: Session,
):

    user_identity: str = "i"

    user_password: str = "top_secret_area_51"

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(user_password)

    # get user email from request

    try:
        param_obj = dict(request.query_params)

        not_found_page = "https://mayson.dev/not-found"
        user_identity = param_obj.get(
            "user_email", "no-user-identity-received-from-backend"
        )
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))
    has_a_record = query.count() > 0

    if has_a_record:
        pass

    else:

        record_to_be_added = {"email": user_identity, "password": encrypt_pass}
        new_users = models.Users(**record_to_be_added)
        db.add(new_users)
        db.commit()
        db.refresh(new_users)
        post_user_record = new_users.to_dict()

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == user_identity))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """twTSZtMeuoW5onTPeBfjGrjJyp7LbGTIfvkoCq8L2g0="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    # define client

    try:
        request_token = generated_jwt or "no-generated-jwt"
        request_provider = param_obj.get("provider", "no-provider-from-backend")
        final_url = f'{param_obj.get("frontend-redirect", not_found_page)}?token={request_token}&provider={request_provider}'

        return RedirectResponse(url=final_url)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(500, str(e))

    res = {
        "status": 200,
        "message": "The request has been successfully processed",
        "data": {"message": "success_response"},
    }
    return res


async def get_universes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Universes)
    query = query.filter(and_(models.Universes.id == id))

    universes_one = query.first()

    universes_one = (
        (
            universes_one.to_dict()
            if hasattr(universes_one, "to_dict")
            else vars(universes_one)
        )
        if universes_one
        else universes_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"universes_one": universes_one},
    }
    return res


async def post_universes(
    request: Request,
    db: Session,
    raw_data: schemas.PostUniverses,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    seed: str = raw_data.seed
    status: str = raw_data.status
    current_tick: Union[int, float] = raw_data.current_tick
    age_years: float = raw_data.age_years
    starting_condition: str = raw_data.starting_condition
    is_public: Union[int, float] = raw_data.is_public
    public_slug: str = raw_data.public_slug
    physics_laws: str = raw_data.physics_laws
    metrics: str = raw_data.metrics
    last_simulated_at_dt: str = convert_to_datetime(raw_data.last_simulated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "name": name,
        "seed": seed,
        "status": status,
        "metrics": metrics,
        "user_id": user_id,
        "age_years": age_years,
        "is_public": is_public,
        "public_slug": public_slug,
        "current_tick": current_tick,
        "physics_laws": physics_laws,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "starting_condition": starting_condition,
        "last_simulated_at_dt": last_simulated_at_dt,
    }
    new_universes = models.Universes(**record_to_be_added)
    db.add(new_universes)
    db.commit()
    db.refresh(new_universes)
    universes_inserted_record = new_universes.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"universes_inserted_record": universes_inserted_record},
    }
    return res


async def put_universes_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUniversesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    seed: str = raw_data.seed
    status: str = raw_data.status
    current_tick: Union[int, float] = raw_data.current_tick
    age_years: float = raw_data.age_years
    starting_condition: str = raw_data.starting_condition
    is_public: Union[int, float] = raw_data.is_public
    public_slug: str = raw_data.public_slug
    physics_laws: str = raw_data.physics_laws
    metrics: str = raw_data.metrics
    last_simulated_at_dt: str = convert_to_datetime(raw_data.last_simulated_at_dt)
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Universes)
    query = query.filter(and_(models.Universes.id == id))
    universes_edited_record = query.first()

    if universes_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "seed": seed,
            "status": status,
            "metrics": metrics,
            "user_id": user_id,
            "age_years": age_years,
            "is_public": is_public,
            "public_slug": public_slug,
            "current_tick": current_tick,
            "physics_laws": physics_laws,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "starting_condition": starting_condition,
            "last_simulated_at_dt": last_simulated_at_dt,
        }.items():
            setattr(universes_edited_record, key, value)

        db.commit()

        db.refresh(universes_edited_record)

        universes_edited_record = (
            universes_edited_record.to_dict()
            if hasattr(universes_edited_record, "to_dict")
            else vars(universes_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"universes_edited_record": universes_edited_record},
    }
    return res


async def delete_universes_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Universes)
    query = query.filter(and_(models.Universes.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        universes_deleted = record_to_delete.to_dict()
    else:
        universes_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"universes_deleted": universes_deleted},
    }
    return res


async def get_simulation_tick_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SimulationTickLogs)
    query = query.filter(and_(models.SimulationTickLogs.id == id))

    simulation_tick_logs_one = query.first()

    simulation_tick_logs_one = (
        (
            simulation_tick_logs_one.to_dict()
            if hasattr(simulation_tick_logs_one, "to_dict")
            else vars(simulation_tick_logs_one)
        )
        if simulation_tick_logs_one
        else simulation_tick_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"simulation_tick_logs_one": simulation_tick_logs_one},
    }
    return res


async def post_simulation_tick_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostSimulationTickLogs,
):
    universe_id: Union[int, float] = raw_data.universe_id
    tick: Union[int, float] = raw_data.tick
    tick_duration_ms: Union[int, float] = raw_data.tick_duration_ms
    entities_updated: Union[int, float] = raw_data.entities_updated
    events_generated: Union[int, float] = raw_data.events_generated
    metrics_snapshot: str = raw_data.metrics_snapshot
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "tick": tick,
        "universe_id": universe_id,
        "created_at_dt": created_at_dt,
        "entities_updated": entities_updated,
        "events_generated": events_generated,
        "metrics_snapshot": metrics_snapshot,
        "tick_duration_ms": tick_duration_ms,
    }
    new_simulation_tick_logs = models.SimulationTickLogs(**record_to_be_added)
    db.add(new_simulation_tick_logs)
    db.commit()
    db.refresh(new_simulation_tick_logs)
    simulation_tick_logs_inserted_record = new_simulation_tick_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "simulation_tick_logs_inserted_record": simulation_tick_logs_inserted_record
        },
    }
    return res


async def put_simulation_tick_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSimulationTickLogsId,
):
    id: str = raw_data.id
    universe_id: Union[int, float] = raw_data.universe_id
    tick: Union[int, float] = raw_data.tick
    tick_duration_ms: Union[int, float] = raw_data.tick_duration_ms
    entities_updated: Union[int, float] = raw_data.entities_updated
    events_generated: Union[int, float] = raw_data.events_generated
    metrics_snapshot: str = raw_data.metrics_snapshot
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SimulationTickLogs)
    query = query.filter(and_(models.SimulationTickLogs.id == id))
    simulation_tick_logs_edited_record = query.first()

    if simulation_tick_logs_edited_record:
        for key, value in {
            "id": id,
            "tick": tick,
            "universe_id": universe_id,
            "created_at_dt": created_at_dt,
            "entities_updated": entities_updated,
            "events_generated": events_generated,
            "metrics_snapshot": metrics_snapshot,
            "tick_duration_ms": tick_duration_ms,
        }.items():
            setattr(simulation_tick_logs_edited_record, key, value)

        db.commit()

        db.refresh(simulation_tick_logs_edited_record)

        simulation_tick_logs_edited_record = (
            simulation_tick_logs_edited_record.to_dict()
            if hasattr(simulation_tick_logs_edited_record, "to_dict")
            else vars(simulation_tick_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "simulation_tick_logs_edited_record": simulation_tick_logs_edited_record
        },
    }
    return res


async def delete_simulation_tick_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SimulationTickLogs)
    query = query.filter(and_(models.SimulationTickLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        simulation_tick_logs_deleted = record_to_delete.to_dict()
    else:
        simulation_tick_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"simulation_tick_logs_deleted": simulation_tick_logs_deleted},
    }
    return res


async def post_users(
    request: Request,
    db: Session,
    raw_data: schemas.PostUsers,
):
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "email": email,
        "password": password,
        "created_at_dt": created_at_dt,
    }
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    users_inserted_record = new_users.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_inserted_record": users_inserted_record},
    }
    return res


async def put_users_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUsersId,
):
    id: str = raw_data.id
    email: str = raw_data.email
    password: str = raw_data.password
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))
    users_edited_record = query.first()

    if users_edited_record:
        for key, value in {
            "id": id,
            "email": email,
            "password": password,
            "created_at_dt": created_at_dt,
        }.items():
            setattr(users_edited_record, key, value)

        db.commit()

        db.refresh(users_edited_record)

        users_edited_record = (
            users_edited_record.to_dict()
            if hasattr(users_edited_record, "to_dict")
            else vars(users_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_edited_record": users_edited_record},
    }
    return res


async def delete_users_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        users_deleted = record_to_delete.to_dict()
    else:
        users_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"users_deleted": users_deleted},
    }
    return res


async def put_entity_relationships_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutEntityRelationshipsId,
):
    id: str = raw_data.id
    universe_id: Union[int, float] = raw_data.universe_id
    entity_a_id: Union[int, float] = raw_data.entity_a_id
    entity_b_id: Union[int, float] = raw_data.entity_b_id
    relationship_type: str = raw_data.relationship_type
    strength: float = raw_data.strength
    started_tick: Union[int, float] = raw_data.started_tick
    ended_tick: Union[int, float] = raw_data.ended_tick
    data: str = raw_data.data
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.EntityRelationships)
    query = query.filter(and_(models.EntityRelationships.id == id))
    entity_relationships_edited_record = query.first()

    if entity_relationships_edited_record:
        for key, value in {
            "id": id,
            "data": data,
            "strength": strength,
            "ended_tick": ended_tick,
            "entity_a_id": entity_a_id,
            "entity_b_id": entity_b_id,
            "universe_id": universe_id,
            "started_tick": started_tick,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "relationship_type": relationship_type,
        }.items():
            setattr(entity_relationships_edited_record, key, value)

        db.commit()

        db.refresh(entity_relationships_edited_record)

        entity_relationships_edited_record = (
            entity_relationships_edited_record.to_dict()
            if hasattr(entity_relationships_edited_record, "to_dict")
            else vars(entity_relationships_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "entity_relationships_edited_record": entity_relationships_edited_record
        },
    }
    return res


async def delete_entity_relationships_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.EntityRelationships)
    query = query.filter(and_(models.EntityRelationships.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        entity_relationships_deleted = record_to_delete.to_dict()
    else:
        entity_relationships_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"entity_relationships_deleted": entity_relationships_deleted},
    }
    return res


async def get_simulation_entities_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SimulationEntities)
    query = query.filter(and_(models.SimulationEntities.id == id))

    simulation_entities_one = query.first()

    simulation_entities_one = (
        (
            simulation_entities_one.to_dict()
            if hasattr(simulation_entities_one, "to_dict")
            else vars(simulation_entities_one)
        )
        if simulation_entities_one
        else simulation_entities_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"simulation_entities_one": simulation_entities_one},
    }
    return res


async def post_simulation_entities(
    request: Request,
    db: Session,
    raw_data: schemas.PostSimulationEntities,
):
    universe_id: Union[int, float] = raw_data.universe_id
    entity_type: str = raw_data.entity_type
    name: str = raw_data.name
    status: str = raw_data.status
    data: str = raw_data.data
    parent_entity_id: Union[int, float] = raw_data.parent_entity_id
    born_tick: Union[int, float] = raw_data.born_tick
    died_tick: Union[int, float] = raw_data.died_tick
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "data": data,
        "name": name,
        "status": status,
        "born_tick": born_tick,
        "died_tick": died_tick,
        "entity_type": entity_type,
        "universe_id": universe_id,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "parent_entity_id": parent_entity_id,
    }
    new_simulation_entities = models.SimulationEntities(**record_to_be_added)
    db.add(new_simulation_entities)
    db.commit()
    db.refresh(new_simulation_entities)
    simulation_entities_inserted_record = new_simulation_entities.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "simulation_entities_inserted_record": simulation_entities_inserted_record
        },
    }
    return res


async def put_simulation_entities_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSimulationEntitiesId,
):
    id: str = raw_data.id
    universe_id: Union[int, float] = raw_data.universe_id
    entity_type: str = raw_data.entity_type
    name: str = raw_data.name
    status: str = raw_data.status
    data: str = raw_data.data
    parent_entity_id: Union[int, float] = raw_data.parent_entity_id
    born_tick: Union[int, float] = raw_data.born_tick
    died_tick: Union[int, float] = raw_data.died_tick
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.SimulationEntities)
    query = query.filter(and_(models.SimulationEntities.id == id))
    simulation_entities_edited_record = query.first()

    if simulation_entities_edited_record:
        for key, value in {
            "id": id,
            "data": data,
            "name": name,
            "status": status,
            "born_tick": born_tick,
            "died_tick": died_tick,
            "entity_type": entity_type,
            "universe_id": universe_id,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "parent_entity_id": parent_entity_id,
        }.items():
            setattr(simulation_entities_edited_record, key, value)

        db.commit()

        db.refresh(simulation_entities_edited_record)

        simulation_entities_edited_record = (
            simulation_entities_edited_record.to_dict()
            if hasattr(simulation_entities_edited_record, "to_dict")
            else vars(simulation_entities_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "simulation_entities_edited_record": simulation_entities_edited_record
        },
    }
    return res


async def delete_simulation_entities_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SimulationEntities)
    query = query.filter(and_(models.SimulationEntities.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        simulation_entities_deleted = record_to_delete.to_dict()
    else:
        simulation_entities_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"simulation_entities_deleted": simulation_entities_deleted},
    }
    return res


async def get_god_interventions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GodInterventions)
    query = query.filter(and_(models.GodInterventions.id == id))

    god_interventions_one = query.first()

    god_interventions_one = (
        (
            god_interventions_one.to_dict()
            if hasattr(god_interventions_one, "to_dict")
            else vars(god_interventions_one)
        )
        if god_interventions_one
        else god_interventions_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"god_interventions_one": god_interventions_one},
    }
    return res


async def post_god_interventions(
    request: Request,
    db: Session,
    raw_data: schemas.PostGodInterventions,
):
    universe_id: Union[int, float] = raw_data.universe_id
    user_id: Union[int, float] = raw_data.user_id
    action_type: str = raw_data.action_type
    target_entity_id: Union[int, float] = raw_data.target_entity_id
    tick: Union[int, float] = raw_data.tick
    divine_energy_cost: Union[int, float] = raw_data.divine_energy_cost
    parameters: str = raw_data.parameters
    consequences: str = raw_data.consequences
    triggered_event_id: Union[int, float] = raw_data.triggered_event_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "tick": tick,
        "user_id": user_id,
        "parameters": parameters,
        "action_type": action_type,
        "universe_id": universe_id,
        "consequences": consequences,
        "created_at_dt": created_at_dt,
        "target_entity_id": target_entity_id,
        "divine_energy_cost": divine_energy_cost,
        "triggered_event_id": triggered_event_id,
    }
    new_god_interventions = models.GodInterventions(**record_to_be_added)
    db.add(new_god_interventions)
    db.commit()
    db.refresh(new_god_interventions)
    god_interventions_inserted_record = new_god_interventions.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "god_interventions_inserted_record": god_interventions_inserted_record
        },
    }
    return res


async def put_god_interventions_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutGodInterventionsId,
):
    id: str = raw_data.id
    universe_id: Union[int, float] = raw_data.universe_id
    user_id: Union[int, float] = raw_data.user_id
    action_type: str = raw_data.action_type
    target_entity_id: Union[int, float] = raw_data.target_entity_id
    tick: Union[int, float] = raw_data.tick
    divine_energy_cost: Union[int, float] = raw_data.divine_energy_cost
    parameters: str = raw_data.parameters
    consequences: str = raw_data.consequences
    triggered_event_id: Union[int, float] = raw_data.triggered_event_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.GodInterventions)
    query = query.filter(and_(models.GodInterventions.id == id))
    god_interventions_edited_record = query.first()

    if god_interventions_edited_record:
        for key, value in {
            "id": id,
            "tick": tick,
            "user_id": user_id,
            "parameters": parameters,
            "action_type": action_type,
            "universe_id": universe_id,
            "consequences": consequences,
            "created_at_dt": created_at_dt,
            "target_entity_id": target_entity_id,
            "divine_energy_cost": divine_energy_cost,
            "triggered_event_id": triggered_event_id,
        }.items():
            setattr(god_interventions_edited_record, key, value)

        db.commit()

        db.refresh(god_interventions_edited_record)

        god_interventions_edited_record = (
            god_interventions_edited_record.to_dict()
            if hasattr(god_interventions_edited_record, "to_dict")
            else vars(god_interventions_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"god_interventions_edited_record": god_interventions_edited_record},
    }
    return res


async def delete_god_interventions_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.GodInterventions)
    query = query.filter(and_(models.GodInterventions.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        god_interventions_deleted = record_to_delete.to_dict()
    else:
        god_interventions_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"god_interventions_deleted": god_interventions_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_login(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserLogin,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    oneRecord = query.first()

    oneRecord = (
        (oneRecord.to_dict() if hasattr(oneRecord, "to_dict") else vars(oneRecord))
        if oneRecord
        else oneRecord
    )

    if oneRecord:
        from passlib.hash import md5_crypt

        password_hash_mayson = oneRecord["password"]
        password_valid = md5_crypt.verify(password, password_hash_mayson)
        if password_valid:
            validated_password = True
        else:
            validated_password = False
    else:
        validated_password = False

    login_status: str = "Login initiated"

    if validated_password:

        login_status = "Login success"

    else:

        raise HTTPException(status_code=401, detail="Bad credentials.")

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    user_record = query.first()

    user_record = (
        (
            user_record.to_dict()
            if hasattr(user_record, "to_dict")
            else vars(user_record)
        )
        if user_record
        else user_record
    )

    import jwt
    from datetime import timezone

    secret_key = """twTSZtMeuoW5onTPeBfjGrjJyp7LbGTIfvkoCq8L2g0="""
    bs_jwt_payload = {
        "exp": int(datetime.now(timezone.utc).timestamp() + 86400),
        "data": user_record,
    }

    generated_jwt = jwt.encode(bs_jwt_payload, secret_key, algorithm="HS256")

    login_status = "Login successful"

    res = {
        "status": 200,
        "message": "Login successful",
        "data": {"jwt": generated_jwt, "login_status": login_status},
    }
    return res


async def get_simulation_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SimulationEvents)
    query = query.filter(and_(models.SimulationEvents.id == id))

    simulation_events_one = query.first()

    simulation_events_one = (
        (
            simulation_events_one.to_dict()
            if hasattr(simulation_events_one, "to_dict")
            else vars(simulation_events_one)
        )
        if simulation_events_one
        else simulation_events_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"simulation_events_one": simulation_events_one},
    }
    return res


async def post_simulation_events(
    request: Request,
    db: Session,
    raw_data: schemas.PostSimulationEvents,
):
    universe_id: Union[int, float] = raw_data.universe_id
    tick: Union[int, float] = raw_data.tick
    event_type: str = raw_data.event_type
    title: str = raw_data.title
    description: str = raw_data.description
    severity: str = raw_data.severity
    entity_ids: str = raw_data.entity_ids
    god_action_data: str = raw_data.god_action_data
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "tick": tick,
        "title": title,
        "severity": severity,
        "entity_ids": entity_ids,
        "event_type": event_type,
        "description": description,
        "universe_id": universe_id,
        "created_at_dt": created_at_dt,
        "god_action_data": god_action_data,
    }
    new_simulation_events = models.SimulationEvents(**record_to_be_added)
    db.add(new_simulation_events)
    db.commit()
    db.refresh(new_simulation_events)
    simulation_events_inserted_record = new_simulation_events.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "simulation_events_inserted_record": simulation_events_inserted_record
        },
    }
    return res


async def put_simulation_events_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutSimulationEventsId,
):
    id: str = raw_data.id
    universe_id: Union[int, float] = raw_data.universe_id
    tick: Union[int, float] = raw_data.tick
    event_type: str = raw_data.event_type
    title: str = raw_data.title
    description: str = raw_data.description
    severity: str = raw_data.severity
    entity_ids: str = raw_data.entity_ids
    god_action_data: str = raw_data.god_action_data
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.SimulationEvents)
    query = query.filter(and_(models.SimulationEvents.id == id))
    simulation_events_edited_record = query.first()

    if simulation_events_edited_record:
        for key, value in {
            "id": id,
            "tick": tick,
            "title": title,
            "severity": severity,
            "entity_ids": entity_ids,
            "event_type": event_type,
            "description": description,
            "universe_id": universe_id,
            "created_at_dt": created_at_dt,
            "god_action_data": god_action_data,
        }.items():
            setattr(simulation_events_edited_record, key, value)

        db.commit()

        db.refresh(simulation_events_edited_record)

        simulation_events_edited_record = (
            simulation_events_edited_record.to_dict()
            if hasattr(simulation_events_edited_record, "to_dict")
            else vars(simulation_events_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"simulation_events_edited_record": simulation_events_edited_record},
    }
    return res


async def delete_simulation_events_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.SimulationEvents)
    query = query.filter(and_(models.SimulationEvents.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        simulation_events_deleted = record_to_delete.to_dict()
    else:
        simulation_events_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"simulation_events_deleted": simulation_events_deleted},
    }
    return res


async def put_physics_law_presets_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutPhysicsLawPresetsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    description: str = raw_data.description
    gravity: float = raw_data.gravity
    mutation_rate: float = raw_data.mutation_rate
    resource_abundance: float = raw_data.resource_abundance
    disaster_frequency: float = raw_data.disaster_frequency
    tech_speed: float = raw_data.tech_speed
    faith_rate: float = raw_data.faith_rate
    sim_awareness_threshold: float = raw_data.sim_awareness_threshold
    is_system_preset: Union[int, float] = raw_data.is_system_preset
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.PhysicsLawPresets)
    query = query.filter(and_(models.PhysicsLawPresets.id == id))
    physics_law_presets_edited_record = query.first()

    if physics_law_presets_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "gravity": gravity,
            "user_id": user_id,
            "faith_rate": faith_rate,
            "tech_speed": tech_speed,
            "description": description,
            "created_at_dt": created_at_dt,
            "mutation_rate": mutation_rate,
            "is_system_preset": is_system_preset,
            "disaster_frequency": disaster_frequency,
            "resource_abundance": resource_abundance,
            "sim_awareness_threshold": sim_awareness_threshold,
        }.items():
            setattr(physics_law_presets_edited_record, key, value)

        db.commit()

        db.refresh(physics_law_presets_edited_record)

        physics_law_presets_edited_record = (
            physics_law_presets_edited_record.to_dict()
            if hasattr(physics_law_presets_edited_record, "to_dict")
            else vars(physics_law_presets_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "physics_law_presets_edited_record": physics_law_presets_edited_record
        },
    }
    return res


async def delete_physics_law_presets_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.PhysicsLawPresets)
    query = query.filter(and_(models.PhysicsLawPresets.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        physics_law_presets_deleted = record_to_delete.to_dict()
    else:
        physics_law_presets_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"physics_law_presets_deleted": physics_law_presets_deleted},
    }
    return res


async def get_universe_branches_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UniverseBranches)
    query = query.filter(and_(models.UniverseBranches.id == id))

    universe_branches_one = query.first()

    universe_branches_one = (
        (
            universe_branches_one.to_dict()
            if hasattr(universe_branches_one, "to_dict")
            else vars(universe_branches_one)
        )
        if universe_branches_one
        else universe_branches_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"universe_branches_one": universe_branches_one},
    }
    return res


async def post_universe_branches(
    request: Request,
    db: Session,
    raw_data: schemas.PostUniverseBranches,
):
    parent_universe_id: Union[int, float] = raw_data.parent_universe_id
    child_universe_id: Union[int, float] = raw_data.child_universe_id
    branch_snapshot_id: Union[int, float] = raw_data.branch_snapshot_id
    branch_tick: Union[int, float] = raw_data.branch_tick
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "branch_tick": branch_tick,
        "created_at_dt": created_at_dt,
        "child_universe_id": child_universe_id,
        "branch_snapshot_id": branch_snapshot_id,
        "parent_universe_id": parent_universe_id,
    }
    new_universe_branches = models.UniverseBranches(**record_to_be_added)
    db.add(new_universe_branches)
    db.commit()
    db.refresh(new_universe_branches)
    universe_branches_inserted_record = new_universe_branches.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {
            "universe_branches_inserted_record": universe_branches_inserted_record
        },
    }
    return res


async def put_universe_branches_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutUniverseBranchesId,
):
    id: str = raw_data.id
    parent_universe_id: Union[int, float] = raw_data.parent_universe_id
    child_universe_id: Union[int, float] = raw_data.child_universe_id
    branch_snapshot_id: Union[int, float] = raw_data.branch_snapshot_id
    branch_tick: Union[int, float] = raw_data.branch_tick
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.UniverseBranches)
    query = query.filter(and_(models.UniverseBranches.id == id))
    universe_branches_edited_record = query.first()

    if universe_branches_edited_record:
        for key, value in {
            "id": id,
            "branch_tick": branch_tick,
            "created_at_dt": created_at_dt,
            "child_universe_id": child_universe_id,
            "branch_snapshot_id": branch_snapshot_id,
            "parent_universe_id": parent_universe_id,
        }.items():
            setattr(universe_branches_edited_record, key, value)

        db.commit()

        db.refresh(universe_branches_edited_record)

        universe_branches_edited_record = (
            universe_branches_edited_record.to_dict()
            if hasattr(universe_branches_edited_record, "to_dict")
            else vars(universe_branches_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"universe_branches_edited_record": universe_branches_edited_record},
    }
    return res


async def delete_universe_branches_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.UniverseBranches)
    query = query.filter(and_(models.UniverseBranches.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        universe_branches_deleted = record_to_delete.to_dict()
    else:
        universe_branches_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"universe_branches_deleted": universe_branches_deleted},
    }
    return res


async def post_platform_auth_package_mayson_auth_user_register(
    request: Request,
    db: Session,
    raw_data: schemas.PostPlatformAuthPackageMaysonAuthUserRegister,
):
    email: str = raw_data.email
    password: str = raw_data.password

    query = db.query(models.Users)
    query = query.filter(and_(models.Users.email == email))

    existing_record = query.first()

    existing_record = (
        (
            existing_record.to_dict()
            if hasattr(existing_record, "to_dict")
            else vars(existing_record)
        )
        if existing_record
        else existing_record
    )

    if existing_record:

        raise HTTPException(status_code=400, detail="User already exists.")
    else:
        pass

    from passlib.hash import md5_crypt

    encrypt_pass = md5_crypt.hash(password)

    record_to_be_added = {"email": email, "password": encrypt_pass}
    new_users = models.Users(**record_to_be_added)
    db.add(new_users)
    db.commit()
    db.refresh(new_users)
    post_user_record = new_users.to_dict()

    res = {"status": 200, "message": "User registered successfully", "data": {}}
    return res
