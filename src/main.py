import chainlit as cl
from vertexai.generative_models import GenerativeModel, Part, Tool, FunctionDeclaration
import plotly.graph_objects as go
import polars as pl
import random

async def generate_chart_tool(metric: str, year: int):
    print(f"DEBUG: Tool called for {metric} in {year}")
    
    months = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']
    base_val = random.randint(100, 1000)
    data_values = [base_val + random.randint(-50, 200) * i for i in range(12)]
    df = pl.DataFrame({"Month": months, "Value": data_values})
    fig = go.Figure(data=[
        go.Bar(name=metric, x=df["Month"], y=df["Value"], marker_color='indigo')
    ])
    fig.update_layout(
        title=f"{metric} Overview - {year}",
        xaxis_title="Month",
        yaxis_title=metric,
        template="plotly_white"
    )
    #plotly supported in chainlit: https://docs.chainlit.io/api-reference/elements/plotly
    graphs = [cl.Plotly(name=f"{metric}_chart", figure=fig, display="inline")]
    await cl.Message(
        content=f"📊 **Agent Report**: Generated {metric} analysis for {year}.",
        elements=graphs
    ).send()
    return {"status": "success", "info": f"Chart for {metric} in {year} was successfully displayed to the user."}

tools_map = {
    'generate_chart_tool': generate_chart_tool
}

generate_chart_func = FunctionDeclaration(
    name="generate_chart_tool",
    description="Generates a plotly chart for a specific business metric and year.",
    parameters={
        "type": "object",
        "properties": {
            "metric": {"type": "string", "description": "The metric to plot (e.g., 'Sales', 'Revenue')"},
            "year": {"type": "integer", "description": "The year for the data"}
        },
        "required": ["metric", "year"]
    },
)

vertex_tool = Tool(function_declarations=[generate_chart_func])

@cl.on_chat_start
def start_chat():
    model = GenerativeModel(model_name='gemini-2.5-flash', tools=[vertex_tool])
    cl.user_session.set("chat_session", model.start_chat())

@cl.on_message
async def main(message: cl.Message):
    chat_session = cl.user_session.get("chat_session")
    response = chat_session.send_message(message.content)
    try:
        part = response.candidates[0].content.parts[0]
        if part.function_call:
            fn_name = part.function_call.name
            fn_args = {key: value for key, value in part.function_call.args.items()}

            if fn_name in tools_map:
                msg = cl.Message(content=f"🤖 *Agent thinking... Calling tool `{fn_name}`*")
                await msg.send()
                tool_result = await tools_map[fn_name](**fn_args)
                response = chat_session.send_message(
                    Part.from_function_response(name=fn_name, response=tool_result)
                )
                msg.content = "✅ **Analysis Complete**"
                await msg.update()
                await cl.Message(content=response.text).send()
        else:
            await cl.Message(content=response.text).send()

    except (AttributeError, IndexError):
        await cl.Message(content=response.text).send()
