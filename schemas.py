from pydantic import BaseModel,Field,field_validator

import datetime

import uuid

from typing import Any, Dict, List,Optional,Tuple,Union

import re

class DiaryEntries(BaseModel):
    user_id: int
    food_item_id: int
    log_date_dt: Any
    meal_slot: Optional[str]=None
    servings: float
    total_calories: Optional[Union[int, float]]=None
    total_protein_g: Optional[float]=None
    total_carbs_g: Optional[float]=None
    total_fat_g: Optional[float]=None
    created_at_dt: Optional[Any]=None


class ReadDiaryEntries(BaseModel):
    user_id: int
    food_item_id: int
    log_date_dt: Any
    meal_slot: Optional[str]=None
    servings: float
    total_calories: Optional[Union[int, float]]=None
    total_protein_g: Optional[float]=None
    total_carbs_g: Optional[float]=None
    total_fat_g: Optional[float]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class FoodItems(BaseModel):
    name: str
    brand: Optional[str]=None
    serving_size_g: Optional[Union[int, float]]=None
    calories_per_serving: int
    protein_g: Optional[float]=None
    carbs_g: Optional[float]=None
    fat_g: Optional[float]=None
    fiber_g: Optional[float]=None
    is_custom: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None


class ReadFoodItems(BaseModel):
    name: str
    brand: Optional[str]=None
    serving_size_g: Optional[Union[int, float]]=None
    calories_per_serving: int
    protein_g: Optional[float]=None
    carbs_g: Optional[float]=None
    fat_g: Optional[float]=None
    fiber_g: Optional[float]=None
    is_custom: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True


class Profiles(BaseModel):
    user_id: int
    name: Optional[str]=None
    age: Optional[Union[int, float]]=None
    gender: Optional[str]=None
    height_cm: Optional[Union[int, float]]=None
    current_weight_kg: Optional[float]=None
    goal_weight_kg: Optional[float]=None
    activity_level: Optional[str]=None
    goal_type: Optional[str]=None
    daily_calorie_target: Optional[Union[int, float]]=None
    protein_target_g: Optional[Union[int, float]]=None
    carb_target_g: Optional[Union[int, float]]=None
    fat_target_g: Optional[Union[int, float]]=None
    created_at_dt: Optional[Any]=None
    updated_at_dt: Optional[Any]=None


class ReadProfiles(BaseModel):
    user_id: int
    name: Optional[str]=None
    age: Optional[Union[int, float]]=None
    gender: Optional[str]=None
    height_cm: Optional[Union[int, float]]=None
    current_weight_kg: Optional[float]=None
    goal_weight_kg: Optional[float]=None
    activity_level: Optional[str]=None
    goal_type: Optional[str]=None
    daily_calorie_target: Optional[Union[int, float]]=None
    protein_target_g: Optional[Union[int, float]]=None
    carb_target_g: Optional[Union[int, float]]=None
    fat_target_g: Optional[Union[int, float]]=None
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


class WeightLogs(BaseModel):
    user_id: int
    weight_kg: float
    logged_date_dt: Any
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None


class ReadWeightLogs(BaseModel):
    user_id: int
    weight_kg: float
    logged_date_dt: Any
    notes: Optional[str]=None
    created_at_dt: Optional[Any]=None
    class Config:
        from_attributes = True




class PostFoodItems(BaseModel):
    name: str = Field(..., max_length=255)
    brand: Optional[str]=None
    serving_size_g: Optional[Union[int, float]]=None
    calories_per_serving: Union[int, float] = Field(...)
    protein_g: Optional[Any]=None
    carbs_g: Optional[Any]=None
    fat_g: Optional[Any]=None
    fiber_g: Optional[Any]=None
    is_custom: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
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



class PostProfiles(BaseModel):
    user_id: Union[int, float] = Field(...)
    name: Optional[str]=None
    age: Optional[Union[int, float]]=None
    gender: Optional[str]=None
    height_cm: Optional[Union[int, float]]=None
    current_weight_kg: Optional[Any]=None
    goal_weight_kg: Optional[Any]=None
    activity_level: Optional[str]=None
    goal_type: Optional[str]=None
    daily_calorie_target: Optional[Union[int, float]]=None
    protein_target_g: Optional[Union[int, float]]=None
    carb_target_g: Optional[Union[int, float]]=None
    fat_target_g: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostDiaryEntries(BaseModel):
    user_id: Union[int, float] = Field(...)
    food_item_id: Union[int, float] = Field(...)
    log_date_dt: str = Field(..., max_length=100)
    meal_slot: Optional[str]=None
    servings: Any = Field(...)
    total_calories: Optional[Union[int, float]]=None
    total_protein_g: Optional[Any]=None
    total_carbs_g: Optional[Any]=None
    total_fat_g: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutDiaryEntriesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    food_item_id: Union[int, float] = Field(...)
    log_date_dt: str = Field(..., max_length=100)
    meal_slot: Optional[str]=None
    servings: Any = Field(...)
    total_calories: Optional[Union[int, float]]=None
    total_protein_g: Optional[Any]=None
    total_carbs_g: Optional[Any]=None
    total_fat_g: Optional[Any]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutProfilesId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    name: Optional[str]=None
    age: Optional[Union[int, float]]=None
    gender: Optional[str]=None
    height_cm: Optional[Union[int, float]]=None
    current_weight_kg: Optional[Any]=None
    goal_weight_kg: Optional[Any]=None
    activity_level: Optional[str]=None
    goal_type: Optional[str]=None
    daily_calorie_target: Optional[Union[int, float]]=None
    protein_target_g: Optional[Union[int, float]]=None
    carb_target_g: Optional[Union[int, float]]=None
    fat_target_g: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None
    updated_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutFoodItemsId(BaseModel):
    id: str = Field(..., max_length=100)
    name: str = Field(..., max_length=255)
    brand: Optional[str]=None
    serving_size_g: Optional[Union[int, float]]=None
    calories_per_serving: Union[int, float] = Field(...)
    protein_g: Optional[Any]=None
    carbs_g: Optional[Any]=None
    fat_g: Optional[Any]=None
    fiber_g: Optional[Any]=None
    is_custom: Optional[Union[int, float]]=None
    created_by_user_id: Optional[Union[int, float]]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostWeightLogs(BaseModel):
    user_id: Union[int, float] = Field(...)
    weight_kg: Any = Field(...)
    logged_date_dt: str = Field(..., max_length=100)
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PutWeightLogsId(BaseModel):
    id: str = Field(..., max_length=100)
    user_id: Union[int, float] = Field(...)
    weight_kg: Any = Field(...)
    logged_date_dt: str = Field(..., max_length=100)
    notes: Optional[str]=None
    created_at_dt: Optional[str]=None

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserLogin(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



class PostPlatformAuthPackageMaysonAuthUserRegister(BaseModel):
    email: str = Field(..., max_length=100)
    password: str = Field(..., max_length=100)

    class Config:
        from_attributes = True



# Query Parameter Validation Schemas

class GetDiaryEntriesIdQueryParams(BaseModel):
    """Query parameter validation for get_diary_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetFoodItemsIdQueryParams(BaseModel):
    """Query parameter validation for get_food_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetProfilesIdQueryParams(BaseModel):
    """Query parameter validation for get_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetUsersIdQueryParams(BaseModel):
    """Query parameter validation for get_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteDiaryEntriesIdQueryParams(BaseModel):
    """Query parameter validation for delete_diary_entries_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteProfilesIdQueryParams(BaseModel):
    """Query parameter validation for delete_profiles_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteFoodItemsIdQueryParams(BaseModel):
    """Query parameter validation for delete_food_items_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteUsersIdQueryParams(BaseModel):
    """Query parameter validation for delete_users_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class GetWeightLogsIdQueryParams(BaseModel):
    """Query parameter validation for get_weight_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True


class DeleteWeightLogsIdQueryParams(BaseModel):
    """Query parameter validation for delete_weight_logs_id"""
    id: int = Field(..., ge=1, description="Id")

    class Config:
        populate_by_name = True
