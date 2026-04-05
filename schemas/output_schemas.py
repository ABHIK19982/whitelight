from pydantic import BaseModel , Field, ConfigDict
from typing import Dict, List , Any, Literal, Optional, Union

class Task(BaseModel):
    tool_id: int = Field(description = "An unique identifier for the tool")
    tool_name: str = Field(description = "The name of the tool to be called")
    input: Dict[str, Any] = Field(description = "The inputs to be given to the tool for invocation")
    depends_on: Union[List[int],int] = Field(description = "List of dependencies for the current tool. It should contain the list of tool_ids", default = [])

class Plan(BaseModel):
    tasks: List[Task] = Field(description = "List of tasks to complete for the current execution")
    model_config = ConfigDict(arbitrary_types_allowed=True)

class Evaluate(BaseModel):
    Decision: Literal['DONE','CONTINUE','NEED_HUMAN'] = Field(description="The decision based on the goal and the final answer.")
    answer: str = Field(description = "The final answer if the Decision is DONE", default = '')
    reason: Optional[str] = Field(description = "The reason regarding the decision", default = None)
    Deviation_required: Optional[List[str]] = Field(description = "The changes in planning strategy required in case the decision is CONTINUE", default = None)