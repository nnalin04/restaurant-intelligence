import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Optional
import logging
import os
from datetime import datetime, timedelta
import json

logger = logging.getLogger(__name__)

class RestaurantRAGSystem:
    """RAG system for restaurant intelligence with memory-efficient storage"""
    
    def __init__(self, persist_directory: str = "/app/backend/rag_data"):
        # Initialize ChromaDB with persistence
        self.client = chromadb.Client(Settings(
            chroma_db_impl="duckdb+parquet",
            persist_directory=persist_directory,
            anonymized_telemetry=False
        ))
        
        # Use lightweight sentence transformer for embeddings
        self.embedding_model = SentenceTransformer('all-MiniLM-L6-v2')  # 80MB only
        
        # Create collections
        self.insights_collection = self._get_or_create_collection("restaurant_insights")
        self.patterns_collection = self._get_or_create_collection("expense_patterns")
        self.recommendations_collection = self._get_or_create_collection("recommendations")
        
        logger.info("RAG System initialized successfully")
    
    def _get_or_create_collection(self, name: str):
        """Get or create a ChromaDB collection"""
        try:
            return self.client.get_collection(name=name)
        except:
            return self.client.create_collection(name=name)
    
    def store_insight(self, business_id: str, insight_type: str, content: str, metadata: Dict):
        """Store an insight in the vector database"""
        try:
            doc_id = f"{business_id}_{insight_type}_{datetime.utcnow().isoformat()}"
            
            # Add metadata
            full_metadata = {
                "business_id": business_id,
                "type": insight_type,
                "timestamp": datetime.utcnow().isoformat(),
                **metadata
            }
            
            # Store in appropriate collection
            self.insights_collection.add(
                documents=[content],
                metadatas=[full_metadata],
                ids=[doc_id]
            )
            
            logger.info(f"Stored insight: {insight_type} for business {business_id}")
        except Exception as e:
            logger.error(f"Error storing insight: {e}")
    
    def store_expense_pattern(self, business_id: str, pattern_data: Dict):
        """Store detected expense patterns"""
        try:
            # Create pattern description
            pattern_desc = f"""Business expense pattern detected:
            Category: {pattern_data.get('category', 'Unknown')}
            Average Amount: ₹{pattern_data.get('avg_amount', 0):.2f}
            Frequency: {pattern_data.get('frequency', 'N/A')}
            Trend: {pattern_data.get('trend', 'stable')}
            Time Period: {pattern_data.get('period', 'N/A')}
            """
            
            doc_id = f"{business_id}_pattern_{pattern_data.get('category')}_{datetime.utcnow().isoformat()}"
            
            self.patterns_collection.add(
                documents=[pattern_desc],
                metadatas=[{
                    "business_id": business_id,
                    "category": pattern_data.get('category'),
                    "timestamp": datetime.utcnow().isoformat(),
                    **pattern_data
                }],
                ids=[doc_id]
            )
            
            logger.info(f"Stored expense pattern for {pattern_data.get('category')}")
        except Exception as e:
            logger.error(f"Error storing pattern: {e}")
    
    def store_recommendation(self, business_id: str, recommendation: str, context: Dict):
        """Store AI recommendations for future reference"""
        try:
            doc_id = f"{business_id}_rec_{datetime.utcnow().isoformat()}"
            
            self.recommendations_collection.add(
                documents=[recommendation],
                metadatas=[{
                    "business_id": business_id,
                    "timestamp": datetime.utcnow().isoformat(),
                    **context
                }],
                ids=[doc_id]
            )
            
            logger.info("Stored recommendation")
        except Exception as e:
            logger.error(f"Error storing recommendation: {e}")
    
    def retrieve_relevant_context(self, business_id: str, query: str, limit: int = 5) -> List[Dict]:
        """Retrieve relevant historical context for a query"""
        try:
            # Search across all collections
            results = []
            
            # Search insights
            insights_results = self.insights_collection.query(
                query_texts=[query],
                n_results=limit,
                where={"business_id": business_id}
            )
            
            # Search patterns
            patterns_results = self.patterns_collection.query(
                query_texts=[query],
                n_results=limit,
                where={"business_id": business_id}
            )
            
            # Search recommendations
            recs_results = self.recommendations_collection.query(
                query_texts=[query],
                n_results=limit,
                where={"business_id": business_id}
            )
            
            # Combine results
            for collection_name, collection_results in [
                ("insights", insights_results),
                ("patterns", patterns_results),
                ("recommendations", recs_results)
            ]:
                if collection_results and collection_results['documents']:
                    for i, doc in enumerate(collection_results['documents'][0]):
                        results.append({
                            "source": collection_name,
                            "content": doc,
                            "metadata": collection_results['metadatas'][0][i] if collection_results['metadatas'] else {},
                            "distance": collection_results['distances'][0][i] if collection_results.get('distances') else 1.0
                        })
            
            # Sort by relevance (distance)
            results.sort(key=lambda x: x.get('distance', 1.0))
            
            return results[:limit]
        
        except Exception as e:
            logger.error(f"Error retrieving context: {e}")
            return []
    
    def analyze_and_store_patterns(self, business_id: str, expenses: List[Dict]):
        """Analyze expenses and store patterns for learning"""
        try:
            # Group by category
            category_data = {}
            for expense in expenses:
                if expense['status'] != 'approved':
                    continue
                    
                cat = expense['category']
                if cat not in category_data:
                    category_data[cat] = []
                category_data[cat].append(expense)
            
            # Analyze each category
            for category, cat_expenses in category_data.items():
                if len(cat_expenses) < 2:
                    continue
                
                amounts = [e['amount'] for e in cat_expenses]
                avg_amount = sum(amounts) / len(amounts)
                max_amount = max(amounts)
                min_amount = min(amounts)
                
                # Detect trend
                if len(amounts) >= 3:
                    recent_avg = sum(amounts[-3:]) / 3
                    older_avg = sum(amounts[:-3]) / len(amounts[:-3]) if len(amounts) > 3 else recent_avg
                    
                    if recent_avg > older_avg * 1.1:
                        trend = "increasing"
                    elif recent_avg < older_avg * 0.9:
                        trend = "decreasing"
                    else:
                        trend = "stable"
                else:
                    trend = "stable"
                
                # Store pattern
                pattern_data = {
                    "category": category,
                    "avg_amount": avg_amount,
                    "max_amount": max_amount,
                    "min_amount": min_amount,
                    "frequency": len(cat_expenses),
                    "trend": trend,
                    "period": "last_month"
                }
                
                self.store_expense_pattern(business_id, pattern_data)
                
                # Generate and store insights
                if trend == "increasing" and avg_amount > 5000:
                    insight = f"Alert: {category} expenses are increasing. Average: ₹{avg_amount:.2f}. Consider reviewing this category for cost optimization."
                    self.store_insight(business_id, "cost_alert", insight, {"category": category, "severity": "high"})
                
                if max_amount > avg_amount * 3:
                    insight = f"Anomaly detected in {category}: One transaction (₹{max_amount:.2f}) is significantly higher than average (₹{avg_amount:.2f}). Review for accuracy."
                    self.store_insight(business_id, "anomaly", insight, {"category": category, "severity": "medium"})
            
            logger.info(f"Analyzed and stored patterns for {len(category_data)} categories")
        
        except Exception as e:
            logger.error(f"Error analyzing patterns: {e}")
    
    def get_smart_recommendations(self, business_id: str, query: str, current_data: Dict) -> str:
        """Get smart recommendations using RAG"""
        try:
            # Retrieve relevant historical context
            context_docs = self.retrieve_relevant_context(business_id, query, limit=3)
            
            # Build context string
            context_text = "\n\nHistorical Context:\n"
            for i, doc in enumerate(context_docs, 1):
                context_text += f"{i}. [{doc['source']}] {doc['content']}\n"
            
            return context_text
        
        except Exception as e:
            logger.error(f"Error getting recommendations: {e}")
            return ""
    
    def cleanup_old_data(self, business_id: str, days_to_keep: int = 90):
        """Clean up old data to maintain memory efficiency"""
        try:
            cutoff_date = (datetime.utcnow() - timedelta(days=days_to_keep)).isoformat()
            
            # This is a placeholder - ChromaDB doesn't have direct date-based deletion
            # In production, you'd implement custom logic or periodic full cleanup
            logger.info(f"Cleanup: Data older than {days_to_keep} days would be removed")
        
        except Exception as e:
            logger.error(f"Error during cleanup: {e}")


# Global RAG instance
_rag_system = None

def get_rag_system() -> RestaurantRAGSystem:
    """Get or create RAG system instance"""
    global _rag_system
    if _rag_system is None:
        _rag_system = RestaurantRAGSystem()
    return _rag_system
