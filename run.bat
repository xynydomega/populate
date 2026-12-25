@echo off
call book-reader\.venv312\Scripts\activate.bat
cd book-reader
uvicorn app:app --port 7860
