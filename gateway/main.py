import os
import httpx
from fastapi import FastAPI, Request, BackgroundTasks
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

app = FastAPI()

# Get configurations from environment variables
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
CEVAL_API_URL = os.getenv("CEVAL_API_URL")

# Validate environment variables
if not OPENAI_API_KEY:
    raise ValueError("OPENAI_API_KEY environment variable not found.")
if not CEVAL_API_URL:
    raise ValueError("CEVAL_API_URL environment variable not found.")

# Initialize the OpenAI client
client = OpenAI(api_key=OPENAI_API_KEY)

async def trigger_ceval_evaluation(
    request_data: dict,
    response_data: dict,
):
    """
    Sends the request and response data to the CEval platform for evaluation.
    This runs as a background task and does not block the main response.
    """
    try:
        # Extract the model name, prompt, and response
        model_name = request_data.get("model", "unknown")
        prompt = "".join([m.get("content", "") for m in request_data.get("messages", []) if m.get("role") == "user"])
        response_text = response_data.choices[0].message.content

        # Prepare the payload for the CEval API
        ceval_payload = {
            "prompt": prompt,
            "response": response_text,
            "model_name": model_name,
            "domain": request_data.get("domain", "general"),  # Allow apps to specify a domain
        }

        # Send the evaluation request to the CEval backend
        async with httpx.AsyncClient() as client:
            evaluation_response = await client.post(
                f"{CEVAL_API_URL}/api/v1/evaluate",
                json=ceval_payload,
                timeout=10,  # Set a reasonable timeout
            )
            evaluation_response.raise_for_status()  # Raise an exception for bad status codes
            print(f"Successfully submitted to CEval for evaluation. Run ID: {evaluation_response.json().get('run_id')}")

    except Exception as e:
        # Log any errors that occur during the background evaluation task
        print(f"Error submitting to CEval: {e}")


@app.post("/v1/chat/completions")
async def chat_completion(request: Request, background_tasks: BackgroundTasks):
    """
    Forwards a chat completion request to the OpenAI API and triggers a background
    evaluation task with the CEval platform.
    """
    request_data = await request.json()

    # Forward the request to OpenAI
    response = client.chat.completions.create(**request_data)

    # Add the evaluation task to the background
    background_tasks.add_task(
        trigger_ceval_evaluation, request_data, response
    )

    # Return the OpenAI response to the client immediately
    return response


@app.get("/")
def read_root():
    return {"message": "LLM Gateway is running"}

