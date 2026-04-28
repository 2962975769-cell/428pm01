from typing import Generic, TypeVar, Optional, Any
from pydantic import BaseModel, Field
from datetime import datetime

T = TypeVar('T')

class ResponseModel(BaseModel, Generic[T]):
    success: bool = True
    code: int = 200
    message: str = "操作成功"
    data: Optional[T] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        from_attributes = True

class PaginatedResponse(BaseModel, Generic[T]):
    success: bool = True
    code: int = 200
    message: str = "操作成功"
    data: list[T] = []
    total: int = 0
    page: int = 1
    page_size: int = 20
    total_pages: int = 0
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        from_attributes = True

class ErrorResponse(BaseModel):
    success: bool = False
    code: int = 500
    message: str = "操作失败"
    error: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        from_attributes = True

class SuccessResponse(BaseModel):
    success: bool = True
    code: int = 200
    message: str = "操作成功"
    timestamp: datetime = Field(default_factory=datetime.utcnow)

    class Config:
        from_attributes = True

class PaginationParams(BaseModel):
    page: int = Field(1, ge=1, description="页码")
    page_size: int = Field(20, ge=1, le=100, description="每页数量")
    sort_by: Optional[str] = Field(None, description="排序字段")
    sort_order: Optional[str] = Field("desc", description="排序方式: asc/desc")

    class Config:
        from_attributes = True

class DateRangeParams(BaseModel):
    start_date: Optional[str] = Field(None, description="开始日期")
    end_date: Optional[str] = Field(None, description="结束日期")

    class Config:
        from_attributes = True
