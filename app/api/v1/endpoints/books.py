import csv
import io
import json
from typing import Optional

from fastapi import APIRouter, Depends, Query, UploadFile, File, Response, status, HTTPException

from app.api.v1.dependencies import get_current_user, get_orchestration_service
from app.orchestration.book_orchestration_service import BookOrchestrationService
from app.schemas.book import (
    BookCreate, BookUpdate, BookFilter,
    BookListResponse, BookResponse,
    BulkImportResult, RecommendationResponse,
)

router = APIRouter(prefix="/books", tags=["Books"])

@router.get("", response_model=BookListResponse)
async def list_books(
    title: Optional[str] = Query(None),
    author: Optional[str] = Query(None),
    genre: Optional[str] = Query(None),
    year_from: Optional[int] = Query(None, ge=1800),
    year_to: Optional[int] = Query(None),
    page: int = Query(1, ge=1),
    page_size: int = Query(10, ge=1, le=100),
    sort_by: str = Query("title", pattern="^(title|published_year|genre|created_at)$"),
    sort_order: str = Query("asc", pattern="^(asc|desc)$"),
    svc: BookOrchestrationService = Depends(get_orchestration_service),
):
    filters = BookFilter(
        title=title, author=author, genre=genre,
        year_from=year_from, year_to=year_to,
        page=page, page_size=page_size,
        sort_by=sort_by, sort_order=sort_order,
    )
    return await svc.list_books(filters)


@router.get("/export", summary="Export books as JSON or CSV")
async def export_books(
    fmt: str = Query("json", pattern="^(json|csv)$"),
    title: Optional[str] = Query(None),
    author: Optional[str] = Query(None),
    genre: Optional[str] = Query(None),
    year_from: Optional[int] = Query(None),
    year_to: Optional[int] = Query(None),
    svc: BookOrchestrationService = Depends(get_orchestration_service),
):
    filters = BookFilter(title=title, author=author, genre=genre,
                         year_from=year_from, year_to=year_to)
    data = await svc.export_books(filters, fmt)
    media = "application/json" if fmt == "json" else "text/csv"
    return Response(
        content=data,
        media_type=media,
        headers={"Content-Disposition": f"attachment; filename=books.{fmt}"},
    )


@router.get("/{book_id}", response_model=BookResponse)
async def get_book(
    book_id: int,
    svc: BookOrchestrationService = Depends(get_orchestration_service),
):
    return await svc.get_book(book_id)


@router.get("/{book_id}/recommendations", response_model=RecommendationResponse)
async def get_recommendations(
    book_id: int,
    limit: int = Query(5, ge=1, le=20),
    svc: BookOrchestrationService = Depends(get_orchestration_service),
):
    return await svc.get_recommendations(book_id, limit)


@router.post("", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def create_book(
    data: BookCreate,
    _=Depends(get_current_user),
    svc: BookOrchestrationService = Depends(get_orchestration_service),
):
    return await svc.create_book(data)


@router.patch("/{book_id}", response_model=BookResponse)
async def update_book(
    book_id: int,
    data: BookUpdate,
    _=Depends(get_current_user),
    svc: BookOrchestrationService = Depends(get_orchestration_service),
):
    return await svc.update_book(book_id, data)


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(
    book_id: int,
    _=Depends(get_current_user),
    svc: BookOrchestrationService = Depends(get_orchestration_service),
):
    await svc.delete_book(book_id)


@router.post("/bulk-import", response_model=BulkImportResult)
async def bulk_import(
    file: UploadFile = File(...),
    _=Depends(get_current_user),
    svc: BookOrchestrationService = Depends(get_orchestration_service),
):
    content = await file.read()
    filename = file.filename or ""

    if filename.endswith(".json"):
        try:
            records = json.loads(content)
            if not isinstance(records, list):
                raise ValueError("JSON root must be a list")
        except (json.JSONDecodeError, ValueError) as exc:
            raise HTTPException(status_code=422, detail=f"Invalid JSON: {exc}")
    elif filename.endswith(".csv"):
        try:
            records = list(csv.DictReader(io.StringIO(content.decode())))
        except Exception as exc:
            raise HTTPException(status_code=422, detail=f"Invalid CSV: {exc}")
    else:
        raise HTTPException(status_code=415, detail="Only .json and .csv files are supported")

    return await svc.bulk_import(records)
