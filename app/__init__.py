import time

from flask import Flask, jsonify, Response, request, g
from prometheus_client import (
    Counter,
    Histogram,
    generate_latest,
    CONTENT_TYPE_LATEST
)

REQUEST_COUNT = Counter(
    "http_requests_total",
    "Total HTTP requests",
    ["method", "endpoint", "status"]
)

REQUEST_LATENCY = Histogram(
    "http_request_duration_seconds",
    "HTTP request duration",
    ["method", "endpoint"]
)


def create_app():
    app = Flask(__name__)

    @app.before_request
    def start_timer():
        g.start_time = time.perf_counter()

    @app.after_request
    def record_metrics(response):
        endpoint = request.endpoint or "unknown"

        REQUEST_COUNT.labels(
            method=request.method,
            endpoint=endpoint,
            status=str(response.status_code)
        ).inc()

        REQUEST_LATENCY.labels(
            method=request.method,
            endpoint=endpoint
        ).observe(time.perf_counter() - g.start_time)

        return response

    @app.route("/", methods=["GET"])
    def index():
        return jsonify({
            "application": "devops-portfolio",
            "version": "1.0.0",
            "message": "Welcome to DevOps Portfolio API"
        })

    @app.route("/health", methods=["GET"])
    def health():
        return jsonify({
            "status": "healthy",
            "application": "devops-portfolio"
        }), 200

    @app.route("/api/info", methods=["GET"])
    def info():
        return jsonify({
            "application": "devops-portfolio",
            "version": "1.0.0",
            "environment": "development"
        })

    @app.route("/metrics", methods=["GET"])
    def metrics():
        return Response(
            generate_latest(),
            mimetype=CONTENT_TYPE_LATEST
        )

    return app


app = create_app()