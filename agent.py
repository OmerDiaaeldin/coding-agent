from langchain.agents import create_agent


agent = create_agent(model="gpt-6-luna", system_prompt="You are an AI coding assistant that helps in SWE tasks. your job is to help the user find information and solve coding problems. You should provide code only")

question = input("What code do you want: \n")

response = agent.invoke({"messages": [{"role": "user", "content": question}]})

print(response['messages'][-1].content)