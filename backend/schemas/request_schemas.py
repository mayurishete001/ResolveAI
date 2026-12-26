
from pydantic import BaseModel, Field


class CustomerQuery(BaseModel):

    query: str = Field(
        ...,
        min_length=3,
        max_length=500,
        description="Customer support question"
    )
