import asyncio
from utils.models import call_llm_with_retries,get_model
from prompts import prompts
from utils.commons import *


async def qna_llm(state):
    prompt = f""" {prompts['AGENT_DIRECTIVES']} 
    # Persona
    You are an intelligent agent who can answer any question from the web. 
    **User query** : {state.raw_user_query}
    """
    conf = read_config()
    print("Using direct_llm")
    llm = get_model(conf['MODEL']['QnALLM'])

    llm_input = []
    if state.summary:
        llm_input.append(state.summary)
    if state.messages:
        llm_input.extend(state.messages)
    llm_input.append(create_message('human', prompt))

    try:
        response = await call_llm_with_retries(llm,llm_input)
        response_text = ''.join([i['text'] for i in response.model_dump()['content'] if i['type'] == 'text'])
        if state.messages:
            state.messages.append(create_message('ai',response_text))
        else:
            state.messages = [create_message('ai',response_text)]
        state.final_answer = response_text
        state.status = 'done'
    except Exception as e:
        state.final_answer = str(e)
        state.status = 'failed'
    return state

