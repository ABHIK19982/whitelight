import os
from langchain.tools import tool
from schemas import CreateFileSchema, ReadFileSchema, CreateDirectorySchema


@tool(name_or_callable='write_to_file',args_schema=CreateFileSchema)
def write_to_file(file_type , file_name , file_content):
    """
    This tool will be used to save any content to file.
    Currently it supports saving to text files (.txt) and csv files(.csv) only
    """
    if file_type not in ('txt', 'csv'):
        raise f"{file_type} is currently not supported"
    try:
        with open(file_name+'.'+file_type , 'w') as f :
            f.write(file_content)
    except Exception as e :
        raise f"File cannot be saved due to {str(e)}"
    file_check = [i for i in os.listdir(os.getcwd()) if i == file_name+'.'+file_type]

    return f"{file_check[0]} File has been saved "

@tool(name_or_callable='read_from_file',args_schema=ReadFileSchema)
def read_from_file(file_name):
    """
        This tool will be used to read content from file
        Currently it supports saving to text files (.txt) and csv files(.csv) only
        """
    if not os.path.exists(file_name):
        raise f"The {file_name} do not exist"

    if file_name.split('.')[-1] not in ('txt','csv'):
        raise f"Files of type {file_name.split('.')[-1]} is not supported"

    with open(file_name, 'r') as f :
        data = f.read()

    return data

@tool(name_or_callable='create_directory',args_schema=CreateDirectorySchema)
def create_directory(dir_path , dir_name):
    """
    This tool will be used to create any directory in the local file system only
    """
    if not os.path.exists(dir_path):
        raise f"The parent directory path {dir_path} do not exists"

    if os.path.exists(dir_path + '/'+ dir_name):
        raise f"The directory {dir_name} already exists in {dir_path} location"

    os.mkdir(dir_path + '/' + dir_name)

    return "Directory has been created"

