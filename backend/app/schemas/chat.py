from pydantic import BaseModel, Field


class ChatSessionCreate(BaseModel):
    title: str = Field(default="New chat", max_length=255)


class ChatMessageCreate(BaseModel):
    content: str = Field(min_length=1, max_length=4000)
