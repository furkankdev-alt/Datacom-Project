@echo off
start "Receiver" cmd /k python client2.py
timeout /t 2 /nobreak >nul
start "Server" cmd /k python server.py
timeout /t 2 /nobreak >nul
start "Sender" cmd /k python client1.py
