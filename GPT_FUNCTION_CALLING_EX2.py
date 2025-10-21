"""
GPT_FUNCTION_CALLING_EX2
"""

#!/usr/bin/env python
# coding: utf-8

# In[ ]:





# In[1]:


import time
import os
import json
import openai
from datetime import datetime, timedelta


# In[2]:


from openai import OpenAI
import json

client = OpenAI(api_key="YOUR_API_KEY_HERE")


# In[3]:


def get_flight_info(loc_origin, loc_destination):
    """Get flight information between two locations."""

    # Example output returned from an API or database
    flight_info = {
        "loc_origin": loc_origin,
        "loc_destination": loc_destination,
        "datetime": str(datetime.now() + timedelta(hours=2)),
        "airline": "KLM",
        "flight": "KL643",
    }

    return json.dumps(flight_info)


tools_list = [{
    "type": "function",
    "function": {"name": "get_flight_info",
                 "description": "Get flight information between two locations",
                 "parameters": {"type": "object",
                                "properties": {"loc_origin": {"type": "string",
                                                              "description":"The departure airport, e.g. DUS"},
                                               "loc_destination": {"type":"string",
                                                                    "description":"The destination airport, e.g. HAM"}},
                 "required": ["loc_origin", "loc_destination"]}}}]


# In[ ]:





# In[4]:


assistant = client.beta.assistants.create(
    name = "Asistente",
    instructions = "Eres el asistente personal experto viajes y vuelos internacionales",
    model = "gpt-4-1106-preview",
    tools=tools_list, #OJO AQUI SE AÑADE LOS TOOLS DONDE ESTA NUESTRA FUNCION
)


# In[5]:


thread = client.beta.threads.create()


# In[6]:


message = client.beta.threads.messages.create(thread_id = thread.id,
                                              role = "user",
                                              content = "Por favor entregame los valor de los horarios de vuelos del lugar de origen de Aeropuerto de bruselas al lugar de destino que es el aeropuerto de Charles de gaule en paris",
                                             )


# In[7]:


run = client.beta.threads.runs.create(
    thread_id=thread.id,
    assistant_id=assistant.id,
    instructions="Please address the user as Her Pol."
)

print(run.model_dump_json(indent=4))


# In[8]:


while True:
    # Wait for 5 seconds
    time.sleep(5)

    # Retrieve the run status
    run_status = client.beta.threads.runs.retrieve(
        thread_id=thread.id,
        run_id=run.id
    )
    print(run_status.model_dump_json(indent=4))

    # If run is completed, get messages
    if run_status.status == 'completed':
        messages = client.beta.threads.messages.list(
            thread_id=thread.id
        )

        # Loop through messages and print content based on role
        for msg in messages.data:
            role = msg.role
            content = msg.content[0].text.value
            print(f"{role.capitalize()}: {content}")

        break
    # PARA QUE CHATGPT LLAME A LA FUNCION EL ESTATUS DEBE ESTAR COMO "REQUIRES_ACTION" que es cundo te dice que no puede comletar lo solictado ver ejemplo anterior
    elif run_status.status == 'requires_action':
        print("Function Calling")
        required_actions = run_status.required_action.submit_tool_outputs.model_dump()
        print(required_actions)
        tool_outputs = []
        import json
        for action in required_actions["tool_calls"]:
            func_name = action['function']['name']
            arguments = json.loads(action['function']['arguments'])

            if func_name == "get_flight_info":
                loc_origin = "loc_origin"
                loc_destination= "loc_destination"
                output = get_flight_info(loc_origin, loc_destination)
                tool_outputs.append({
                    "tool_call_id": action['id'],
                    "output": str(output)
                })
            else:
                raise ValueError(f"Unknown function: {func_name}")

        print("Submitting outputs back to the Assistant...")
        client.beta.threads.runs.submit_tool_outputs(
            thread_id=thread.id,
            run_id=run.id,
            tool_outputs=tool_outputs
        )
    else:
        print("Waiting for the Assistant to process...")
        time.sleep(5)



if __name__ == "__main__":
    pass
