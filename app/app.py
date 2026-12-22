import os

from flask import Flask, jsonify

app = Flask(__name__)


@app.get("/")
def index():
    return jsonify(message="Hello from Flask", version=os.getenv("APP_VERSION", "dev"))


@app.get("/healthz")
def healthz():
    return jsonify(status="ok"), 200


@app.get("/square/<int:number>")
def square(number):
    return jsonify(number=number, square=number * number)


def describe(number):
    if number < 0:
        return "negative"
    if number == 0:
        return "zero"
    if number % 2 == 0:
        return "even"
    return "odd"
