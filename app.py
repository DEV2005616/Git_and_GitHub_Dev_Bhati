
import os
import json

from flask import Flask, render_template, request, jsonify, redirect, url_for
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

# MongoDB connection
MONGO_URI = os.getenv("MONGO_URI")

client = None
collection = None

if MONGO_URI:
    try:
        client = MongoClient(
            MONGO_URI,
            serverSelectionTimeoutMS=5000
        )
        db = client["FlaskAssignment"]
        collection = db["students"]
    except Exception as e:
        print("MongoDB setup error:", e)


# Task 1: JSON API Route
@app.route("/api")
def api():
    try:
        with open("data.json", "r", encoding="utf-8") as file:
            data = json.load(file)

        return jsonify(data)

    except (FileNotFoundError, json.JSONDecodeError) as e:
        return jsonify({"error": str(e)}), 500


# Task 2: Frontend Form
@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        course = request.form.get("course", "").strip()

        # Validate form
        if not name or not email or not course:
            return render_template(
                "index.html",
                error="Please fill all the fields."
            )

        try:
            if collection is None:
                raise Exception("MongoDB is not configured.")

            # Check MongoDB connection
            client.admin.command("ping")

            # Insert data
            student = {
                "name": name,
                "email": email,
                "course": course
            }

            collection.insert_one(student)

            # Redirect after successful submission
            return redirect(url_for("success"))

        except Exception as e:

            # Display error on same page
            return render_template(
                "index.html",
                error=f"Error submitting data: {str(e)}"
            )

    return render_template("index.html")


# Success Page
@app.route("/success")
def success():
    return render_template("success.html")


if __name__ == "__main__":
    app.run(debug=True)
import os
from flask import request, jsonify
from pymongo import MongoClient

mongo_client = MongoClient(os.getenv("MONGO_URI"))

db = mongo_client["TodoDatabase"]
todo_collection = db["TodoItems"]


@app.route("/submittodoitem", methods=["POST"])
def submit_todo_item():

    data = request.get_json(silent=True) if request.is_json else request.form

    item_name = data.get("itemName")
    item_description = data.get("itemDescription")

    if not item_name or not item_description:
        return jsonify({
            "error": "Both fields are required"
        }), 400

    todo_collection.insert_one({
        "itemName": item_name,
        "itemDescription": item_description
    })

    return jsonify({
        "message": "Todo item saved successfully"
    }), 201