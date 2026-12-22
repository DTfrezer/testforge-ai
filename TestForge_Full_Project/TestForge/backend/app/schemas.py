from pydantic import BaseModel, Field
from datetime import datetime
class ProjectCreate(BaseModel):
    name: str = Field(min_length=1, max_length=120)
    repo_url: str = ""
class ProjectOut(BaseModel):
    id: int; name: str; repo_url: str; local_path: str; created_at: datetime
    model_config = {"from_attributes": True}
class RunOut(BaseModel):
    id: int; project_id: int; status: str; passed: int; failed: int; output: str; generated_tests: str; created_at: datetime
    model_config = {"from_attributes": True}
