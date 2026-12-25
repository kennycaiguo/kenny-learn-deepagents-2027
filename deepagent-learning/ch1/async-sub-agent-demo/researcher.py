import asyncio

from langgraph.graph import END,START,MessagesState,StateGraph

async def slow_research(state:MessagesState):
   last_human = state["messages"][-1].content if state["messages"] else "No task provided"
   await asyncio.sleep(30)
   return {
      "messages":[
          {
            "role":"ai",
            "content":(
              "[在30秒后完成]\\n"
              f"最新任务：{last_human}\\n"
            )
          }
      ]
   }
builder = StateGraph(MessagesState)
builder.add_node("slow_research",slow_research)
builder.add_edge(START,"slow_research")
builder.add_edge("slow_research",END)

graph = builder.compile()
