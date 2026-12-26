
from database.db_connection import get_db_connection


# ======================================
# CREATE CONVERSATION
# ======================================

def create_conversation(title):
    connection = get_db_connection()

    if connection is None:
        return None

    cursor = None

    try:
        cursor = connection.cursor()

        query = """
            INSERT INTO conversations (conversation_title)
            VALUES (%s)
        """

        cursor.execute(query, (title,))
        connection.commit()

        conversation_id = cursor.lastrowid

        print("Conversation created successfully!")
        return conversation_id

    except Exception as error:
        connection.rollback()
        print("Error creating conversation:", error)
        return None

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ======================================
# SAVE MESSAGE
# ======================================

def save_message(
    conversation_id,
    role,
    content,
    image_path=None,
    image_mime_type=None,
    image_filename=None
):
    connection = get_db_connection()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        query = """
            INSERT INTO messages (
                conversation_id,
                role,
                content,
                image_path,
                image_mime_type,
                image_filename
            )
            VALUES (%s, %s, %s, %s, %s, %s)
        """

        cursor.execute(
            query,
            (
                conversation_id,
                role,
                content,
                image_path,
                image_mime_type,
                image_filename
            )
        )

        connection.commit()

        print(f"{role.capitalize()} message saved successfully!")
        return True

    except Exception as error:
        connection.rollback()
        print("Error saving message:", error)
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ======================================
# GET CONVERSATION HISTORY
# ======================================

def get_conversation_history(conversation_id):
    connection = get_db_connection()

    if connection is None:
        return []

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                message_id,
                conversation_id,
                role,
                content,
                image_path,
                image_mime_type,
                image_filename,
                created_at
            FROM messages
            WHERE conversation_id = %s
            ORDER BY created_at ASC, message_id ASC
        """

        cursor.execute(query, (conversation_id,))
        return cursor.fetchall()

    except Exception as error:
        print("Error retrieving conversation:", error)
        return []

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ======================================
# GET ALL CONVERSATIONS
# ======================================

def get_all_conversations():
    connection = get_db_connection()

    if connection is None:
        return []

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT conversation_id, conversation_title, created_at
            FROM conversations
            ORDER BY created_at DESC, conversation_id DESC
        """

        cursor.execute(query)
        return cursor.fetchall()

    except Exception as error:
        print("Error retrieving conversations:", error)
        return []

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ======================================
# UPDATE CONVERSATION TITLE
# ======================================

def update_conversation_title(conversation_id, title):
    connection = get_db_connection()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        query = """
            UPDATE conversations
            SET conversation_title = %s
            WHERE conversation_id = %s
        """

        cursor.execute(query, (title, conversation_id))
        connection.commit()

        return cursor.rowcount >= 0

    except Exception as error:
        connection.rollback()
        print("Error updating title:", error)
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ======================================
# RENAME CONVERSATION
# ======================================

def rename_conversation(conversation_id, new_title):
    return update_conversation_title(conversation_id, new_title)


# ======================================
# DELETE CONVERSATION
# ======================================

def delete_conversation(conversation_id):
    connection = get_db_connection()

    if connection is None:
        return False

    cursor = None

    try:
        cursor = connection.cursor()

        query = """
            DELETE FROM conversations
            WHERE conversation_id = %s
        """

        cursor.execute(query, (conversation_id,))
        connection.commit()

        deleted = cursor.rowcount > 0

        if deleted:
            print("Conversation deleted successfully!")

        return deleted

    except Exception as error:
        connection.rollback()
        print("Error deleting conversation:", error)
        return False

    finally:
        if cursor:
            cursor.close()
        connection.close()
