from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

import os
from dotenv import load_dotenv
load_dotenv()


class EscalationCheck(BaseModel):
    needs_escalation: bool = Field(
        description="Whether the notice requires escalation according to the specified criteria"
    )

escalation_prompt = ChatPromptTemplate.from_messages([
    (
        "human",
        """
        Determine whether the following notice received from a
        regulatory body requires immediate escalation.
        Immediate escalation is required when {escalation_criteria}.
        
        Here's the notice message:
        
        {message}
        """
    )
])

escalation_check_model = ChatGoogleGenerativeAI(model=os.environ["GEMINI_MODEL"], temperature=0, api_key=os.environ['GEMINI_API_KEY'])
ESCALATION_CHECK_CHAIN = (
    escalation_prompt
    | escalation_check_model .with_structured_output(EscalationCheck)
)
