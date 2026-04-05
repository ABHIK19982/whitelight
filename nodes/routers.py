from langgraph.constants import END
from tools import create_tool_descriptions
from utils.models import call_llm_with_retries, get_model
from utils.commons import read_config, create_message, thread_wrapper
from prompts import prompts


async def summarization_check(state):
    conf = read_config()
    summ_trigger = conf['AGENT_RUN']['SUMMARIZATION_TRIGGER']
    messages_to_keep = conf['AGENT_RUN']['SUMMARIZATION_KEEP_MESSAGE']
    if len(state.messages) > summ_trigger:
        llm = get_model(conf['MODEL']['ROUTER'])
        summary = llm.apredict(f"Summarize: {state.messages[:messages_to_keep]}")
        state.summary = summary
        state.messages = state.messages[messages_to_keep - len(state.messages):]
    return "router"


async def router_node(state):
    tool_list = create_tool_descriptions()

    prompt = prompts['ROUTER'].format(
        base_prompt=prompts['AGENT_DIRECTIVES'],
        query=state.raw_user_query,
        available_tools=tool_list,
        summary=state.summary
    )
    conf = read_config()
    print("Identifying intent")
    llm = get_model(conf['MODEL']['ROUTER'])

    llm_input = []
    if state.summary:
        llm_input.append(state.summary)
    if state.messages:
        llm_input.extend(state.messages)
    llm_input.append(create_message('human', prompt))
    print("router -> ", end=' ')
    print(llm_input)
    response = call_llm_with_retries(llm, llm_input)
    content = response.model_dump()['content']
    response_text = ''.join([i['text'] for i in content if isinstance(i,dict) and i['type'] == 'text']) if isinstance(content,list) else content
    state.intent_thoughts = ''.join([i['thinking'] for i in content if isinstance(i,dict) and i['type'] == 'thinking'])
    state.intent = response_text
    return state

def route_decision(state):
    intent = state.intent
    if intent == "Simple_QnA":
        return 'direct_llm'
    if intent == "Tool_Task":
        return 'planner'
    if intent == 'Complex Agent':
        return 'planner'
    if intent == 'Need_Human':
        return 'human_expert'
    return END

def stop_check(state):
    conf = read_config()
    max_iter = conf['AGENT_RUN']['MAX_ITERATIONS']
    if state.status == 'done':
        return END
    if state.status == "failed":
        return END
    if state.status == 'human':
        return END
    if state.iteration >= int(max_iter):
        return END
    return "planner"