from pydantic import BaseModel
from typing import Optional

class UserUpdate(BaseModel):
    username: Optional[str] = None
    full_name: Optional[str] = None
    picture: Optional[str] = None

    class config:
        from_attributes = True