FROM python:3.11-slim

WORKDIR /app

# Install MCP
RUN pip install mcp httpx

# Copy the server script
COPY weather_server.py .

# Run the server
CMD ["python", "weather_server.py"]