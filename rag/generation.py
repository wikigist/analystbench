from dotenv import load_dotenv
from openai import OpenAI
from langsmith.wrappers import wrap_openai

def generate_text(prompt, model="gpt-5.4-mini"):
    load_dotenv()

    client = wrap_openai(OpenAI())

    response = client.responses.create(
        model=model,
        input=prompt,
        max_output_tokens=400,
        store=False
    )

    return response.output_text.strip()