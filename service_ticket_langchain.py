import os
from datetime import datetime
import json
import resend
from dotenv import load_dotenv

from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.tools import tool
from langchain_core.prompts import ChatPromptTemplate , MessagesPlaceholder
from langchain_classic.agents import AgentExecutor, create_tool_calling_agent
from langchain_core.messages import HumanMessage, AIMessage

load_dotenv()
LOG_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "logs.json")


def log(ticket:str,category:str,tool:str,draft:str,reason:str):
    entry = {
        "timestamp" : datetime.now().isoformat(),
        "ticket" : ticket,
        "category" : category,
        "tool" : tool,
        "draft" : draft,
        "reason" : reason
    }
    logs = []
    if os.path.exists(LOG_FILE):
        with open(LOG_FILE, 'r') as f:
            logs = json.load(f)

    logs.append(entry)
    with open(LOG_FILE,'w') as f:
        json.dump(logs, f, indent=2)


@tool
def reply_to_customer(ticket:str,category:str,draft:str,reason:str):
    """Use this tool to reply to the customer with a drafted response when you have enough information to decide what to do."""
    return

@tool
def escalate_to_human(ticket:str,category:str,draft:str,reason:str):
    """Use this tool when the issue is too complex and need a human agent(this sends an email to the human agent)."""
    resend.api_key = os.getenv("RESEND_API_KEY")

    params = {
        "from": "onboarding@resend.dev",
        "to" : os.getenv("SUPPORT_EMAIL"),
        "subject" : f"Escalated Ticket -- {category}",
        "html" : f"""
            <h2>Escalated Customer Ticket</h2>
            <p><b>Category:</b> {category}</p>
            <p><b>Reason:</b> {reason}</p>
            <p><b>Ticket:</b> {ticket}</p>
            <p><b>Draft response:</b> {draft}</p>
        """
    }
    resend.Emails.send(params)
    
    log(ticket,category,"escalate_to_human",draft,reason)
    return "done"

@tool
def close_ticket(ticket:str,category:str,draft:str,reason:str):
    """Use this tool when the ticket is resolved or needs no further action."""
    log(ticket,category,"close_ticket",draft,reason)
    return 

@tool
def ask_for_more():
    """use this tool when you need to ask for more information from the customer"""
    return

# ── Agent Setup


llm = ChatGoogleGenerativeAI(model="models/gemini-3.1-flash-lite-preview")

tools = [reply_to_customer,escalate_to_human,close_ticket,ask_for_more]

prompt = ChatPromptTemplate.from_messages([
    ("system", """You are a customer support agent. 
You can only reply, escalate, or close tickets. 
You cannot process refunds, access accounts, or take any real actions. 
Never promise something you cannot do.
Always use one of the available tools to handle the ticket."""),
    MessagesPlaceholder("chat_history"),
    ("human","{input}"),
    MessagesPlaceholder("agent_scratchpad"),
])

agent = create_tool_calling_agent(llm,tools,prompt)

executor = AgentExecutor(agent=agent,tools=tools,verbose=True)

#---Run

if __name__ == "__main__":
    chat_history = []

    print("Custumer Support Agent(type quit to exit):")

    while True:
        user_input = input("Customer: ")
        if user_input.lower() == 'quit':
            break
        if not user_input.strip():
            continue

    
        result = executor.invoke({
            "input" : user_input,
            "chat_history" : chat_history
        })

        chat_history.append(HumanMessage(content=user_input))
        chat_history.append(AIMessage(content=result['output']))
        output = result['output']
        if isinstance(output,list):
            output =  output[0].get("text","")
        print(f"\nAgent: {output}")


# things to add: 1.to make the agent close after he uses the escalate_to_human function or close_ticket function
#                2.to make it so instead of recording just the draft and the reason in the logs.json , the program will instead record a summary of the convo.
#                3.to give the escalate_function to send an email to the human agent email adress. (done)
