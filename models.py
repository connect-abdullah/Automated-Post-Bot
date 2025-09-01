from typing import TypedDict
from pydantic import BaseModel, Field

class Analyze(BaseModel):
    status: str = Field(description="Approved or Not Approved")

class LLMState(TypedDict):
    topic: str = Field(default="", description="Topic For Text-Generation")
    human_approved: bool = Field(default=False, description="Topic Approved by Human or not")

    linkedin_post_draft: str = Field(default="", description="LinkedIn Post Text (Draft)")
    twitter_post_draft: str = Field(default="", description="Twitter Post Text (Draft)")
    
    linkedin_post_final: str = Field(default="", description="LinkedIn Post Text")
    twitter_post_final: str = Field(default="", description="Twitter Post Text")

    linkedin_post_approved: bool = Field(default=False, description="LinkedIn Post Approved or not")
    twitter_post_approved: bool = Field(default=False, description="Twitter Post Approved or not")

    linkedin_posted: bool = Field(default=False, description="Posted on linkedIn or not")
    twitter_posted: bool = Field(default=False, description="Posted on linkedIn or not")

    linkedin_iterations: int = Field(default=0, description="linkedin Post Iterations")
    total_linkedin_iterations: int = Field(
        default=5, description="Total number of Linkedin iterations")

    twitter_iterations: int = Field(default=0, description="Twitter Post Iterations")
    total_twitter_iterations: int = Field(
        default=5, description="Total number of Twitter iterations")

    confirmation_message : str

def create_initial_state() -> LLMState:
    """Create initial state with all default values"""
    return {
        "topic": "",
        "human_approved": False,
        "linkedin_post_draft": "",
        "twitter_post_draft": "",
        "linkedin_post_final": "",
        "twitter_post_final": "",
        "linkedin_post_approved": False,
        "twitter_post_approved": False,
        "linkedin_posted": False,
        "twitter_posted": False,
        "linkedin_iterations": 0,
        "total_linkedin_iterations": 5,
        "twitter_iterations": 0,
        "total_twitter_iterations": 5,
        "confirmation_message": ""
    } 