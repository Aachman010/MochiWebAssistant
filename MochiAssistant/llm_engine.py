from langchain.chat_models import init_chat_model
from langchain.tools import tool
from langchain_tavily import TavilySearch
from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain.messages import AIMessage,SystemMessage,HumanMessage,ToolMessage
from pydantic import BaseModel
def chat_name_gen(messages):
    model = init_chat_model('groq:openai/gpt-oss-20b')
    prompt = ChatPromptTemplate.from_template(
        "Generate a short 3 to 5 word title for this chat. "
        "Return ONLY the title text, with no quotes or punctuation.\n\n"
        "Conversation: {messages}"
    )
    response = model.invoke(prompt.format_prompt(messages=messages))
    return response.content.strip()
def llm_engine(messages):
    tavily_search=TavilySearch(max_results=1)
    tools=[tavily_search]
    model=init_chat_model('groq:openai/gpt-oss-20b')
    parser=StrOutputParser()
    model_with_tools=model.bind_tools(tools)
    print('llm called')

    model_response=model_with_tools.invoke(messages)
    messages.append(model_response)
    if model_response.tool_calls==[]:
        return  messages,model_response.content
    print(model_response)
  
    tool_call=model_response.tool_calls
    tools_with_name={}
    for t in tools:
        tools_with_name[t.name]=t

    for tool in tool_call:
        tool_name=tool['name']
        tool_ref=tools_with_name[tool_name]
        argument=tool['args']
        response=tool_ref.invoke(argument)
        messages.append(ToolMessage(content=response ,
                                              tool_call_id=tool["id"]))


    final_result=model.invoke(messages)
    messages.append(final_result)

    
    return messages, parser.invoke(final_result)

    

    

    
