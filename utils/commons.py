import asyncio
import configparser
import os
import subprocess
from functools import wraps
from langchain.messages import AIMessage, ToolMessage, HumanMessage, SystemMessage

def read_config():
    config = configparser.ConfigParser()
    config_path = os.path.join(os.environ['config_path'])
    config_cipher = os.environ['config_cipher']
    cmd = f"openssl aes-256-cbc -d -salt -in {config_path} -pass pass:{config_cipher}"
    conf = subprocess.Popen(cmd,shell=True, stdout = subprocess.PIPE).stdout.read().decode()
    config.read_string(conf)
    return config

def create_message(msg_type,msg_content):
    if msg_type == 'ai':
        return AIMessage(content = [{'type': 'text', 'text': msg_content}]).model_dump()
    elif msg_type == 'human':
        return HumanMessage(content = [{'type': 'text', 'text': msg_content}]).model_dump()
    elif msg_type == 'tool':
        return ToolMessage(content = [{'type': 'text', 'text': msg_content}]).model_dump()
    else:
        return SystemMessage(content=[{'type': 'text', 'text': msg_content}]).model_dump()


def thread_wrapper(func):
    @wraps(func)
    async def wrapper(*args , **kwargs):
        result = await asyncio.to_thread(func , *args , **kwargs)
        return result
    return wrapper

