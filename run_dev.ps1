Write-Host "Starting Moto Server (Local AWS Simulation) on port 8000..."
Start-Process -NoNewWindow -FilePath ".\venv\Scripts\moto_server.exe" -ArgumentList "-p 8000"
Start-Sleep -Seconds 3

Write-Host "Initializing DynamoDB Tables..."
.\venv\Scripts\python.exe scripts\setup_dynamodb.py

Write-Host "Seeding DynamoDB with Dummy Data..."
.\venv\Scripts\python.exe scripts\seed_data.py

Write-Host "Starting Flask Application..."
.\venv\Scripts\python.exe app.py
