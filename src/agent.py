from langchain.agents import create_agent
from langchain.messages import HumanMessage, ToolMessage
from context import AgentContext
from pathlib import Path
from langgraph.checkpoint.memory import InMemorySaver
import uuid
from tools.registry import TOOLS
from langchain.agents.middleware import ToolErrorMiddleware, ToolCallRequest

def on_error(exc: Exception, request: ToolCallRequest) -> str | None:
    return f"`{request.tool_call['name']}` failed with {type(exc).__name__}."


class CodingAgent:
    def __init__(self, root_path: Path):
        self.system_prompt = """
            You are an AI coding assistant that helps in SWE tasks. 
            your job is to help the user find information and solve coding problems. 
        """
        self.checkpointer = InMemorySaver()
        self.agent = create_agent(
            model="gpt-6-luna",
            tools=TOOLS,
            system_prompt=self.system_prompt,
            context_schema=AgentContext,
            checkpointer=self.checkpointer,
            middleware=[ToolErrorMiddleware(on_error=on_error)]
        )
        self.root_path = root_path
        self.context = AgentContext(root_path=self.root_path)
        self.thread_id = str(uuid.uuid4())

    def run(self, user_input: str):
        messages = [HumanMessage(user_input)]
        response = self.agent.invoke(
            {"messages": messages},
            context=self.context,
            config={
                "configurable": {
                    "thread_id": self.thread_id,
                }
            },
        )
        return response["messages"][-1].text
