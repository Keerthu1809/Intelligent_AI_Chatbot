from database.db_service import create_conversation, save_message

# Create a new conversation
conversation_id = create_conversation("Message Save Test")

if conversation_id:
    # Save user message
    save_message(
        conversation_id,
        "user",
        "What is Python?"
    )

    # Save AI response
    save_message(
        conversation_id,
        "assistant",
        "Python is a programming language."
    )

    print("Conversation and messages saved successfully!")
else:
    print("Conversation creation failed!")