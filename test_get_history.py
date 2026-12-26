from database.db_service import get_conversation_history

conversation_id = 2

print("Testing conversation ID:", conversation_id)

messages = get_conversation_history(conversation_id)

print("Retrieved messages:", messages)
print("Number of messages:", len(messages))

if messages:
    for message in messages:
        print(message["role"].upper(), ":", message["content"])
else:
    print("No messages found!")