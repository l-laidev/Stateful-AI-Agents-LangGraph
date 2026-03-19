import time
from chains.notice_extraction import NoticeEmailExtract
from graphs.notice_extraction import NOTICE_EXTRACTION_GRAPH
from langchain_core.messages import AIMessage
from langchain_core.tools import tool
from langchain_google_genai import ChatGoogleGenerativeAI
from langgraph.graph import END, START, MessagesState, StateGraph
from langgraph.prebuilt import ToolNode
from utils.logging_config import LOGGER

import os
from dotenv import load_dotenv
load_dotenv()


@tool
def forward_email(email_message: str, send_to_email: str) -> bool:
    """
    Forward an email_message to the address of send_to_email.
    Returns True if the email was successful, and False otherwise.
    Note: This tool only forwards the email to an internal department. It does not reply to the sender.
    """
    LOGGER.info(f"Forwarding email to {send_to_email}...")
    time.sleep(2)
    LOGGER.info("Email forwarded!")
    return True

@tool
def send_wrong_email_notification_to_sender(
    sender_email: str,
    correct_department: str,
) -> bool:
    """
    Send an email back to the sender informing them that they have the wrong address.
    The email should be sent to the correct_department.
    Returns True if the email was successful, and False otherwise.
    """
    LOGGER.info(f"Sending wrong email notification to {sender_email}...")
    time.sleep(2)
    LOGGER.info("Email sent!")
    return True

@tool
def extract_notice_data(
    email: str,
    escalation_criteria: str,
) -> NoticeEmailExtract:
    """
    Extract structured fields from a regulatory notice.
    This should be used when the email message comes from a regulatory body
    or auditor regariding a property or construction site that the company works on.
    
    escalation_criteria is a description of which kinds of notices require immediate escalation.
    
    After calling this tool, you don't need to call any others.
    """
    LOGGER.info("Calling the email notice extraction graph...")
    initial_state = {
        "notice_message": email,
        "notice_email_extract": None,
        "critical_fields_missing": False,
        "escalation_text_criteria": escalation_criteria,
        "escalation_dollar_criteria": 100_000,
        "requires_escalation": False,
        "escalation_emails": ["xyz@abc.com", "ceo@company.com"],
    }
    results = NOTICE_EXTRACTION_GRAPH.invoke(initial_state)
    return results["notice_email_extract"]

@tool
def determine_email_action(email: str) -> str:
    """
    Call to determine which action should be taken for an email.
    Only use when the other tools don't seem relevant for the email task.
    Do not call this tool if you have already called extract_notice_data.
    """
    return """
    If the email appears to be an invoice of any kind or related to billing,
    forward the email to the billing and invoices team : billing@company.com
    and send a wrong email notice back to the sender.
    The correct department is billing@company.com.
    
    If the email appears to be from a customer, forward to support@company.com,
    custdet@company.com, and cdt@abc.com.
    Be sure to forward it to all three emails listed.
    Send a wrong email notice back to the customer
    and let them know the correct department is support@company.com.
    
    For any other emails, please send a wrong email notiication
    and try to infer the correct department from one of:
    billing@company.com, support@company.com, humanresources@company.com,
    and it@company.com.
    """


tools = [
    forward_email,
    send_wrong_email_notification_to_sender,
    extract_notice_data,
    determine_email_action,
]
tool_node = ToolNode(tools)
EMAIL_AGENT_MODEL = ChatGoogleGenerativeAI(model=os.environ["GEMINI_MODEL"], temperature=0, api_key=os.environ['GEMINI_API_KEY'])\
    .bind_tools(tools)


def call_agent_model_node(state: MessagesState) -> dict[str, list[AIMessage]]:
    """Call the email agent model"""
    return {"messages": [EMAIL_AGENT_MODEL.invoke(state["messages"])]}

def route_agent_graph_edge(state: MessagesState) -> str:
    """Determine whether to call more tools or exit"""
    last_message = state["messages"][-1]
    if last_message.tool_calls:
        return "email_tools"
    return END


workflow = StateGraph(MessagesState)
workflow.add_node("email_agent", call_agent_model_node)
workflow.add_node("email_tools", tool_node)

workflow.add_edge(START, "email_agent")
workflow.add_conditional_edges(
    "email_agent",
    route_agent_graph_edge,
    {
        "email_tools": "email_tools",
        END: END,
    }
)
workflow.add_edge("email_tools", "email_agent")

EMAIL_AGENT_GRAPH = workflow.compile()
