from abc import ABC, abstractmethod
from typing import Optional, Any, Dict
import os
from dotenv import load_dotenv
import logging
import asyncio
import json
import re
import base64

from openai import OpenAI
from google import genai
from google.genai import types

load_dotenv()

logger = logging.getLogger(__name__)

class AIProvider(ABC):
    """Abstract base class for AI providers - allows easy swapping of AI services"""
    
    @abstractmethod
    async def process_receipt(self, image_base64: str) -> dict:
        """Process a receipt image and extract structured data
        
        Returns:
            dict with keys: amount, vendor, date, category, description, line_items,
            subtotal, tax, total, currency, confidence, raw_text
        """
        pass
    
    @abstractmethod
    async def categorize_expense(self, description: str, vendor: Optional[str] = None) -> dict:
        """Categorize an expense based on description and vendor
        
        Returns:
            dict with keys: category, confidence
        """
        pass

    @abstractmethod
    async def generate_text(self, prompt: str, system_message: Optional[str] = None) -> str:
        """Generate a text response from the AI model"""
        pass


class OpenAIProvider(AIProvider):
    """OpenAI Responses API implementation for receipt processing and insights"""
    
    def __init__(self):
        self.api_key = os.getenv("OPENAI_API_KEY") or os.getenv("EMERGENT_LLM_KEY")
        if not self.api_key:
            logger.warning("OPENAI_API_KEY not found in environment")
        self.client = OpenAI(api_key=self.api_key) if self.api_key else None
        self.model = os.getenv("OPENAI_MODEL", "gpt-4.1")
        self.vision_model = os.getenv("OPENAI_VISION_MODEL", self.model)

    async def _run_response(self, **kwargs) -> Any:
        if not self.client:
            raise ValueError("OpenAI API key not configured")
        return await asyncio.to_thread(self.client.responses.create, **kwargs)

    def _extract_text(self, response: Any) -> str:
        if hasattr(response, "output_text") and response.output_text:
            return response.output_text
        output = getattr(response, "output", None) or []
        texts = []
        for item in output:
            item_type = getattr(item, "type", None) or (item.get("type") if isinstance(item, dict) else None)
            if item_type != "message":
                continue
            contents = getattr(item, "content", None) or (item.get("content") if isinstance(item, dict) else [])
            for content in contents:
                content_type = getattr(content, "type", None) or (content.get("type") if isinstance(content, dict) else None)
                if content_type == "output_text":
                    text_value = getattr(content, "text", None) or (content.get("text") if isinstance(content, dict) else "")
                    if text_value:
                        texts.append(text_value)
        return "\n".join(texts).strip()

    def _parse_json(self, text: str) -> Dict[str, Any]:
        cleaned = text.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", cleaned, re.DOTALL)
            if not match:
                raise
            return json.loads(match.group(0))
    
    async def process_receipt(self, image_base64: str) -> dict:
        """Process receipt using OpenAI Responses API with vision input"""
        try:
            system_message = (
                "You are an expert at reading receipts, invoices, and handwritten purchase notes. "
                "The image may be a handwritten list of items with quantities and prices. "
                "Extract the following information in JSON format with these keys only: "
                "amount (number, total if available, otherwise null), vendor, "
                "date (YYYY-MM-DD or null), "
                "category (Food, Utilities, Supplies, Transport, Staff, Inventory, Other), "
                "description (short summary), "
                "line_items (array of {item, quantity, unit, unit_price, total_price}), "
                "subtotal, tax, total, currency, confidence (0-1), raw_text (full transcription). "
                "Use null for missing fields. Always respond with valid JSON only."
            )

            response = await self._run_response(
                model=self.vision_model,
                instructions=system_message,
                input=[
                    {
                        "role": "user",
                        "content": [
                            {"type": "input_text", "text": "Extract expense data from this receipt. Respond with JSON only."},
                            {"type": "input_image", "image_url": f"data:image/jpeg;base64,{image_base64}"},
                        ],
                    }
                ],
                text={"format": {"type": "json_object"}},
            )

            response_text = self._extract_text(response)
            data = self._parse_json(response_text)
            
            return {
                "amount": data.get("amount"),
                "vendor": data.get("vendor"),
                "date": data.get("date"),
                "category": data.get("category"),
                "description": data.get("description"),
                "line_items": data.get("line_items"),
                "subtotal": data.get("subtotal"),
                "tax": data.get("tax"),
                "total": data.get("total"),
                "currency": data.get("currency"),
                "confidence": data.get("confidence", 0.8),
                "raw_text": data.get("raw_text") or response_text
            }
            
        except Exception as e:
            logger.error(f"Error processing receipt with OpenAI: {e}")
            return {
                "amount": None,
                "vendor": None,
                "date": None,
                "category": "Other",
                "description": f"Error processing: {str(e)}",
                "confidence": 0.0,
                "raw_text": None
            }
    
    async def categorize_expense(self, description: str, vendor: Optional[str] = None) -> dict:
        """Categorize expense using OpenAI"""
        try:
            system_message = (
                "Categorize expenses into these categories: "
                "Food (groceries, vegetables, restaurant supplies), "
                "Utilities (electricity, water, gas, internet), "
                "Supplies (cleaning, packaging, disposables), "
                "Transport (fuel, vehicle maintenance), "
                "Staff (salaries, wages, benefits), "
                "Inventory (raw materials, ingredients), "
                "Other (miscellaneous). "
                "Respond with JSON: {\"category\": \"CategoryName\", \"confidence\": 0.9}."
            )

            prompt = f"Description: {description}"
            if vendor:
                prompt += f"\nVendor: {vendor}"
            prompt += "\nRespond with JSON only."

            response = await self._run_response(
                model=self.model,
                instructions=system_message,
                input=prompt,
            )

            response_text = self._extract_text(response)
            data = self._parse_json(response_text)
            return data
            
        except Exception as e:
            logger.error(f"Error categorizing expense: {e}")
            return {"category": "Other", "confidence": 0.0}

    async def generate_text(self, prompt: str, system_message: Optional[str] = None) -> str:
        """Generate text using OpenAI Responses API"""
        response = await self._run_response(
            model=self.model,
            instructions=system_message,
            input=prompt,
        )
        return self._extract_text(response) or "I'm sorry, I couldn't generate a response."


class GeminiProvider(AIProvider):
    """Google Gemini (GenAI SDK) implementation for receipt processing and insights"""

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
        if self.api_key:
            self.client = genai.Client(api_key=self.api_key)
        else:
            self.client = genai.Client()
        self.model = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
        self.vision_model = os.getenv("GEMINI_VISION_MODEL", self.model)

    async def _generate(self, **kwargs) -> Any:
        if hasattr(self.client, "aio"):
            return await self.client.aio.models.generate_content(**kwargs)
        return await asyncio.to_thread(self.client.models.generate_content, **kwargs)

    def _parse_json(self, text: str) -> Dict[str, Any]:
        cleaned = text.strip()
        if cleaned.startswith("```json"):
            cleaned = cleaned[7:]
        if cleaned.startswith("```"):
            cleaned = cleaned[3:]
        if cleaned.endswith("```"):
            cleaned = cleaned[:-3]
        cleaned = cleaned.strip()
        try:
            return json.loads(cleaned)
        except json.JSONDecodeError:
            match = re.search(r"\{.*\}", cleaned, re.DOTALL)
            if not match:
                raise
            return json.loads(match.group(0))

    async def process_receipt(self, image_base64: str) -> dict:
        """Process receipt using Gemini multimodal input"""
        try:
            system_message = (
                "You are an expert at reading receipts, invoices, and handwritten purchase notes. "
                "The image may be a handwritten list of items with quantities and prices. "
                "Extract the following information in JSON format with these keys only: "
                "amount (number, total if available, otherwise null), vendor, "
                "date (YYYY-MM-DD or null), "
                "category (Food, Utilities, Supplies, Transport, Staff, Inventory, Other), "
                "description (short summary), "
                "line_items (array of {item, quantity, unit, unit_price, total_price}), "
                "subtotal, tax, total, currency, confidence (0-1), raw_text (full transcription). "
                "Use null for missing fields. Always respond with valid JSON only."
            )

            image_bytes = base64.b64decode(image_base64)
            response = await self._generate(
                model=self.vision_model,
                contents=[
                    "Extract expense data from this receipt. Respond with JSON only.",
                    types.Part.from_bytes(data=image_bytes, mime_type="image/jpeg"),
                ],
                config=types.GenerateContentConfig(
                    system_instruction=system_message,
                    response_mime_type="application/json",
                ),
            )

            response_text = response.text or ""
            data = self._parse_json(response_text)

            return {
                "amount": data.get("amount"),
                "vendor": data.get("vendor"),
                "date": data.get("date"),
                "category": data.get("category"),
                "description": data.get("description"),
                "line_items": data.get("line_items"),
                "subtotal": data.get("subtotal"),
                "tax": data.get("tax"),
                "total": data.get("total"),
                "currency": data.get("currency"),
                "confidence": data.get("confidence", 0.8),
                "raw_text": data.get("raw_text") or response_text
            }
        except Exception as e:
            logger.error(f"Error processing receipt with Gemini: {e}")
            return {
                "amount": None,
                "vendor": None,
                "date": None,
                "category": "Other",
                "description": f"Error processing: {str(e)}",
                "confidence": 0.0,
                "raw_text": None
            }

    async def categorize_expense(self, description: str, vendor: Optional[str] = None) -> dict:
        """Categorize expense using Gemini"""
        try:
            system_message = (
                "Categorize expenses into these categories: "
                "Food (groceries, vegetables, restaurant supplies), "
                "Utilities (electricity, water, gas, internet), "
                "Supplies (cleaning, packaging, disposables), "
                "Transport (fuel, vehicle maintenance), "
                "Staff (salaries, wages, benefits), "
                "Inventory (raw materials, ingredients), "
                "Other (miscellaneous). "
                "Respond with JSON: {\"category\": \"CategoryName\", \"confidence\": 0.9}."
            )

            prompt = f"Description: {description}"
            if vendor:
                prompt += f"\nVendor: {vendor}"
            prompt += "\nRespond with JSON only."

            response = await self._generate(
                model=self.model,
                contents=prompt,
                config=types.GenerateContentConfig(system_instruction=system_message),
            )

            response_text = response.text or ""
            return self._parse_json(response_text)
        except Exception as e:
            logger.error(f"Error categorizing expense with Gemini: {e}")
            return {"category": "Other", "confidence": 0.0}

    async def generate_text(self, prompt: str, system_message: Optional[str] = None) -> str:
        kwargs = {
            "model": self.model,
            "contents": prompt,
        }
        if system_message:
            kwargs["config"] = types.GenerateContentConfig(system_instruction=system_message)
        response = await self._generate(**kwargs)
        return response.text or "I'm sorry, I couldn't generate a response."


class MockAIProvider(AIProvider):
    """Mock AI provider for testing without API calls"""
    
    async def process_receipt(self, image_base64: str) -> dict:
        """Return mock receipt data"""
        return {
            "amount": 1250.50,
            "vendor": "Mock Vendor",
            "date": "2024-01-15",
            "category": "Food",
            "description": "Mock receipt processing - groceries and supplies",
            "line_items": [
                {"item": "Potato", "quantity": 1.0, "unit": "kg", "unit_price": 30.0, "total_price": 30.0},
                {"item": "Onion", "quantity": 2.0, "unit": "kg", "unit_price": 25.0, "total_price": 50.0},
            ],
            "subtotal": 80.0,
            "tax": 0.0,
            "total": 80.0,
            "currency": "INR",
            "confidence": 0.95,
            "raw_text": "Potato 1kg 30\nOnion 2kg 25\nDate 2024-01-15"
        }
    
    async def categorize_expense(self, description: str, vendor: Optional[str] = None) -> dict:
        """Return mock category"""
        return {
            "category": "Food",
            "confidence": 0.9
        }

    async def generate_text(self, prompt: str, system_message: Optional[str] = None) -> str:
        return "Mock response: insights are unavailable in mock mode."


# Factory function to get AI provider
def get_ai_provider(provider_type: str = "openai") -> AIProvider:
    """Factory function to get AI provider instance
    
    Args:
        provider_type: 'openai' or 'mock'
    
    Returns:
        AIProvider instance
    """
    if provider_type == "mock":
        return MockAIProvider()
    elif provider_type == "openai":
        return OpenAIProvider()
    elif provider_type in ("gemini", "google"):
        return GeminiProvider()
    else:
        raise ValueError(f"Unknown provider type: {provider_type}")
