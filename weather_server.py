import asyncio
import httpx
from mcp.server import Server
from mcp.types import Tool, TextContent
from mcp.server.stdio import stdio_server

# Initialize the MCP server
app = Server("weather-server")

# Define the weather tool
@app.list_tools()
async def list_tools() -> list[Tool]:
    """List available tools."""
    return [
        Tool(
            name="get_weather",
            description="Get current weather for a city using OpenWeatherMap API",
            inputSchema={
                "type": "object",
                "properties": {
                    "city": {
                        "type": "string",
                        "description": "City name (e.g., 'London', 'New York')"
                    },
                    "units": {
                        "type": "string",
                        "description": "Temperature units: 'metric' (Celsius) or 'imperial' (Fahrenheit)",
                        "enum": ["metric", "imperial"],
                        "default": "metric"
                    }
                },
                "required": ["city"]
            }
        )
    ]

@app.call_tool()
async def call_tool(name: str, arguments: dict) -> list[TextContent]:
    """Handle tool calls."""
    if name != "get_weather":
        raise ValueError(f"Unknown tool: {name}")
    
    city = arguments.get("city")
    units = arguments.get("units", "metric")
    
    # Using OpenWeatherMap API (you'll need an API key)
    # For now, we'll use wttr.in which doesn't require a key
    async with httpx.AsyncClient() as client:
        try:
            # wttr.in is a free weather service
            response = await client.get(
                f"https://wttr.in/{city}",
                params={"format": "j1"}
            )
            response.raise_for_status()
            data = response.json()
            
            current = data["current_condition"][0]
            temp_c = current["temp_C"]
            temp_f = current["temp_F"]
            
            if units == "metric":
                temp_display = f"{temp_c}°C"
            else:
                temp_display = f"{temp_f}°F"
            
            weather_desc = current["weatherDesc"][0]["value"]
            humidity = current["humidity"]
            wind_speed = current["windspeedKmph"]
            
            result = f"""Weather in {city}:
Temperature: {temp_display}
Conditions: {weather_desc}
Humidity: {humidity}%
Wind Speed: {wind_speed} km/h"""
            
            return [TextContent(type="text", text=result)]
            
        except Exception as e:
            return [TextContent(type="text", text=f"Error fetching weather: {str(e)}")]

async def main():
    """Run the server using stdio transport."""
    async with stdio_server() as (read_stream, write_stream):
        await app.run(
            read_stream,
            write_stream,
            app.create_initialization_options()
        )

if __name__ == "__main__":
    asyncio.run(main())