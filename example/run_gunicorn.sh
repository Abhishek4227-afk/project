#!/bin/bash
# Run the Flask app with Gunicorn for production

gunicorn -w 4 -b 0.0.0.0:8000 app:app
