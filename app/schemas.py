from pydantic import BaseModel, EmailStr, Field, ConfigDict


class UserLogin(BaseModel):
    email: EmailStr
    password: str = Field(min_length=8)


class UserResponse(BaseModel):
    id: int
    email: EmailStr
    full_name: str
    role: str

    model_config = ConfigDict(from_attributes=True)


class ElectionCreate(BaseModel):
    title: str = Field(min_length=3, max_length=150)
    description: str | None = None


class ElectionResponse(BaseModel):
    id: int
    title: str
    description: str | None
    status: str

    model_config = ConfigDict(from_attributes=True)


class CandidateCreate(BaseModel):
    full_name: str = Field(min_length=2, max_length=100)
    manifesto: str | None = None
    election_id: int


class CandidateResponse(BaseModel):
    id: int
    full_name: str
    manifesto: str | None
    election_id: int

    model_config = ConfigDict(from_attributes=True)