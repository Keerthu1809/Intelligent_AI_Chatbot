
from database.db_service import create_conversation

conversation_id = create_conversation("My First AI Chat")

if conversation_id:
    print("Conversation ID:", conversation_id)
    print("Test completed successfully!")
else:
    print("Conversation creation failed!")
