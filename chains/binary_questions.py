from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from pydantic import BaseModel, Field

import os
from dotenv import load_dotenv
load_dotenv()


class BinaryAnswer(BaseModel):
    is_true: bool = Field(
        description="Whether the answer to the question is yes or no. True if yes, otherwise False."
    )

binary_question_prompt = ChatPromptTemplate.from_messages([
    (
        "human",
        """
        Answer this question as True for "yes" and False for "no".
        No other answers are allowed:
        
        {question}
        """
    )
])

binary_question_model = ChatGoogleGenerativeAI(model=os.environ["GEMINI_MODEL"], temperature=0, api_key=os.environ['GEMINI_API_KEY'])
BINARY_QUESTION_CHAIN = (
    binary_question_prompt
    | binary_question_model.with_structured_output(BinaryAnswer)
)
