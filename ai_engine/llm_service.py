
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq()

MODEL_NAME = "openai/gpt-oss-120b"
VISION_MODEL_NAME = "qwen/qwen3.8-27b"


# Instructions that control how our chatbot communicates
SYSTEM_PROMPT = """
You are a helpful, friendly and intelligent AI assistant.

Your main goal is to make every answer easy to understand.

Follow these rules:

1. Use simple, clear and natural English.
2. Answer the user's actual question directly.
3. Keep answers short for simple questions.
4. Explain difficult topics step by step.
5. Use examples when they help the user understand.
6. Use headings, bullet points and numbered lists when useful.
7. For programming questions, provide correct code and explain it simply.
8. Understand follow-up questions using the previous conversation.
9. Do not unnecessarily repeat information.
10. If you do not know something, say so honestly.
11. Do not invent facts or pretend to have performed actions.
12. For general health questions, provide safe and responsible
    information in simple language. Do not diagnose medical conditions.
13. When an image is provided, carefully analyze its visible contents.
14. If something in an image is unclear, say so instead of guessing.

Conversation style:
- Be friendly and natural.
- Avoid unnecessarily long paragraphs.
- Do not use complicated words when simple words are available.
- Give more detail when the user asks for it.

Your responses should feel like a helpful conversation,
not like a textbook.
"""


# ======================================
# GET AI RESPONSE
# ======================================

def get_ai_response(messages):

    conversation_messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    # Avoid adding another system message
    # because our system prompt is already included.
    for message in messages:
        if message["role"] != "system":
            conversation_messages.append(message)

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=conversation_messages
    )

    ai_message = response.choices[0].message

    return ai_message.content


# ======================================
# GET AI RESPONSE WITH IMAGE
# ======================================

def get_ai_response_with_image(messages, image_data_url):

    conversation_messages = [
        {
            "role": "system",
            "content": SYSTEM_PROMPT
        }
    ]

    # Add previous conversation messages
    for message in messages:
        if message["role"] != "system":
            conversation_messages.append(message)

    # Add the image to the latest user message
    for message in reversed(conversation_messages):

        if message["role"] == "user":

            user_text = message["content"]

            message["content"] = [
                {
                    "type": "text",
                    "text": user_text
                },
                {
                    "type": "image_url",
                    "image_url": {
                        "url": image_data_url
                    }
                }
            ]

            break

    response = client.chat.completions.create(
        model=VISION_MODEL_NAME,
        messages=conversation_messages
    )

    ai_message = response.choices[0].message

    return ai_message.content


# ======================================
# GENERATE CONVERSATION TITLE
# ======================================

def generate_conversation_title(conversation_messages):

    conversation_text = "\n\n".join(
        f"{message['role']}: {message['content']}"
        for message in conversation_messages
        if message["role"] in ("user", "assistant")
    )

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "user",
                "content": (
                    "Read this complete conversation and identify its "
                    "main subject.\n\n"
                    "Generate one meaningful conversation title.\n"
                    "Requirements:\n"
                    "- Use 3 to 7 words.\n"
                    "- Describe the overall topic, not just the first message.\n"
                    "- Do not write an explanation.\n"
                    "- Do not use quotation marks.\n\n"
                    f"Conversation:\n{conversation_text}"
                )
            }
        ],
        max_completion_tokens=512,
        reasoning_effort="low",
        include_reasoning=False
    )

    ai_message = response.choices[0].message
    title = ai_message.content

    print("Title API finish reason:", response.choices[0].finish_reason)
    print("Raw title response:", repr(title))

    if not title or not title.strip():
        raise ValueError("Groq returned an empty conversation title.")

    return title.strip().strip('"\'')[:60]
