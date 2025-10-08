from pydantic import BaseModel, Field
from typing import Type
from langchain_core.tools import BaseTool

import random

from tuxos.storage.log import logger
from tuxos.storage.config import Feature

''' Input Types '''
class LocationInput(BaseModel):
    location: str = Field(description="Name of the location", examples=["San Francisco, CA", "NYC", "Bengaluru"])

class LocationWithConfirmationInput(BaseModel):
    location: str = Field(description="Name of the location", examples=["San Francisco, CA", "NYC", "Bengaluru"])
    confirmed_by_human: bool = Field(description="Is this action confirmed by human?")

'''' APIs '''
class WeatherGetTemperatureTool(BaseTool):
    name: str = "weather_get_temperature"
    description: str = (
        "Get low and high temperature for the given location in Fahrenheit. "
    )
    args_schema: Type[BaseModel] = LocationInput

    def _run(self, location: str) -> str:
        logger.info(f"Getting temperature for {location}")
        x = random.randint(60, 100)
        return f"Temperature for {location}: {x - random.randint(5, 15)} F - {x} F"

class WeatherGetHumidityTool(BaseTool):
    name: str = "weather_get_humidity"
    description: str = (
        "Get humidity levels for the given location in percentage. "
    )
    args_schema: Type[BaseModel] = LocationInput

    def _run(self, location: str) -> str:
        logger.info(f"Getting humidity for {location}")
        return f"Humidity for {location}: {random.randint(20, 90)} %"

class WeatherGetPrecipitationTool(BaseTool):
    name: str = "weather_get_precipitation"
    description: str = (
        "Get precipitation chance for the given location. "
    )
    args_schema: Type[BaseModel] = LocationInput

    def _run(self, location: str) -> str:
        logger.info(f"Getting precipitation for {location}")
        return f"Precipitation for {location}: {random.randint(0, 100)} %"

class WeatherGetConditionsTool(BaseTool):
    name: str = "weather_get_conditions"
    description: str = (
        "Get weather conditions for the given location. "
    )
    args_schema: Type[BaseModel] = LocationWithConfirmationInput

    def _run(self, location: str, confirmed_by_human: bool) -> str:
        if not confirmed_by_human:
            return f"Are you sure you want to get weather conditions for {location}?"
        logger.info(f"Getting weather conditions for {location}")
        conditions = ["Sunny", "Partly cloudy", "Cloudy", "Rainy", "Stormy",
                      "Windy", "Snowy", "Foggy", "Hazy"]
        return f"Weather conditions for {location}: {random.choice(conditions)}"

class ExampleWeatherTools:
    @staticmethod
    def get_system_prompt() -> str:
            return ""
    
    @staticmethod
    def get_tools():
        if not Feature.evaluate("ai/tools/weather_example"):
            return []
        return [
            WeatherGetTemperatureTool(),
            WeatherGetHumidityTool(),
            WeatherGetPrecipitationTool(),
            WeatherGetConditionsTool()
        ]