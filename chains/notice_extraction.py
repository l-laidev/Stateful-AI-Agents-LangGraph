from datetime import datetime, date
from langchain_core.prompts import ChatPromptTemplate
from langchain_google_genai import ChatGoogleGenerativeAI
from pydantic import BaseModel, Field, computed_field

import os
from dotenv import load_dotenv
load_dotenv()


class NoticeEmailExtract(BaseModel):
    date_of_notice_str: str | None = Field(
        default=None,
        exclude=True,
        repr=False,
        description="The date of the notice (if any), reformatted to match YYYY-mm-dd",
    )
    entity_name: str | None = Field(
        default=None,
        description="The name of the entity sending the notice (if present)",
    )
    entity_phone: str | None = Field(
        default=None,
        description="The phone number of the entity sending the notice (if present)",
    )
    entity_email: str | None = Field(
        default=None,
        description="The email of the entity sending the notice (if present)",
    )
    
    project_id: int | None = Field(
        default=None,
        description="The project ID (if present). Must be an integer",
    )
    site_location: str | None = Field(
        default=None,
        description="The site location of the project (if present). Use the full address if possible.",
    )
    violation_type: str | None = Field(
        default=None,
        description="The type of violation (if present)",
    )
    required_changes: str | None = Field(
        default=None,
        description="The required changes specified by the entity (if present)",
    )
    compliance_deadline_str: str | None = Field(
        default=None,
        exclude=True,
        repr=False,
        description="The date that the company must comply (if present), reformatted to match YYYY-mm-dd"
    )
    max_potential_fine: float | None = Field(
        default=None,
        description="The maximum potential fine (if any)"
    )
    
    @staticmethod
    def _convert_string_to_date(date_str: str | None) -> date | None:
        try:
            return datetime.strptime(date_str, "%Y-%m-%d").date()
        except Exception as e:
            print(e)
            return None
    
    @computed_field
    @property
    def date_of_notice(self) -> date | None:
        return self._convert_string_to_date(self.date_of_notice_str)
    
    @computed_field
    @property
    def compliance_deadline(self) -> date | None:
        return self._convert_string_to_date(self.compliance_deadline_str)


info_parse_prompt = ChatPromptTemplate.from_messages([
    (
        "human",
        """
        Parse the date of notice, sending entity name, sending entity phone, 
        sending entity email, project id, site location, violation type,
        required changes, compliance deadline, and maximum potential fine.
        If any of the fields are not present, do not populate them.
        Try to cast dates into the YYYY-mm-dd format.
        Do not populate fields if they are not present in the message.
        
        Here's the notice message:
        
        {message}
        """
    )
])

notice_parser_model = ChatGoogleGenerativeAI(model="gemini-2.5-flash-lite", temperature=0, api_key=os.environ['GEMINI_API_KEY'])
NOTICE_PARSER_CHAIN = (
    info_parse_prompt
    | notice_parser_model.with_structured_output(NoticeEmailExtract.model_json_schema())
)
