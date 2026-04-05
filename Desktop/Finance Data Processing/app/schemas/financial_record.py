from datetime import datetime
from enum import Enum
from typing import List, Optional

from pydantic import BaseModel, Field, field_validator


class RecordType(str, Enum):
    INCOME  = "income"
    EXPENSE = "expense"


class FinancialRecordBase(BaseModel):
    amount:      float = Field(..., gt=0)
    record_type: RecordType
    category:    str = Field(..., min_length=1, max_length=100)
    date:        datetime
    notes:       Optional[str] = Field(None, max_length=500)


class FinancialRecordCreate(FinancialRecordBase):
    pass


class FinancialRecordUpdate(BaseModel):
    amount:      Optional[float] = Field(None, gt=0)
    record_type: Optional[RecordType] = None
    category:    Optional[str] = Field(None, min_length=1, max_length=100)
    date:        Optional[datetime] = None
    notes:       Optional[str] = Field(None, max_length=500)


class FinancialRecordResponse(FinancialRecordBase):
    id:         int
    user_id:    int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class FinancialRecordListResponse(BaseModel):
    records:       List[FinancialRecordResponse]
    total_count:   int
    total_income:  float = 0.0
    total_expense: float = 0.0
    net_amount:    float = 0.0


class RecordFilterParams(BaseModel):
    record_type: Optional[RecordType] = None
    category:    Optional[str] = None
    start_date:  Optional[datetime] = None
    end_date:    Optional[datetime] = None
    min_amount:  Optional[float] = Field(None, ge=0)
    max_amount:  Optional[float] = Field(None, ge=0)

    @field_validator("end_date")
    @classmethod
    def end_after_start(cls, v, info):
        start = info.data.get("start_date")
        if start and v and start >= v:
            raise ValueError("end_date must be after start_date")
        return v

    @field_validator("max_amount")
    @classmethod
    def max_gte_min(cls, v, info):
        min_amount = info.data.get("min_amount")
        if min_amount is not None and v is not None and min_amount > v:
            raise ValueError("max_amount must be >= min_amount")
        return v


class CategorySummary(BaseModel):
    category:       str
    count:          int
    total_amount:   float
    average_amount: float


class RecordTypesSummary(BaseModel):
    record_type:  RecordType
    count:        int
    total_amount: float


class FinancialSummary(BaseModel):
    total_income:  float
    total_expense: float
    net_amount:    float
    total_records: int
    by_category:   List[CategorySummary]
    by_type:       List[RecordTypesSummary]