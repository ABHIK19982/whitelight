from pydantic import BaseModel , Field
from typing import Dict, List , Any, Literal, Optional, Union

class CreateFileSchema(BaseModel):
    file_name: str = Field(description = "The name of the file to be created")
    file_type: Literal['txt','str'] = Field(description = "The type of the file to be created ")
    file_content: str = Field(description = "The contents to write into the file")

class ReadFileSchema(BaseModel):
    file_name: str = Field(description = "The complete name of the file along with path to read contents from")

class CreateDirectorySchema(BaseModel):
    dir_path: str = Field(description = "The parent directory that will contain the parent path of the directory", default = '')
    dir_name: str = Field(description = "The name of the directory to create ")