import os
from dotenv import load_dotenv
from flask import Flask, render_template

from web.airports_bp import airports_bp
from web.comments_bp import comments_bp
from web.frequencies_bp import frequencies_bp

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "aviation-db-dev-secret")

# Blueprint kayıtları
app.register_blueprint(airports_bp)
app.register_blueprint(frequencies_bp)
app.register_blueprint(comments_bp)


@app.route("/")
def index():
    """Uygulama ana sayfası."""
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)