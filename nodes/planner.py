from tools import create_tool_descriptions
from utils.models import call_llm_with_retries, get_model
from utils.commons import read_config, create_message, thread_wrapper
from langchain_core.output_parsers import PydanticOutputParser
from schemas import Plan
from prompts import prompts


async def planner_node(state):
    tool_list = create_tool_descriptions()
    output_format = PydanticOutputParser(pydantic_object=Plan)
    prompt = prompts['PLANNER'].format(
        base_prompt=prompts['AGENT_DIRECTIVES'],
        goal=state.raw_user_query,
        tool_list=tool_list,
        summary=state.summary,
        previous_results=state.results,
        output_format=output_format.get_format_instructions()
    )
    print('Planning the execution')
    llm_input = []
    if state.summary:
        llm_input.append(state.summary)
    if state.messages:
        llm_input.extend(state.messages)
    llm_input.append(create_message('ai', prompt))
    conf = read_config()
    llm = get_model(conf['MODEL']['PLANNER'])
    print("planner -> ", end = ' ')
    print(llm_input)
    response = call_llm_with_retries(llm, llm_input)
    print(response.model_dump())
    content = response.model_dump()['content']
    state.plan = output_format.parse(
        ''.join([i['text'] for i in content if isinstance(i,dict) and i['type'] == 'text']) if isinstance(content,list) else content
    ).model_dump()
    state.plan_thought = ''.join([i['thinking'] for i in content if isinstance(i,dict) and i['type'] == 'thinking']) if isinstance(content,list) else content
    return state
