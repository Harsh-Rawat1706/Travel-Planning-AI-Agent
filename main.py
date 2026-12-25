import os
from typing import TypedDict , Annotated
import operator

import psycopg
from  langgraph.graph import StateGraph , START,END
from langgraph.checkpoint.postgres import PostgresSaver
from langchain_core.messages import (
    AnyMessage,
    HumanMessage,
    SystemMessage,
    AIMessage
)

from langchain_groq import ChatGroq
from tools.tavily_tool import tavily_search
from tools.flight_tool import search_flights
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.environ.get("DATABASE_URL")
DEFAULT_TRIP_DETAILS = (
    "Create a flexible 7-day sample trip with sightseeing, local experiences, "
    "and activities. Traveler count, dates, and budget were not provided; do not "
    "assume them, and label the itinerary as a sample."
)

llm = ChatGroq(
    model=os.environ.get("LLM_MODEL"),
    api_key=os.environ.get("GROQ_API_KEY")
)


# State
class TravelState(TypedDict):
    messages: Annotated[list[AnyMessage], operator.add]
    user_query: str
    origin: str
    destination: str
    flight_results: str
    hotel_results: str
    source_links: list[dict[str, str]]
    itinerary: str
    llm_calls: int
    

# Flight Agent

def flight_agent(state: TravelState):
    flight_data = search_flights(state["origin"], state["destination"])
    return {
        "flight_results": flight_data,
        "messages": [
            AIMessage(content=f"Flight results fetched")
        ],
        "llm_calls": state.get("llm_calls", 0) + 1
    }
    
# Hotel Agent
def hotel_agent(state: TravelState):
    query = (
        f"Recommended hotels, family-friendly activities, attractions, and "
        f"sightseeing in {state['destination']} for {state['user_query']}"
    )
    research = tavily_search(query)

    return {
        "hotel_results": research["content"],
        "source_links": research["sources"],
        "messages": [
            AIMessage(content="Hotel information fetched")
        ],
        "llm_calls": state.get("llm_calls", 0) + 1
    }


# Itinerary Agent
def itinerary_agent(state: TravelState):

    prompt = f"""
    Create a practical, day-by-day travel itinerary with things to do at the destination.
    Route: {state['origin']} to {state['destination']}
    User Query:
    {state['user_query']}

    Flight Results:
    {state['flight_results']}

    Hotel, attraction, and activity research:
    {state['hotel_results']}

    Include specific activities and places to visit each day, tailored to the
    requested trip length, travelers, and budget. Use the research where relevant.
    The origin and destination above are already provided and confirmed. Do not
    ask the traveler to repeat either location. If optional trip details are
    missing, make reasonable assumptions, label them, and still provide the plan.
    Do not invent flight times, fares, hotel availability, opening hours, or prices.
    Clearly label general recommendations that were not verified by the research.
    """

    response = llm.invoke([
        SystemMessage(content=(
            "You are an expert travel planner. Build a clear day-by-day itinerary "
            "and include memorable activities and places to visit at the destination. "
            "Never ask follow-up questions; use supplied locations and state "
            "reasonable, clearly labeled assumptions for missing optional details."
        )),
        HumanMessage(content=prompt)
    ])

    return {
        "itinerary": response.content,
        "messages": [response],
        "llm_calls": state.get("llm_calls", 0) + 1
    }
    
# Final Response Agent
def final_agent(state: TravelState):

    final_prompt = f"""
    Write the final, polished travel report for the user.
    Route: {state['origin']} to {state['destination']}
    Trip requirements: {state['user_query']}

    Flights:
    {state['flight_results']}

    Destination hotels, attractions, and activities research:
    {state['hotel_results']}

    Draft itinerary:
    {state['itinerary']}

    Organize the report with these sections:
    1. Trip overview and route
    2. Flight and nearest-airport information
    3. Accommodation suggestions
    4. Day-by-day plan, with specific activities and places to visit each day
    5. Local experiences and practical travel tips
    6. Sources and items the traveler should verify

    Preserve useful source URLs from the destination research. Do not invent
    flight schedules, fares, hotel availability, opening hours, or prices. If
    flight or destination search data is missing, say so plainly and distinguish
    general recommendations from verified information.
    The origin and destination above are confirmed user inputs. Do not ask the
    user to provide them again or ask follow-up questions. If optional trip
    details are missing, make reasonable assumptions, label them, and complete
    the report.
    """

    response = llm.invoke([
        SystemMessage(content=(
            "You create accurate, useful travel reports. Do not ask the user "
            "questions; complete the report using the provided route and clearly "
            "labeled assumptions when details are missing."
        )),
        HumanMessage(content=final_prompt)
    ])

    sources = state.get("source_links", [])
    if sources:
        source_lines = "\n".join(
            f"- {source['title']}: <{source['url']}>" for source in sources
        )
    else:
        source_lines = "- No destination research links were returned."

    return {
        "messages": [
            AIMessage(
                content=(
                    f"{response.content.rstrip()}\n\n"
                    f"## Source links\n{source_lines}"
                )
            )
        ],
        "llm_calls": state.get("llm_calls", 0) + 1
    }


graph = StateGraph(TravelState)

graph.add_node("flight_agent", flight_agent)
graph.add_node("hotel_agent", hotel_agent)
graph.add_node("itinerary_agent", itinerary_agent)
graph.add_node("final_agent", final_agent)

graph.add_edge(START, "flight_agent")
graph.add_edge("flight_agent", "hotel_agent")
graph.add_edge("hotel_agent", "itinerary_agent")
graph.add_edge("itinerary_agent", "final_agent")
graph.add_edge("final_agent", END)


# Persistent connection so both CLI and Streamlit can share the compiled app
_conn = psycopg.connect(DATABASE_URL, autocommit=True, prepare_threshold=0)
checkpointer = PostgresSaver(_conn)
checkpointer.setup()

app = graph.compile(checkpointer=checkpointer)


if __name__ == "__main__":
    origin = input("Enter your current city and state/country: ").strip()
    destination = input("Enter your destination city and country: ").strip()
    user_input = input(
        "Optional trip details (duration, travelers, budget, etc.): "
    ).strip() or DEFAULT_TRIP_DETAILS
    config = {
        "configurable": {
            "thread_id": "thread_1"
        }
    }

    result = app.invoke(
        {
            "messages": [
                HumanMessage(content=user_input)
            ],
            "user_query": user_input,
            "origin": origin,
            "destination": destination,
            "flight_results": "",
            "hotel_results": "",
            "source_links": [],
            "itinerary": "",
            "llm_calls": 0
        },
        config=config
    )

    print("\nFINAL RESPONSE:\n")

    for msg in result["messages"]:
        print(msg.content)