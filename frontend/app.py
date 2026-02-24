import streamlit as st
import requests
import plotly.express as px
import plotly.graph_objects as go

BACKEND_URL = "http://localhost:8000"

st.set_page_config(
    page_title="Titanic Chat Agent",
    page_icon="🚢",
    layout="wide"
)


def render_chart(chart_data: dict):
    if not chart_data or "error" in chart_data:
        return

    chart_type = chart_data.get("chart_type", "bar")
    title = chart_data.get("title", "Chart")
    x = chart_data.get("x", [])
    y = chart_data.get("y", [])
    x_label = chart_data.get("x_label", "")
    y_label = chart_data.get("y_label", "")

    try:
        if chart_type == "bar":
            fig = px.bar(x=x, y=y, title=title, labels={"x": x_label, "y": y_label})
            fig.update_layout(xaxis_title=x_label, yaxis_title=y_label)
        elif chart_type == "histogram":
            fig = go.Figure(data=[go.Bar(x=x, y=y)])
            fig.update_layout(title=title, xaxis_title=x_label, yaxis_title=y_label)
        elif chart_type == "pie":
            fig = px.pie(names=x, values=y, title=title)
        elif chart_type == "line":
            fig = px.line(x=x, y=y, title=title, labels={"x": x_label, "y": y_label})
            fig.update_layout(xaxis_title=x_label, yaxis_title=y_label)
        else:
            fig = px.bar(x=x, y=y, title=title, labels={"x": x_label, "y": y_label})

        st.plotly_chart(fig, use_container_width=True)
    except Exception as e:
        st.error(f"Error rendering chart: {str(e)}")


def send_message(question: str):
    try:
        response = requests.post(
            f"{BACKEND_URL}/chat",
            json={"question": question},
            timeout=60
        )
        response.raise_for_status()
        return response.json()
    except requests.exceptions.ConnectionError:
        return {"answer": "Error: Cannot connect to backend. Make sure the server is running on http://localhost:8000", "chart": None}
    except requests.exceptions.Timeout:
        return {"answer": "Error: Request timed out. Please try again.", "chart": None}
    except Exception as e:
        return {"answer": f"Error: {str(e)}", "chart": None}


st.title("🚢 Titanic Chat Agent")
st.markdown("Ask questions about the Titanic dataset and get AI-powered insights with visualizations.")

if "messages" not in st.session_state:
    st.session_state.messages = []

for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("chart"):
            render_chart(message["chart"])

if prompt := st.chat_input("Ask a question about the Titanic dataset..."):
    st.session_state.messages.append({"role": "user", "content": prompt})

    with st.chat_message("user"):
        st.markdown(prompt)

    with st.chat_message("assistant"):
        with st.spinner("Thinking..."):
            response = send_message(prompt)

        answer = response.get("answer", "I couldn't process that question.")
        chart = response.get("chart")

        st.markdown(answer)

        if chart:
            render_chart(chart)

        st.session_state.messages.append({
            "role": "assistant",
            "content": answer,
            "chart": chart
        })

with st.sidebar:
    st.header("Example Questions")
    st.markdown("""
    Try asking:
    - What percentage of passengers were male?
    - Show me a histogram of passenger ages
    - What was the average ticket fare?
    - How many passengers embarked from each port?
    - Show me survival rate by class as a bar chart
    - What's the gender split? Show a pie chart
    - How many passengers survived?
    - What was the survival rate by gender?
    """)

    st.divider()

    st.header("About")
    st.markdown("""
    This chat agent uses AI to analyze the Titanic dataset.
    It can answer questions and generate visualizations.

    **Dataset Info:**
    - 891 passenger records
    - Features: Age, Sex, Class, Fare, etc.
    """)

    if st.button("Clear Chat"):
        st.session_state.messages = []
        st.rerun()
