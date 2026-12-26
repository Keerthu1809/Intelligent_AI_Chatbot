
from ai_engine.llm_service import get_ai_response

conversation = [
    {
        "role": "system",
        "content": "You are a helpful AI assistant."
    }
]

print("===================================")
print("       INTELLIGENT AI CHATBOT")
print("===================================")
print("Type 'exit' to stop the chatbot.\n")

while True:
    user_message = input("You: ")

    if user_message.lower() == "exit":
        print("AI: Goodbye!")
        break

    if not user_message.strip():
        print("AI: Please enter a message.")
        continue

    try:
        conversation.append({
            "role": "user",
            "content": user_message
        })

        answer = get_ai_response(conversation)

        conversation.append({
            "role": "assistant",
            "content": answer
        })

        print("\nAI:", answer, "\n")

    except Exception as error:
        print("AI: Something went wrong:", error)
