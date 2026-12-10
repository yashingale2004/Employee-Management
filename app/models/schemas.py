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


class ChatRequest(BaseModel):
    question:str


class ChatResponse(BaseModel):
    question:str
    answer:str
