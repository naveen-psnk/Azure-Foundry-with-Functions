import logging
import os
import azure.functions as func
import json
from azure.core.credentials import AzureKeyCredential
from openai import AzureOpenAI

# === CONFIGURATION ===
OPENAI_ENDPOINT = os.getenv("OPENAI_ENDPOINT")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
OPENAI_API_VERSION = os.getenv("OPENAI_API_VERSION")
OPENAI_DEPLOYMENT = os.getenv("OPENAI_DEPLOYMENT")
print(f"OPENAI_ENDPOINT: {OPENAI_ENDPOINT}")
print(f"OPENAI_API_KEY: {OPENAI_API_KEY }")
print(f"OPENAI_API_VERSION: {OPENAI_API_VERSION}")
print(f"OPENAI_DEPLOYMENT: {OPENAI_DEPLOYMENT}")
gpt_client = AzureOpenAI(
    api_key=OPENAI_API_KEY,
    api_version=OPENAI_API_VERSION,
    azure_endpoint=OPENAI_ENDPOINT,
)

# === PROMPT TEMPLATE ===
GROUNDED_PROMPT = """
You are a friendly assistant."

Query: {query}

"""

def ask_gpt(query: str):
    """Ask GPT model using Azure OpenAI with grounded prompt."""
    prompt = GROUNDED_PROMPT.format(query=query)

    response = gpt_client.chat.completions.create(
        model=OPENAI_DEPLOYMENT,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.2,
        max_tokens=500,
    )

    return response.choices[0].message.content


def main(req: func.HttpRequest) -> func.HttpResponse:
    print("Processing chatbot query.")
    try:
        req_body = req.get_json()
        print(f"Incoming request body: {json.dumps(req_body)}")

        user_query = req_body.get("messages", [{}])[0].get("content", "")
        if not user_query:
            raise ValueError("No user query found in request body.")

        # 2. Ask GPT with grounding
        answer = ask_gpt(user_query)
        print(f"GPT answer: {answer}")

        return func.HttpResponse(
            json.dumps({"choices": [{"message": {"content": answer}}]}),
            mimetype="application/json",
        )

    except Exception as e:
        logging.exception("Error processing request")
        return func.HttpResponse(
            json.dumps({"error": str(e)}),
            status_code=500,
            mimetype="application/json",
        )
    
'''
 Invoke-WebRequest -Uri http://localhost:7071/api/RAG -Method post -Body '{
   "messages": [
     {
       "role": "user",
       "content": "Hello"
     }
   ]
 }
 '

'''