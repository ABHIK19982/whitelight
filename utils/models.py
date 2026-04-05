#from utils.credentials import *
import time
from asyncio import get_event_loop
from langchain_openai import ChatOpenAI
from utils.commons import *
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.language_models.fake_chat_models import FakeChatModel
from langchain_ollama import ChatOllama
import asyncio

def get_model(model_name):
    conf = read_config()
    target_model = model_name or "gemini-2.5-pro"

    if 'gemini' in target_model:
        model_kwargs = {
            "model": target_model,
            "temperature": 1.0,
            "google_api_key": conf['GOOGLE']['API_KEY'],
            "thinking_budget": 2400,
            "include_thoughts": True
            }
        qamodel = ChatGoogleGenerativeAI(**model_kwargs)
    elif 'gpt' in target_model or 'MiniMax' in target_model:
        qamodel = ChatOpenAI(
            model=target_model,
            base_url=conf['OPENAI']['INFERENCE_PROVIDER'],
            temperature=1.0,
            api_key=conf['HUGGING_FACE']['HF_TOKEN']
        )
    else:
        qamodel = ChatOllama(
            model=target_model,
            temperature=1.0
        )

    return qamodel

def normalize(content):
    if isinstance(content, str):
        return [{"type": "text","text":content}]
    if isinstance(content, list) and all([isinstance(i,str) for i in content]):
        return [{"type":"thinking", "thinking": content[0]},{"type":"text","text" : ''.join(content[1:])}]
    if isinstance(content, list) and all([isinstance(i,dict) for i in content]):
        return content
    if content is None:
        return [{"type":"text","text":''}]


def call_llm_with_retries(llm: BaseChatModel , prompt):
    loop = asyncio.get_event_loop()
    conf = read_config()
    delay = int(conf['LLM_RUN']['DELAY'])
    llm_retries = int(conf['LLM_RUN']['MAX_ITERATIONS'])
    for _ in range(llm_retries):
        try:
            while(True):
                response = llm.invoke(prompt)
                print(response)
                response.content = normalize(response.content)
                text = ''.join([i['text'] for i in response.content if i['type'] == 'text'])
                if text == '' :
                    continue
                return response
        except Exception as e:
            print(f"Current failed with error - {str(e)}. Retrying ..")
            asyncio.to_thread(time.sleep, delay)
            delay *= 2

    raise Exception(f"LLM failed after {llm_retries} retries")

