from pydantic import BaseModel


class CustomerResponse(BaseModel):

    customer_query: str
    resolveai_response: str
    status: str