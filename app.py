
import os
import base64
import uuid

from flask import Flask, render_template, request, jsonify, url_for
from werkzeug.utils import secure_filename

from ai_engine.llm_service import (
    get_ai_response,
    get_ai_response_with_image,
    generate_conversation_title
)

from database.db_service import (
    create_conversation,
    save_message,
    get_all_conversations,
    get_conversation_history,
    update_conversation_title,
    rename_conversation,
    delete_conversation
)


app = Flask(__name__)

# Maximum upload size: 10 MB
app.config["MAX_CONTENT_LENGTH"] = 10 * 1024 * 1024

# Image upload folder
UPLOAD_FOLDER = os.path.join(
    app.root_path,
    "static",
    "uploads"
)

os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# Supported image formats
ALLOWED_IMAGE_TYPES = {
    "image/jpeg": ".jpg",
    "image/png": ".png",
    "image/webp": ".webp",
    "image/gif": ".gif"
}


# ======================================
# HOME
# ======================================

@app.route("/")
def home():
    return render_template("chat.html")


# ======================================
# GET ALL CONVERSATIONS
# ======================================

@app.route("/conversations", methods=["GET"])
def conversations():
    return jsonify(get_all_conversations())


# ======================================
# GET CONVERSATION HISTORY
# ======================================

@app.route("/conversation/<int:conversation_id>", methods=["GET"])
def conversation_history(conversation_id):

    messages = get_conversation_history(conversation_id)

    # Add image URLs for displaying saved images
    for message in messages:

        image_path = message.get("image_path")

        if image_path:
            message["image_url"] = url_for(
                "static",
                filename=image_path
            )
        else:
            message["image_url"] = None

    return jsonify(messages)


# ======================================
# RENAME CONVERSATION
# ======================================

@app.route("/rename-conversation/<int:conversation_id>", methods=["POST"])
def rename_chat(conversation_id):

    data = request.get_json(silent=True) or {}

    new_title = data.get("title", "").strip()

    if not new_title:
        return jsonify({
            "error": "Title cannot be empty."
        }), 400

    if len(new_title) > 255:
        return jsonify({
            "error": "Title cannot exceed 255 characters."
        }), 400

    updated = rename_conversation(
        conversation_id,
        new_title
    )

    if not updated:
        return jsonify({
            "error": "Conversation not found or could not be renamed."
        }), 404

    return jsonify({
        "success": True,
        "message": "Conversation renamed successfully.",
        "title": new_title
    })


# ======================================
# DELETE CONVERSATION
# ======================================

@app.route("/delete-conversation/<int:conversation_id>", methods=["DELETE"])
def delete_chat(conversation_id):

    deleted = delete_conversation(conversation_id)

    if not deleted:
        return jsonify({
            "error": "Conversation not found or could not be deleted."
        }), 404

    return jsonify({
        "success": True,
        "message": "Conversation deleted successfully."
    })


# ======================================
# CHAT
# ======================================

@app.route("/chat", methods=["POST"])
def chat():

    image_file = None
    image_path = None
    image_mime_type = None
    image_filename = None
    image_data_url = None

    # Support both JSON requests and image form uploads
    if request.content_type and "multipart/form-data" in request.content_type:

        user_message = request.form.get(
            "message", ""
        ).strip()

        conversation_id = request.form.get(
            "conversation_id"
        )

        image_file = request.files.get("image")

    else:

        data = request.get_json(silent=True) or {}

        user_message = data.get(
            "message", ""
        ).strip()

        conversation_id = data.get(
            "conversation_id"
        )

    # An image can be sent without a question
    if not user_message and not image_file:
        return jsonify({
            "error": "Please enter a message or upload an image."
        }), 400

    if not user_message and image_file:
        user_message = "Please describe and analyze this image."

    try:

        # ======================================
        # VALIDATE AND SAVE IMAGE
        # ======================================

        if image_file and image_file.filename:

            image_filename = secure_filename(
                image_file.filename
            )

            image_mime_type = image_file.mimetype

            if image_mime_type not in ALLOWED_IMAGE_TYPES:
                return jsonify({
                    "error": "Unsupported image format. Please upload JPG, PNG, WEBP or GIF."
                }), 400

            extension = ALLOWED_IMAGE_TYPES[image_mime_type]

            # Generate a unique filename
            stored_filename = (
                str(uuid.uuid4()) + extension
            )

            image_file_bytes = image_file.read()

            if not image_file_bytes:
                return jsonify({
                    "error": "The uploaded image is empty."
                }), 400

            if len(image_file_bytes) > 10 * 1024 * 1024:
                return jsonify({
                    "error": "Image size cannot exceed 10 MB."
                }), 400

            # Save image to static/uploads
            image_full_path = os.path.join(
                UPLOAD_FOLDER,
                stored_filename
            )

            with open(image_full_path, "wb") as image:
                image.write(image_file_bytes)

            # Relative path stored in MySQL
            image_path = "uploads/" + stored_filename

            # Convert image into Base64 data URL
            encoded_image = base64.b64encode(
                image_file_bytes
            ).decode("utf-8")

            image_data_url = (
                f"data:{image_mime_type};base64,{encoded_image}"
            )

        # ======================================
        # CREATE CONVERSATION IF NEEDED
        # ======================================

        if not conversation_id:

            conversation_id = create_conversation(
                "New Chat"
            )

        else:

            try:
                conversation_id = int(conversation_id)
            except (ValueError, TypeError):

                return jsonify({
                    "error": "Invalid conversation ID."
                }), 400

        if not conversation_id:

            return jsonify({
                "error": "Could not create conversation."
            }), 500

        # ======================================
        # GET PREVIOUS MESSAGES
        # ======================================

        previous_messages = get_conversation_history(
            conversation_id
        )

        messages = []

        for message in previous_messages:

            messages.append({
                "role": message["role"],
                "content": message["content"]
            })

        # Add current user message
        messages.append({
            "role": "user",
            "content": user_message
        })

        # ======================================
        # SAVE USER MESSAGE
        # ======================================

        saved = save_message(
            conversation_id,
            "user",
            user_message,
            image_path,
            image_mime_type,
            image_filename
        )

        if not saved:

            return jsonify({
                "error": "Could not save user message."
            }), 500

        # ======================================
        # GENERATE AI RESPONSE
        # ======================================

        if image_data_url:

            print("Processing image with vision model...")

            ai_response = get_ai_response_with_image(
                messages,
                image_data_url
            )

        else:

            print("Processing normal text message...")

            ai_response = get_ai_response(messages)

        # ======================================
        # SAVE AI RESPONSE
        # ======================================

        if not save_message(
            conversation_id,
            "assistant",
            ai_response
        ):

            return jsonify({
                "error": "Could not save AI response."
            }), 500

        # ======================================
        # GENERATE CONVERSATION TITLE
        # ======================================

        try:

            print("\nGenerating conversation title...")

            complete_conversation = get_conversation_history(
                conversation_id
            )

            conversation_title = generate_conversation_title(
                complete_conversation
            )

            print("Generated title:", conversation_title)

            if conversation_title:

                updated = update_conversation_title(
                    conversation_id,
                    conversation_title
                )

                print("Title updated:", updated)

        except Exception as title_error:

            print("Title generation error:", title_error)

        # ======================================
        # RETURN RESPONSE
        # ======================================

        response_data = {
            "conversation_id": conversation_id,
            "response": ai_response,
            "image_url": (
                url_for("static", filename=image_path)
                if image_path else None
            )
        }

        return jsonify(response_data)

    except Exception as error:

        print("Chat error:", error)

        return jsonify({
            "error": "Something went wrong. Please try again."
        }), 500


# ======================================
# HANDLE LARGE FILE UPLOAD
# ======================================

@app.errorhandler(413)
def file_too_large(error):

    return jsonify({
        "error": "Upload is too large. Maximum allowed size is 10 MB."
    }), 413


# ======================================
# RUN APPLICATION
# ======================================

if __name__ == "__main__":
    app.run(debug=True)
