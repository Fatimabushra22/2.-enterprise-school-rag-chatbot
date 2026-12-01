@echo off
title Greenwood School AI Portal Launcher
echo ==================================================
echo Starting Greenwood International School AI System
echo ==================================================

echo [1/2] Starting FastAPI Backend on http://127.0.0.1:8000...
start "FastAPI Server" cmd /k "call venv\Scripts\activate && python -m uvicorn main:app --reload"

echo Waiting 3 seconds for RAG Agent and Vector Store to load...
timeout /t 3 /nobreak >nul

echo [2/2] Starting Streamlit Web Portal on http://localhost:8501...
call venv\Scripts\activate && python -m streamlit run app.py
