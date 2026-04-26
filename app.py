from flask import Flask, request, jsonify
from flask_cors import CORS
from ibm_watson import AssistantV2
from ibm_cloud_sdk_core.authenticators import IAMAuthenticator
from datetime import datetime
import math

app = Flask(__name__)
CORS(app)

API_KEY = "l-fghl2D6J2MDGWD8mBR-HHjwVxln59MgLIxs72NP_yc"
URL = "https://api.eu-gb.assistant.watson.cloud.ibm.com/instances/e3431abb-31f0-42bd-b5a7-9fcca7655352"
ASSISTANT_ID = "68eef482-ea6d-4068-96a3-c155c71fc1b4"
ENVIRONMENT_ID = "34de6316-e6af-48ca-9cdd-2c0a252d8005"

authenticator = IAMAuthenticator(API_KEY)

assistant = AssistantV2(
    version='2021-06-14',
    authenticator=authenticator
)

assistant.set_service_url(URL)


@app.route("/chat", methods=["POST"])
def chat():
    print("REQUEST METHOD:", request.method)
    try:
        data = request.get_json(force=True)
        user_input = data.get("message", "")
        user_input_lower = user_input.lower().strip()

        # ---------------------
        # Greeting
        # ---------------------
        if user_input_lower in ["hi", "hello", "hey", "hii"]:
            return jsonify({
                "reply": "Hello! How can I help you?",
                "type": "greeting"
            })

        # ---------------------
        # Calculator
        # ---------------------
        if "calculate" in user_input_lower:
            expr = user_input_lower.replace("calculate", "").strip()
            try:
                result = eval(expr, {"__builtins__": None}, {"math": math})
                return jsonify({
                    "reply": f"Result is {result}",
                    "type": "calculator"
                })
            except:
                return jsonify({
                    "reply": "Invalid calculation",
                    "type": "calculator_error"
                })

        # ---------------------
        # Time
        # ---------------------
        if "time" in user_input_lower:
            now = datetime.now().strftime("%H:%M:%S")
            return jsonify({
                "reply": f"Current time is {now}",
                "type": "time"
            })

        # ---------------------
        # Watson Assistant
        # ---------------------
        session = assistant.create_session(
            assistant_id=ASSISTANT_ID,
            environment_id=ENVIRONMENT_ID
        ).get_result()

        session_id = session["session_id"]

        response = assistant.message(
            assistant_id=ASSISTANT_ID,
            session_id=session_id,
            input={
                "message_type": "text",
                "text": user_input
            }
        ).get_result()

        generic = response.get("output", {}).get("generic", [])

        if generic and "text" in generic[0]:
            reply = generic[0]["text"]
        else:
            reply = "I didn't understand that. Can you rephrase?"

        return jsonify({
            "reply": reply,
            "type": "watson"
        })

    except Exception as e:
        return jsonify({
            "reply": f"Error: {str(e)}",
            "type": "error"
        })


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)