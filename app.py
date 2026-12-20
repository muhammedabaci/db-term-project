# Author: Muhammed Abacı

import os
from dotenv import load_dotenv
from flask import Flask, render_template

from web.airports_bp import airports_bp
from web.comments_bp import comments_bp
from web.frequencies_bp import frequencies_bp
from web.countries_bp import countries_bp
from web.regions_bp import regions_bp
from web.runways_bp import runways_bp
from web.navaids_bp import navaids_bp

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "aviation-db-dev-secret")

# Blueprint kayıtları
app.register_blueprint(airports_bp)
app.register_blueprint(frequencies_bp)
app.register_blueprint(comments_bp)
app.register_blueprint(countries_bp)
app.register_blueprint(regions_bp)
app.register_blueprint(runways_bp)
app.register_blueprint(navaids_bp)


@app.route("/")
def index():
    """Uygulama ana sayfası."""
    return render_template("index.html")


if __name__ == "__main__":
    app.run(debug=True)
