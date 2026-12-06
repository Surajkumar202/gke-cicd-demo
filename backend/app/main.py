from flask import Flask, jsonify

app = Flask(__name__)

# Temporary in-memory sample data.
# We will replace this with PostgreSQL integration in a later step.
EMPLOYEES = [
    {"id": 1, "name": "Asha Rao", "department": "Engineering", "status": "Active"},
    {"id": 2, "name": "Rahul Mehta", "department": "Operations", "status": "Active"},
    {"id": 3, "name": "Neha Sharma", "department": "Finance", "status": "Active"},
]


@app.get("/health")
def health():
    return jsonify({"status": "healthy"}), 200


@app.get("/api/employees")
def get_employees():
    return jsonify(EMPLOYEES), 200


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
