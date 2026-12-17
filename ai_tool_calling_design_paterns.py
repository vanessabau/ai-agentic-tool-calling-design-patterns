import json
import display_functions
from dotenv import load_dotenv
_ = load_dotenv()

import aisuite as ai
client = ai.Client()

# Build Tool to get Current Time - Define the function
# The included docstring helps the aisuite define the tool to the LLM

from datetime import datetime

def get_current_time():
    """
    Returns the current time as a string.
    """
    return datetime.now().strftime("%H:%M:%S")

# Turn Function into LLM tool 
"""you can run tools automatically giving them to LLM with max_turns 
or write schema aand handle intermediate parts manually.

Set up response by creating a message structure, 
include the user prompt and dictionary that represents 
the conversation history and each message having a role and content"""

# Message Structure
prompt = "What time is it?"
messages = [
  {
    "role": "user",
    "content": prompt,
  }
]

# Construct the chat completion
""" Make the LLM call for you and return the result
- model: the model that will be used
- messages: the list of messages passed to the LLM
- tools: the list of tools that the LLM has access to
- max_turns: the max amount of messages the LLM will 
be allowed to make. Helps prevent LLM from getting 
into infinite loops and repeat tool callling."""

response = client.chat.completions.create(
  model="openai:gpt-4o",
  messages=messages,
  tools=[get_current_time],
  max_turns=5
)

# See LLM response
print(response.choices[0.message.content

# See response more in depth
display_functions.pretty_print_chat_completion(response)

# Define the tool using the schema, aisuite will expect you to handle the execution
tools = [{
    "type": "function",
    "function": {
        "name": "get_current_time", # <--- Your functions name
        "description": "Returns the current time as a string.", # <--- a description for the LLM
        "parameters": {}
    }
}]

# Define the response
response = client.chat.completions.create(
  model="openai:gpt-4o",
  messages=messages,
  tools=tools
)

# See LLM response
print(json.dumps(response.model_dump(), indent=2, default=str))

# Run the function locally and return it to the LLM and receive the final response
response2 = None

# Create a condition in case tool_calls is in response object
if response.choices[0].message.tool_calls:
    # Pull out the specific tool metadata from the response
    tool_call = response.choices[0].message.tool_calls[0]
    args = json.loads(tool_call.function.arguments)

    # Run the get_current_time function locally if that tool name was called
    if tool_call.function.name == "get_current_time":
        tool_result = get_current_time()

    # Append the result to the messages list
    messages.append(response.choices[0].message)
    messages.append({
        "role": "tool", "tool_call_id": tool_call.id, "content": str(tool_result)
    })

    # Send the list of messages with the newly appended results back to the LLM
    response2 = client.chat.completions.create(
        model="openai:gpt-4o",
        messages=messages,
        tools=tools,
    )

    print(response2.choices[0].message.content)

# DEFINE MORE TOOLS

import requests
import qrcode
from qrcode.image.styledpil import StyledPilImage

def get_weather_from_ip():
  """
  Gets the current high, and low temperature in F for the user's loation and returns it the user
  """
  # Get location coordinates from the IP address
  lat, lon = requests.get('https://ipinfo.io/json').json()['loc'].split(',')
  
  # Set parameters for the weather API call
  params = {
    "latitude"Llat,
  "longitude": lon,
  "current": "temperature_2m",
  "daily": "temperature_2m_max, temperature_2m_min",
  "temperature_unit": "fahrenheit",
  "timezone": "auto"
  }
  
  # Get weather data
  weather_data = requests.get("https://api.open-meteo.com/v1/forecast", params=params).json()
  
  # Format and return the simplified string
  return (
    f"Current: {weather_data['current']['temperature_2m']}°F, "
          f"High: {weather_data['daily']['temperature_2m_max'][0]}°F, "
          f"Low: {weather_data['daily']['temperature_2m_min'][0]}°F"
  )

# Write a text file
def write_text_file(file_path: str, content: str):
  """
    Write a string into a .txt file (overwrites if exists).
    Args:
        file_path (str): Destination path.
        content (str): Text to write.
    Returns:
        str: Path to the written file.
    """
    with open(file_path, "w", encoding="utf-8") as f:
        f.write(content)
    return file_path

# Create a QR code
def generate_qr_code(data: str, filename: str, image_path: str):
    """Generate a QR code image given data and an image path.

    Args:
        data: Text or URL to encode
        filename: Name for the output PNG file (without extension)
        image_path: Path to the image to be used in the QR code
    """
    import os

    # LLMs sometimes wrap paths in quotes/backticks; normalize them.
    image_path = str(image_path).strip().strip("`'\"")
    filename = str(filename).strip().strip("`'\"")
    if filename.lower().endswith(".png"):
        filename = filename[:-4]

    qr = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_H)
    qr.add_data(data)

    if os.path.exists(image_path):
        img = qr.make_image(image_factory=StyledPilImage, embedded_image_path=image_path)
    else:
        # Fall back to a plain QR code if the logo file is not found.
        img = qr.make_image()
    output_file = f"{filename}.png"
    img.save(output_file)

    return f"QR code saved as {output_file} containing: {data[:50]}..."

# Testing - giving the LLM all the tools - letting it choose which to use
prompt = "Can you get the weather for my location?"

response = client.chat.completions.create(
    model="openai:o4-mini",
    messages=[{"role": "user", "content": (
        prompt
    )}],
    tools=[
        get_current_time,
        get_weather_from_ip,
        write_txt_file,
        generate_qr_code
    ],
    max_turns=5
)

display_functions.pretty_print_chat_completion(response)

# Using a different tool
prompt = "Can you make a txt note for me called reminders.txt that reminds me to call Daniel tomorrow at 7PM?"

response = client.chat.completions.create(
    model="openai:o4-mini",
    messages=[{"role": "user", "content": (
        prompt
    )}],
    tools=[
        get_current_time,
        get_weather_from_ip,
        write_txt_file,
        generate_qr_code
    ],
    max_turns=5
)

display_functions.pretty_print_chat_completion(response)

# Open the reminder that the LLM created
with open('reminders.txt', 'r') as file:
    contents = file.read()
    print(contents)

# Create QR Code
prompt = "Can you make a QR code for me using my company's logo that goes to www.deeplearning.ai? The logo is located at `dl_logo.jpg`. You can call it dl_qr_code."

response = client.chat.completions.create(
    model="openai:o4-mini",
    messages=[{"role": "user", "content": (
        prompt
    )}],
    tools=[
        get_current_time,
        get_weather_from_ip,
        write_txt_file,
        generate_qr_code
    ],
    max_turns=5
)

display_functions.pretty_print_chat_completion(response)

# See the QR Code
from IPython.display import Image, display

# Display image directly
Image('dl_qr_code.png')

# USING MULTIPLE TOOLS AT ONCE
prompt = "Can you help me create a qr code that goes to www.deeplearning.ai from the image dl_logo.jpg? Also write me a txt note with the current weather please."

response = client.chat.completions.create(
    model="openai:o4-mini",
    messages=[{"role": "user", "content": (
        prompt
    )}],
    tools=[
        get_weather_from_ip,
        get_current_time,
        write_txt_file,
        generate_qr_code
    ],
    max_turns=10
)

display_functions.pretty_print_chat_completion(response)
