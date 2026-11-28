@echo off
title LEXORIFT Local Dev Server (http://localhost:8080)
echo Starting LEXORIFT local server at http://localhost:8080 ...
start "" "http://localhost:8080"
python -m http.server 8080
