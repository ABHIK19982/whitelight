from utils.commons import create_message, read_config
from utils.models import call_llm_with_retries , get_model
from langchain_core.output_parsers import PydanticOutputParser
from prompts import prompts
from schemas import Evaluate
async def evaluator_node(state):
    eval_output = PydanticOutputParser(pydantic_object=Evaluate)
    prompt = prompts['EVALUATOR'].format(
        base_prompt= prompts['AGENT_DIRECTIVES'],
        user_query = state.raw_user_query,
        answer = state.results,
        output_format = eval_output.get_format_instructions()
    )
    conf = read_config()
    print('Evaluating final response')
    if len(state.results) == 0:
        state.status = 'done'
        llm = get_model(conf['MODEL']['EVALUATOR'])
        response = call_llm_with_retries(llm, prompt = f"The statement given below is the thought from an LLM. I want you to modify this to make it more presentable for the user while ensuring the tone to be empathetic and calm. \n Statement - {state.plan_thought}")
        content = response.model_dump()['content']
        state.final_answer = content
        return state
    llm_input = []
    if state.summary:
        llm_input.append(state.summary)
    if state.messages:
        llm_input.extend(state.messages)
    llm_input.append(create_message('ai', prompt))

    llm = get_model(conf['MODEL']['EVALUATOR'])
    print("evaluator -> ", end=' ')
    print(llm_input)
    response = call_llm_with_retries(llm, llm_input)
    content = response.model_dump()['content']
    print('Evaluator response ->', end = ' ')
    print(content)
    decision = eval_output.parse(
        ''.join([i['text'] for i in content if isinstance(i,dict) and i['type'] == 'text']) if isinstance(content,list) else content
    )
    if decision.Decision == "DONE":
        state.status = "done"
        state.final_answer = decision.answer
        state.messages.append(create_message('ai',decision.answer))
    elif decision.Decision == "NEED_HUMAN":
        state.status = "human"
    else:
        state.status = "running"
        state.messages.extend([create_message('ai',decision.reason), create_message('ai', decision.Deviation_required)])
    return state