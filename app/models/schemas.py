from pydantic import BaseModel, Field
from typing import Any

from pydantic import BaseModel, Field

class EmployeeCreate(BaseModel):
    emp_id:int = Field(gt=0)
    name:str = Field(min_length=2)
    age:int = Field(ge=18, le=100)
    salary:float = Field(gt=0)
    designation:str


class EmployeeUpdate(BaseModel):
    name:str
    age:int
    salary:float
    designation:str


class RetrievedEmployee(BaseModel):
    emp_id: int
    name: str
    age: int
    salary: float
    designation: str
    distance: float | None = None


