from datetime import datetime
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query, Request, status
from sqlalchemy.orm import Session

from app.database import get_db
from app.models.user import User
from app.schemas.financial_record import (
    CategorySummary,
    FinancialRecordCreate,
    FinancialRecordListResponse,
    FinancialRecordResponse,
    FinancialRecordUpdate,
    FinancialSummary,
    RecordTypesSummary,
)
from app.services.financial_record_service import FinancialRecordService
from app.core.authorization import get_current_user_from_request, has_user_permission
from app.core.rbac import Permission

router = APIRouter(prefix="/records", tags=["financial-records"])


def _require(user: User, permission: Permission):
    if not has_user_permission(user, permission):
        raise HTTPException(status.HTTP_403_FORBIDDEN, detail=f"Requires: {permission.value}")


def _get_record_or_404(db: Session, record_id: int, user_id: int):
    record = FinancialRecordService.get_record_by_id(db, record_id, user_id)
    if not record:
        raise HTTPException(status.HTTP_404_NOT_FOUND, detail=f"Record {record_id} not found or access denied")
    return record


def _build_list_response(records, total_count: int) -> dict:
    total_income  = sum(r.amount for r in records if r.record_type == "income")
    total_expense = sum(r.amount for r in records if r.record_type == "expense")
    return {
        "records":       records,
        "total_count":   total_count,
        "total_income":  total_income,
        "total_expense": total_expense,
        "net_amount":    total_income - total_expense,
    }


# ── Endpoints ──────────────────────────────────────────────────────────────────

@router.post("", response_model=FinancialRecordResponse, status_code=status.HTTP_201_CREATED)
def create_record(
    request: Request,
    record: FinancialRecordCreate,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user_from_request),
):
    _require(user, Permission.RECORD_CREATE)
    return FinancialRecordService.create_record(
        db, user.id, record.amount, record.record_type, record.category, record.date, record.notes
    )


@router.get("/filter/search", response_model=FinancialRecordListResponse)
def filter_records(
    request: Request,
    record_type: Optional[str]      = Query(None),
    category: Optional[str]         = Query(None),
    start_date: Optional[datetime]  = Query(None),
    end_date: Optional[datetime]    = Query(None),
    min_amount: Optional[float]     = Query(None, ge=0),
    max_amount: Optional[float]     = Query(None, ge=0),
    skip: int                       = Query(0, ge=0),
    limit: int                      = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user_from_request),
):
    _require(user, Permission.RECORD_READ)

    filter_kwargs = dict(
        db=db, user_id=user.id, record_type=record_type, category=category,
        start_date=start_date, end_date=end_date, min_amount=min_amount, max_amount=max_amount,
    )
    records     = FinancialRecordService.filter_records(**filter_kwargs, skip=skip, limit=limit)
    total_count = FinancialRecordService.filter_records_count(**filter_kwargs)
    return _build_list_response(records, total_count)


@router.get("/{record_id}", response_model=FinancialRecordResponse)
def get_record(
    record_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user_from_request),
):
    _require(user, Permission.RECORD_READ)
    return _get_record_or_404(db, record_id, user.id)


@router.get("", response_model=FinancialRecordListResponse)
def list_records(
    request: Request,
    skip: int  = Query(0, ge=0),
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user_from_request),
):
    _require(user, Permission.RECORD_READ)
    records     = FinancialRecordService.get_user_records(db, user.id, skip, limit)
    total_count = FinancialRecordService.get_user_records_count(db, user.id)
    return _build_list_response(records, total_count)


@router.put("/{record_id}", response_model=FinancialRecordResponse)
def update_record(
    record_id: int,
    update_data: FinancialRecordUpdate,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user_from_request),
):
    _require(user, Permission.RECORD_UPDATE)
    _get_record_or_404(db, record_id, user.id)
    return FinancialRecordService.update_record(
        db, record_id, user.id,
        update_data.amount, update_data.record_type,
        update_data.category, update_data.date, update_data.notes,
    )


@router.delete("/{record_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_record(
    record_id: int,
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user_from_request),
):
    _require(user, Permission.RECORD_DELETE)
    _get_record_or_404(db, record_id, user.id)
    FinancialRecordService.delete_record(db, record_id, user.id)


@router.get("/analytics/summary", response_model=FinancialSummary)
def get_summary(
    request: Request,
    start_date: Optional[datetime] = Query(None),
    end_date: Optional[datetime]   = Query(None),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user_from_request),
):
    _require(user, Permission.ANALYTICS_READ)
    summary = FinancialRecordService.get_user_summary(db, user.id, start_date, end_date)
    return {
        "total_income":  summary["total_income"],
        "total_expense": summary["total_expense"],
        "net_amount":    summary["net_amount"],
        "total_records": summary["total_records"],
        "by_category":   [CategorySummary(**c) for c in summary["by_category"]],
        "by_type":       [RecordTypesSummary(**t) for t in summary["by_type"]],
    }


@router.get("/analytics/categories", response_model=List[str])
def get_categories(
    request: Request,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user_from_request),
):
    _require(user, Permission.ANALYTICS_READ)
    return FinancialRecordService.get_categories(db, user.id)