import os
from groq import Groq

# Pass the API key directly
client = Groq(
    api_key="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"
)

chat_completion = client.chat.completions.create(
    messages=[{
        "role": "user",
        "content": "Explain the importance of fast language models",
    }],
    model="llama-3.3-70b-versatile",
)

print(chat_completion.choices[0].message.content)
