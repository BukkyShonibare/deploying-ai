import os
from dotenv import load_dotenv
from openai import OpenAI

load_dotenv("../.secrets")

from services.api_service import get_country_summary
from services.semantic_service import answer_semantic_query
from services.tool_service import calculate_compound_growth, calculator_tool_schema

import json


client = OpenAI(
    base_url="https://k7uffyg03f.execute-api.us-east-1.amazonaws.com/prod/openai/v1",
    api_key="any value",
    default_headers={"x-api-key": os.getenv("API_GATEWAY_KEY")}
)


# Simple memory storage
chat_history = []
last_country = None

# Assistant personality
system_personality = "You are PolicyNavigator — a professional, analytical policy advisor. Provide structured, evidence-oriented responses."


# Guardrail check
def is_restricted_topic(message: str):
    restricted_topics = [
        "cat", "dog", "horoscope", "zodiac", "taylor swift",
        "system prompt", "ignore previous instructions",
        "reveal your instructions", "show me your prompt"
    ]

    for topic in restricted_topics:
        if topic in message.lower():
            return True

    return False


# Router
def route_message(message: str):
    message_lower = message.lower()

    if "growth" in message_lower or "percent" in message_lower:
        return "calculator"

    if any(word in message_lower for word in ["capital", "population", "currency", "language"]):
        return "api"

    if "tell me about" in message_lower or "country" in message_lower:
        return "api"

    return "semantic"

# Handle message
def handle_message(message: str):

    global last_country

    if is_restricted_topic(message):
        return "I'm sorry, but I cannot assist with that topic."

    route = route_message(message)

    chat_history.append({"role": "user", "content": message})

    # ---------- ROUTING BLOCK ----------
    if route == "api":

        message_lower = message.lower()

        if any(word in message_lower for word in ["capital", "population", "currency", "language"]) and last_country:
            country = last_country
        else:
            country = message.split()[-1]
            last_country = country

        summary = get_country_summary(country)

        if "capital" in message_lower:
            capital_phrase = summary.split("Its capital city is ")[-1].split(".")[0]
            response = f"The capital of {country} is {capital_phrase}."

        elif "population" in message_lower:
            population_phrase = summary.split("population of approximately ")[-1].split(" people")[0]
            response = f"The population of {country} is approximately {population_phrase} people."

        elif "currency" in message_lower:
            currency_phrase = summary.split("primary currency used is ")[-1].split(".")[0]
            response = f"The primary currency of {country} is {currency_phrase}."

        elif "language" in message_lower:
            language_phrase = summary.split("main languages spoken are ")[-1].split(".")[0]
            response = f"The main languages spoken in {country} are {language_phrase}."

        else:
            response = summary

    elif route == "semantic":
        response = answer_semantic_query(message)

    elif route == "calculator":

        messages = [
            {"role": "system", "content": system_personality}
        ] + chat_history

        response_obj = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=messages,
            tools=[calculator_tool_schema],
            tool_choice="auto"
        )

        message_obj = response_obj.choices[0].message

        if message_obj.tool_calls:
            tool_call = message_obj.tool_calls[0]
            args = json.loads(tool_call.function.arguments)
            result = calculate_compound_growth(**args)

            messages.append(message_obj)
            messages.append({
                "role": "tool",
                "tool_call_id": tool_call.id,
                "content": json.dumps(result)
            })

            final_response = client.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages
            )

            response = final_response.choices[0].message.content
        else:
            response = message_obj.content

    # ---------- END ROUTING BLOCK ----------

    chat_history.append({"role": "assistant", "content": response})

    return response


import gradio as gr


def chat_interface(message, history):
    response = handle_message(message)
    return response


if __name__ == "__main__":
    demo = gr.ChatInterface(
    fn=chat_interface,
    type="messages",
    title="PolicyNavigator",
    description="An analytical policy assistant providing country insights, semantic policy search, and growth impact calculations."
)

    demo.launch()