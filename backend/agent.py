import os
import json
from dotenv import load_dotenv
from langchain_openai import ChatOpenAI
from tools import query_data, generate_chart

load_dotenv()


class SimpleAgent:
    def __init__(self):
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0,
            api_key=os.getenv("OPENAI_API_KEY"),
            timeout=30,
            max_retries=2
        )

    def decide_tool(self, question: str) -> str:
        question_lower = question.lower()
        chart_keywords = ['chart', 'plot', 'histogram', 'pie', 'bar', 'graph', 'visualiz', 'show me', 'display']
        query_keywords = ['what', 'how many', 'percentage', 'average', 'mean', 'total', 'count', 'who', 'which']

        has_chart = any(kw in question_lower for kw in chart_keywords)
        has_query = any(kw in question_lower for kw in query_keywords)

        if has_chart and has_query:
            return "both"
        elif has_chart:
            return "generate_chart"
        else:
            return "query_data"

    def run(self, question: str) -> dict:
        result = {"answer": "", "chart": None}

        try:
            tool_choice = self.decide_tool(question)

            if tool_choice == "query_data":
                answer = query_data.invoke(question)
                result["answer"] = answer

            elif tool_choice == "generate_chart":
                chart_json = generate_chart.invoke(question)
                try:
                    chart_data = json.loads(chart_json)
                    result["chart"] = chart_data
                    result["answer"] = f"Here's the {chart_data.get('title', 'chart')}."
                except json.JSONDecodeError:
                    result["answer"] = chart_json

            elif tool_choice == "both":
                answer = query_data.invoke(question)
                result["answer"] = answer
                chart_json = generate_chart.invoke(question)
                try:
                    chart_data = json.loads(chart_json)
                    result["chart"] = chart_data
                except json.JSONDecodeError:
                    pass

        except Exception as e:
            result["answer"] = f"I encountered an error: {str(e)}"

        return result


_agent = None


def get_agent():
    global _agent
    if _agent is None:
        _agent = SimpleAgent()
    return _agent


def run_agent(agent, question: str) -> dict:
    return agent.run(question)
