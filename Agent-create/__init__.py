import logging
import azure.functions as func
from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential
from azure.ai.agents.models import CodeInterpreterTool
import os
import json

def main(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("Python HTTP trigger function processed a request.")

    try:
        project_endpoint = os.environ.get("PROJECT_ENDPOINT")
        if not project_endpoint:
            return func.HttpResponse("Missing PROJECT_ENDPOINT in environment.", status_code=500)
 
        project_client = AIProjectClient(
            endpoint=project_endpoint,
            credential=DefaultAzureCredential()
        )
        #need Azure AI user role for func app MI in foundry resource

        code_interpreter = CodeInterpreterTool()

        with project_client:
            agent = project_client.agents.create_agent(
                model="gpt-4.1",
                name="my-math-agent",
                instructions="You are an helpful math assistant",
                tools=code_interpreter.definitions,
            )
            print(f"agent created: {agent.id}")

            thread = project_client.agents.threads.create()
            print(f"thread created: {thread.id}")
            message = project_client.agents.messages.create(
                thread_id=thread.id,
                role="user",
                content="Hi, Solve: 2x + 5 = 30.",
            )

            run = project_client.agents.runs.create_and_process(
                thread_id=thread.id,
                agent_id=agent.id,
                additional_instructions="Please address the user as Cludvin. The user has a premium account",
            )

            messages = project_client.agents.messages.list(thread_id=thread.id)
            output = []
            for msg in messages:
                for part in msg.content:
                    if part.type == "text":
                        output.append(part.text.value)

            project_client.agents.delete_agent(agent.id)
            print(f"agent deleted")

            return func.HttpResponse(json.dumps({"messages": output}), mimetype="application/json")

    except Exception as e:
        logging.error(f"Error: {str(e)}")
        return func.HttpResponse(f"Error: {str(e)}", status_code=500)
