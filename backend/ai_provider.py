from abc import ABC, abstractmethod
from typing import Optional
import os
from dotenv import load_dotenv
import logging

load_dotenv()

logger = logging.getLogger(__name__)

class AIProvider(ABC):
    """Abstract base class for AI providers - allows easy swapping of AI services"""
    
    @abstractmethod
    async def process_receipt(self, image_base64: str) -> dict:
        """Process a receipt image and extract structured data
        
        Returns:
            dict with keys: amount, vendor, date, category, description, confidence, raw_text
        """
        pass
    
    @abstractmethod
    async def categorize_expense(self, description: str, vendor: Optional[str] = None) -> dict:
        """Categorize an expense based on description and vendor
        
        Returns:
            dict with keys: category, confidence
        """
        pass


class OpenAIProvider(AIProvider):
    """OpenAI GPT-4 Vision implementation for receipt processing"""
    
    def __init__(self):
        self.api_key = os.getenv("EMERGENT_LLM_KEY")
        if not self.api_key:
            logger.warning("EMERGENT_LLM_KEY not found in environment")
    
    async def process_receipt(self, image_base64: str) -> dict:
        """Process receipt using OpenAI GPT-4 Vision"""
        try:
            from emergentintegrations.llm.chat import LlmChat, UserMessage, ImageContent
            
            # Create chat session
            chat = LlmChat(
                api_key=self.api_key,
                session_id="receipt-processing",
                system_message="""You are an expert at reading receipts and invoices. 
                Extract the following information in JSON format:
                - amount: total amount (number only, no currency symbols)
                - vendor: vendor/merchant name
                - date: transaction date (YYYY-MM-DD format)
                - category: expense category (Food, Utilities, Supplies, Transport, Staff, Other)
                - description: brief description of items/services
                - confidence: your confidence score (0-1)
                
                Always respond with valid JSON only."""
            ).with_model("openai", "gpt-5.2")
            
            # Create message with image
            image_content = ImageContent(image_base64=image_base64)
            message = UserMessage(
                text="Extract expense data from this receipt. Respond with JSON only.",
                file_contents=[image_content]
            )
            
            # Get response
            response = await chat.send_message(message)
            
            # Parse JSON response
            import json
            # Remove markdown code blocks if present
            response_text = response.strip()
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            response_text = response_text.strip()
            
            data = json.loads(response_text)
            
            return {
                "amount": data.get("amount"),
                "vendor": data.get("vendor"),
                "date": data.get("date"),
                "category": data.get("category"),
                "description": data.get("description"),
                "confidence": data.get("confidence", 0.8),
                "raw_text": response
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
            from emergentintegrations.llm.chat import LlmChat, UserMessage
            
            chat = LlmChat(
                api_key=self.api_key,
                session_id="expense-categorization",
                system_message="""Categorize expenses into these categories:
                - Food: groceries, vegetables, restaurant supplies
                - Utilities: electricity, water, gas, internet
                - Supplies: cleaning, packaging, disposables
                - Transport: fuel, vehicle maintenance
                - Staff: salaries, wages, benefits
                - Inventory: raw materials, ingredients
                - Other: miscellaneous expenses
                
                Respond with JSON: {"category": "CategoryName", "confidence": 0.9}"""
            ).with_model("openai", "gpt-5.2")
            
            prompt = f"Description: {description}"
            if vendor:
                prompt += f"\nVendor: {vendor}"
            prompt += "\n\nRespond with JSON only."
            
            message = UserMessage(text=prompt)
            response = await chat.send_message(message)
            
            import json
            response_text = response.strip()
            if response_text.startswith("```json"):
                response_text = response_text[7:]
            if response_text.startswith("```"):
                response_text = response_text[3:]
            if response_text.endswith("```"):
                response_text = response_text[:-3]
            response_text = response_text.strip()
            
            data = json.loads(response_text)
            return data
            
        except Exception as e:
            logger.error(f"Error categorizing expense: {e}")
            return {"category": "Other", "confidence": 0.0}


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
            "confidence": 0.95,
            "raw_text": "Mock OCR text from receipt"
        }
    
    async def categorize_expense(self, description: str, vendor: Optional[str] = None) -> dict:
        """Return mock category"""
        return {
            "category": "Food",
            "confidence": 0.9
        }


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
    else:
        raise ValueError(f"Unknown provider type: {provider_type}")
