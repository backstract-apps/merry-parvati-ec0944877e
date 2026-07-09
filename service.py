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
    if isinstance(date_string, datetime):
        return date_string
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


async def get_profiles(
    request: Request,
    db: Session,
):

    query = db.query(models.Profiles)

    profiles_all = query.all()
    profiles_all = (
        [new_data.to_dict() for new_data in profiles_all]
        if profiles_all
        else profiles_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_all": profiles_all},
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


async def get_diary_entries(
    request: Request,
    db: Session,
):

    query = db.query(models.DiaryEntries)

    diary_entries_all = query.all()
    diary_entries_all = (
        [new_data.to_dict() for new_data in diary_entries_all]
        if diary_entries_all
        else diary_entries_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"diary_entries_all": diary_entries_all},
    }
    return res


async def get_diary_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DiaryEntries)
    query = query.filter(and_(models.DiaryEntries.id == id))

    diary_entries_one = query.first()

    diary_entries_one = (
        (
            diary_entries_one.to_dict()
            if hasattr(diary_entries_one, "to_dict")
            else vars(diary_entries_one)
        )
        if diary_entries_one
        else diary_entries_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"diary_entries_one": diary_entries_one},
    }
    return res


async def get_food_items(
    request: Request,
    db: Session,
):

    query = db.query(models.FoodItems)

    food_items_all = query.all()
    food_items_all = (
        [new_data.to_dict() for new_data in food_items_all]
        if food_items_all
        else food_items_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"food_items_all": food_items_all},
    }
    return res


async def get_food_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FoodItems)
    query = query.filter(and_(models.FoodItems.id == id))

    food_items_one = query.first()

    food_items_one = (
        (
            food_items_one.to_dict()
            if hasattr(food_items_one, "to_dict")
            else vars(food_items_one)
        )
        if food_items_one
        else food_items_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"food_items_one": food_items_one},
    }
    return res


async def post_food_items(
    request: Request,
    db: Session,
    raw_data: schemas.PostFoodItems,
):
    name: str = raw_data.name
    brand: str = raw_data.brand
    serving_size_g: Union[int, float] = raw_data.serving_size_g
    calories_per_serving: Union[int, float] = raw_data.calories_per_serving
    protein_g: float = raw_data.protein_g
    carbs_g: float = raw_data.carbs_g
    fat_g: float = raw_data.fat_g
    fiber_g: float = raw_data.fiber_g
    is_custom: Union[int, float] = raw_data.is_custom
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "name": name,
        "brand": brand,
        "fat_g": fat_g,
        "carbs_g": carbs_g,
        "fiber_g": fiber_g,
        "is_custom": is_custom,
        "protein_g": protein_g,
        "created_at_dt": created_at_dt,
        "serving_size_g": serving_size_g,
        "created_by_user_id": created_by_user_id,
        "calories_per_serving": calories_per_serving,
    }
    new_food_items = models.FoodItems(**record_to_be_added)
    db.add(new_food_items)
    db.commit()
    db.refresh(new_food_items)
    food_items_inserted_record = new_food_items.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"food_items_inserted_record": food_items_inserted_record},
    }
    return res


async def get_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    profiles_one = query.first()

    profiles_one = (
        (
            profiles_one.to_dict()
            if hasattr(profiles_one, "to_dict")
            else vars(profiles_one)
        )
        if profiles_one
        else profiles_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_one": profiles_one},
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


async def post_profiles(
    request: Request,
    db: Session,
    raw_data: schemas.PostProfiles,
):
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    age: Union[int, float] = raw_data.age
    gender: str = raw_data.gender
    height_cm: Union[int, float] = raw_data.height_cm
    current_weight_kg: float = raw_data.current_weight_kg
    goal_weight_kg: float = raw_data.goal_weight_kg
    activity_level: str = raw_data.activity_level
    goal_type: str = raw_data.goal_type
    daily_calorie_target: Union[int, float] = raw_data.daily_calorie_target
    protein_target_g: Union[int, float] = raw_data.protein_target_g
    carb_target_g: Union[int, float] = raw_data.carb_target_g
    fat_target_g: Union[int, float] = raw_data.fat_target_g
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    record_to_be_added = {
        "age": age,
        "name": name,
        "gender": gender,
        "user_id": user_id,
        "goal_type": goal_type,
        "height_cm": height_cm,
        "fat_target_g": fat_target_g,
        "carb_target_g": carb_target_g,
        "created_at_dt": created_at_dt,
        "updated_at_dt": updated_at_dt,
        "activity_level": activity_level,
        "goal_weight_kg": goal_weight_kg,
        "protein_target_g": protein_target_g,
        "current_weight_kg": current_weight_kg,
        "daily_calorie_target": daily_calorie_target,
    }
    new_profiles = models.Profiles(**record_to_be_added)
    db.add(new_profiles)
    db.commit()
    db.refresh(new_profiles)
    profiles_inserted_record = new_profiles.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_inserted_record": profiles_inserted_record},
    }
    return res


async def post_diary_entries(
    request: Request,
    db: Session,
    raw_data: schemas.PostDiaryEntries,
):
    user_id: Union[int, float] = raw_data.user_id
    food_item_id: Union[int, float] = raw_data.food_item_id
    log_date_dt: str = convert_to_datetime(raw_data.log_date_dt)
    meal_slot: str = raw_data.meal_slot
    servings: float = raw_data.servings
    total_calories: Union[int, float] = raw_data.total_calories
    total_protein_g: float = raw_data.total_protein_g
    total_carbs_g: float = raw_data.total_carbs_g
    total_fat_g: float = raw_data.total_fat_g
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "user_id": user_id,
        "servings": servings,
        "meal_slot": meal_slot,
        "log_date_dt": log_date_dt,
        "total_fat_g": total_fat_g,
        "food_item_id": food_item_id,
        "created_at_dt": created_at_dt,
        "total_carbs_g": total_carbs_g,
        "total_calories": total_calories,
        "total_protein_g": total_protein_g,
    }
    new_diary_entries = models.DiaryEntries(**record_to_be_added)
    db.add(new_diary_entries)
    db.commit()
    db.refresh(new_diary_entries)
    diary_entries_inserted_record = new_diary_entries.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"diary_entries_inserted_record": diary_entries_inserted_record},
    }
    return res


async def put_diary_entries_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutDiaryEntriesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    food_item_id: Union[int, float] = raw_data.food_item_id
    log_date_dt: str = convert_to_datetime(raw_data.log_date_dt)
    meal_slot: str = raw_data.meal_slot
    servings: float = raw_data.servings
    total_calories: Union[int, float] = raw_data.total_calories
    total_protein_g: float = raw_data.total_protein_g
    total_carbs_g: float = raw_data.total_carbs_g
    total_fat_g: float = raw_data.total_fat_g
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.DiaryEntries)
    query = query.filter(and_(models.DiaryEntries.id == id))
    diary_entries_edited_record = query.first()

    if diary_entries_edited_record:
        for key, value in {
            "id": id,
            "user_id": user_id,
            "servings": servings,
            "meal_slot": meal_slot,
            "log_date_dt": log_date_dt,
            "total_fat_g": total_fat_g,
            "food_item_id": food_item_id,
            "created_at_dt": created_at_dt,
            "total_carbs_g": total_carbs_g,
            "total_calories": total_calories,
            "total_protein_g": total_protein_g,
        }.items():
            setattr(diary_entries_edited_record, key, value)

        db.commit()

        db.refresh(diary_entries_edited_record)

        diary_entries_edited_record = (
            diary_entries_edited_record.to_dict()
            if hasattr(diary_entries_edited_record, "to_dict")
            else vars(diary_entries_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"diary_entries_edited_record": diary_entries_edited_record},
    }
    return res


async def delete_diary_entries_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.DiaryEntries)
    query = query.filter(and_(models.DiaryEntries.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        diary_entries_deleted = record_to_delete.to_dict()
    else:
        diary_entries_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"diary_entries_deleted": diary_entries_deleted},
    }
    return res


async def put_profiles_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutProfilesId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    name: str = raw_data.name
    age: Union[int, float] = raw_data.age
    gender: str = raw_data.gender
    height_cm: Union[int, float] = raw_data.height_cm
    current_weight_kg: float = raw_data.current_weight_kg
    goal_weight_kg: float = raw_data.goal_weight_kg
    activity_level: str = raw_data.activity_level
    goal_type: str = raw_data.goal_type
    daily_calorie_target: Union[int, float] = raw_data.daily_calorie_target
    protein_target_g: Union[int, float] = raw_data.protein_target_g
    carb_target_g: Union[int, float] = raw_data.carb_target_g
    fat_target_g: Union[int, float] = raw_data.fat_target_g
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)
    updated_at_dt: str = convert_to_datetime(raw_data.updated_at_dt)

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))
    profiles_edited_record = query.first()

    if profiles_edited_record:
        for key, value in {
            "id": id,
            "age": age,
            "name": name,
            "gender": gender,
            "user_id": user_id,
            "goal_type": goal_type,
            "height_cm": height_cm,
            "fat_target_g": fat_target_g,
            "carb_target_g": carb_target_g,
            "created_at_dt": created_at_dt,
            "updated_at_dt": updated_at_dt,
            "activity_level": activity_level,
            "goal_weight_kg": goal_weight_kg,
            "protein_target_g": protein_target_g,
            "current_weight_kg": current_weight_kg,
            "daily_calorie_target": daily_calorie_target,
        }.items():
            setattr(profiles_edited_record, key, value)

        db.commit()

        db.refresh(profiles_edited_record)

        profiles_edited_record = (
            profiles_edited_record.to_dict()
            if hasattr(profiles_edited_record, "to_dict")
            else vars(profiles_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_edited_record": profiles_edited_record},
    }
    return res


async def delete_profiles_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.Profiles)
    query = query.filter(and_(models.Profiles.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        profiles_deleted = record_to_delete.to_dict()
    else:
        profiles_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"profiles_deleted": profiles_deleted},
    }
    return res


async def put_food_items_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutFoodItemsId,
):
    id: str = raw_data.id
    name: str = raw_data.name
    brand: str = raw_data.brand
    serving_size_g: Union[int, float] = raw_data.serving_size_g
    calories_per_serving: Union[int, float] = raw_data.calories_per_serving
    protein_g: float = raw_data.protein_g
    carbs_g: float = raw_data.carbs_g
    fat_g: float = raw_data.fat_g
    fiber_g: float = raw_data.fiber_g
    is_custom: Union[int, float] = raw_data.is_custom
    created_by_user_id: Union[int, float] = raw_data.created_by_user_id
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.FoodItems)
    query = query.filter(and_(models.FoodItems.id == id))
    food_items_edited_record = query.first()

    if food_items_edited_record:
        for key, value in {
            "id": id,
            "name": name,
            "brand": brand,
            "fat_g": fat_g,
            "carbs_g": carbs_g,
            "fiber_g": fiber_g,
            "is_custom": is_custom,
            "protein_g": protein_g,
            "created_at_dt": created_at_dt,
            "serving_size_g": serving_size_g,
            "created_by_user_id": created_by_user_id,
            "calories_per_serving": calories_per_serving,
        }.items():
            setattr(food_items_edited_record, key, value)

        db.commit()

        db.refresh(food_items_edited_record)

        food_items_edited_record = (
            food_items_edited_record.to_dict()
            if hasattr(food_items_edited_record, "to_dict")
            else vars(food_items_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"food_items_edited_record": food_items_edited_record},
    }
    return res


async def delete_food_items_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.FoodItems)
    query = query.filter(and_(models.FoodItems.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        food_items_deleted = record_to_delete.to_dict()
    else:
        food_items_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"food_items_deleted": food_items_deleted},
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
                    "Authorization": "Bearer v4.public.eyJlbWFpbF9pZCI6ICJhcHVydmEuc21yaXRpK2ZyZWVwbGFuQG1heXNvbi5kZXYiLCAidXNlcl9pZCI6ICIwODNkMjVlZTE4YTY0ODgwYjA3YWU4MTUzNDczZTk5ZSIsICJvcmdfaWQiOiAiTkEiLCAic3RhdGUiOiAic2lnbnVwIiwgInJvbGVfbmFtZSI6ICJOQSIsICJyb2xlX2lkIjogIk5BIiwgInBsYW5faWQiOiAiMTEyIiwgImFjY291bnRfdmVyaWZpZWQiOiAiMSIsICJhY2NvdW50X3N0YXR1cyI6ICIwIiwgInVzZXJfbmFtZSI6ICIwODNkMjVlZTE4YTY0ODgwYjA3YWU4MTUzNDczZTk5ZSIsICJzaWdudXBfcXVlc3Rpb24iOiAzLCAidG9rZW5fbGltaXQiOiBudWxsLCAidG9rZW5fdHlwZSI6ICJhY2Nlc3MiLCAiZXhwIjogMTc4NDE3NzgyNywgImV4cGlyeV90aW1lIjogMTc4NDE3NzgyN31FlsIZJTWczHaDoVyd3UY-6HfPzM6t141qt8UDpYhNIV4ohPB0JeUEketoZcPq281U12RoTjSXztmgU04HgOwJ",
                    "Content-Type": "application/json",
                }

                res = await client.get(
                    "https://cc1fbde45ead-in-south-01.mayson.dev/sigma/api/v1/sso/auth/google/login?collection_id=coll_b1f146e3bd5a408c899be2b3e1ae870f",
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

    secret_key = """73P4cnpcnkTjgzx1-kmpgxTu9Y4hzJJsMwQ7Q_QLNDQ="""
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


async def get_weight_logs(
    request: Request,
    db: Session,
):

    query = db.query(models.WeightLogs)

    weight_logs_all = query.all()
    weight_logs_all = (
        [new_data.to_dict() for new_data in weight_logs_all]
        if weight_logs_all
        else weight_logs_all
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weight_logs_all": weight_logs_all},
    }
    return res


async def get_weight_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WeightLogs)
    query = query.filter(and_(models.WeightLogs.id == id))

    weight_logs_one = query.first()

    weight_logs_one = (
        (
            weight_logs_one.to_dict()
            if hasattr(weight_logs_one, "to_dict")
            else vars(weight_logs_one)
        )
        if weight_logs_one
        else weight_logs_one
    )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weight_logs_one": weight_logs_one},
    }
    return res


async def post_weight_logs(
    request: Request,
    db: Session,
    raw_data: schemas.PostWeightLogs,
):
    user_id: Union[int, float] = raw_data.user_id
    weight_kg: float = raw_data.weight_kg
    logged_date_dt: str = convert_to_datetime(raw_data.logged_date_dt)
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    record_to_be_added = {
        "notes": notes,
        "user_id": user_id,
        "weight_kg": weight_kg,
        "created_at_dt": created_at_dt,
        "logged_date_dt": logged_date_dt,
    }
    new_weight_logs = models.WeightLogs(**record_to_be_added)
    db.add(new_weight_logs)
    db.commit()
    db.refresh(new_weight_logs)
    weight_logs_inserted_record = new_weight_logs.to_dict()

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weight_logs_inserted_record": weight_logs_inserted_record},
    }
    return res


async def put_weight_logs_id(
    request: Request,
    db: Session,
    raw_data: schemas.PutWeightLogsId,
):
    id: str = raw_data.id
    user_id: Union[int, float] = raw_data.user_id
    weight_kg: float = raw_data.weight_kg
    logged_date_dt: str = convert_to_datetime(raw_data.logged_date_dt)
    notes: str = raw_data.notes
    created_at_dt: str = convert_to_datetime(raw_data.created_at_dt)

    query = db.query(models.WeightLogs)
    query = query.filter(and_(models.WeightLogs.id == id))
    weight_logs_edited_record = query.first()

    if weight_logs_edited_record:
        for key, value in {
            "id": id,
            "notes": notes,
            "user_id": user_id,
            "weight_kg": weight_kg,
            "created_at_dt": created_at_dt,
            "logged_date_dt": logged_date_dt,
        }.items():
            setattr(weight_logs_edited_record, key, value)

        db.commit()

        db.refresh(weight_logs_edited_record)

        weight_logs_edited_record = (
            weight_logs_edited_record.to_dict()
            if hasattr(weight_logs_edited_record, "to_dict")
            else vars(weight_logs_edited_record)
        )

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weight_logs_edited_record": weight_logs_edited_record},
    }
    return res


async def delete_weight_logs_id(
    request: Request,
    db: Session,
    id: Union[int, float],
):

    query = db.query(models.WeightLogs)
    query = query.filter(and_(models.WeightLogs.id == id))

    record_to_delete = query.first()
    if record_to_delete:
        db.delete(record_to_delete)
        db.commit()
        weight_logs_deleted = record_to_delete.to_dict()
    else:
        weight_logs_deleted = record_to_delete

    res = {
        "status": 200,
        "message": "This is the default message.",
        "data": {"weight_logs_deleted": weight_logs_deleted},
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

    secret_key = """73P4cnpcnkTjgzx1-kmpgxTu9Y4hzJJsMwQ7Q_QLNDQ="""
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
            """73P4cnpcnkTjgzx1-kmpgxTu9Y4hzJJsMwQ7Q_QLNDQ=""",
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
