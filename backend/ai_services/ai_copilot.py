import json
import re
from datetime import datetime
from typing import List, Dict, Any
import openai
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np

class SupplyChainAICopilot:
    def __init__(self, api_key=None):
        self.api_key = api_key
        self.vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
        self.knowledge_base = []
        self.conversation_history = []
        
    def load_knowledge_base(self, documents):
        """Load supply chain knowledge base"""
        self.knowledge_base = documents
        if documents:
            self.vectorizer.fit([doc['content'] for doc in documents])
    
    def add_to_conversation(self, role, content):
        """Add message to conversation history"""
        self.conversation_history.append({
            'role': role,
            'content': content,
            'timestamp': datetime.now().isoformat()
        })
    
    def retrieve_relevant_context(self, query, top_k=3):
        """Retrieve relevant documents from knowledge base"""
        if not self.knowledge_base:
            return []
        
        # Vectorize query
        query_vector = self.vectorizer.transform([query])
        
        # Vectorize knowledge base
        doc_vectors = self.vectorizer.transform([doc['content'] for doc in self.knowledge_base])
        
        # Calculate similarities
        similarities = cosine_similarity(query_vector, doc_vectors)[0]
        
        # Get top-k most relevant documents
        top_indices = np.argsort(similarities)[-top_k:][::-1]
        
        relevant_docs = []
        for idx in top_indices:
            if similarities[idx] > 0.1:  # Threshold for relevance
                relevant_docs.append({
                    'content': self.knowledge_base[idx]['content'],
                    'source': self.knowledge_base[idx].get('source', 'knowledge_base'),
                    'relevance': float(similarities[idx])
                })
        
        return relevant_docs
    
    def generate_response(self, user_query, context=None):
        """Generate AI response based on query and context"""
        # Retrieve relevant context
        relevant_docs = self.retrieve_relevant_context(user_query)
        
        # Build context string
        context_str = ""
        if relevant_docs:
            context_str = "Relevant Supply Chain Information:\n"
            for i, doc in enumerate(relevant_docs, 1):
                context_str += f"{i}. {doc['content'][:200]}... (Source: {doc['source']})\n"
        
        # Build conversation context
        conversation_context = ""
        if len(self.conversation_history) > 0:
            recent_messages = self.conversation_history[-5:]  # Last 5 messages
            for msg in recent_messages:
                conversation_context += f"{msg['role']}: {msg['content']}\n"
        
        # Build system prompt
        system_prompt = """You are SupplyMind AI, an expert supply chain management assistant. 
        You help users with inventory management, demand forecasting, supplier relationships, 
        logistics optimization, and risk assessment. Provide practical, actionable advice 
        based on supply chain best practices. Always consider:
        - Cost optimization
        - Risk mitigation
        - Efficiency improvements
        - Sustainability
        Be concise but thorough in your responses."""
        
        # Build user prompt
        user_prompt = f"""
        User Query: {user_query}
        
        {context_str}
        
        Recent Conversation:
        {conversation_context}
        
        Please provide a helpful response focusing on supply chain management.
        """
        
        # Generate response (mock implementation for now)
        response = self._mock_ai_response(user_query, relevant_docs)
        
        # Add to conversation history
        self.add_to_conversation('user', user_query)
        self.add_to_conversation('assistant', response)
        
        return {
            'response': response,
            'context_used': relevant_docs,
            'timestamp': datetime.now().isoformat(),
            'confidence': self._calculate_confidence(user_query, relevant_docs)
        }
    
    def _mock_ai_response(self, query, relevant_docs):
        """Mock AI response generation (replace with actual OpenAI API call)"""
        query_lower = query.lower()
        
        # Pattern-based responses
        if any(word in query_lower for word in ['inventory', 'stock', 'stockout']):
            return self._generate_inventory_response(query_lower)
        elif any(word in query_lower for word in ['forecast', 'demand', 'prediction']):
            return self._generate_forecast_response(query_lower)
        elif any(word in query_lower for word in ['supplier', 'vendor', 'procurement']):
            return self._generate_supplier_response(query_lower)
        elif any(word in query_lower for word in ['risk', 'disruption', 'mitigation']):
            return self._generate_risk_response(query_lower)
        elif any(word in query_lower for word in ['cost', 'optimization', 'efficiency']):
            return self._generate_cost_response(query_lower)
        else:
            return self._generate_general_response(query_lower)
    
    def _generate_inventory_response(self, query):
        """Generate inventory management response"""
        if 'optimize' in query or 'improve' in query:
            return """To optimize your inventory management:
            
1. **Implement ABC Analysis**: Classify items by value and frequency
2. **Set Safety Stock Levels**: Calculate based on demand variability
3. **Use EOQ Model**: Economic Order Quantity for cost optimization
4. **Implement Just-in-Time**: Reduce holding costs
5. **Monitor Turnover Rates**: Identify slow-moving items

Would you like me to help calculate specific metrics for your inventory?"""
        
        elif 'stockout' in query or 'shortage' in query:
            return """To prevent stockouts:
            
1. **Increase Safety Stock**: Add buffer for demand variations
2. **Improve Forecasting**: Use historical data and AI predictions
3. **Supplier Reliability**: Diversify suppliers for critical items
4. **Lead Time Management**: Account for supplier delays
5. **Real-time Monitoring**: Set up alerts for low stock levels

I can help analyze your stockout patterns if you provide historical data."""
        
        else:
            return """For effective inventory management:
            
- Track key metrics: turnover rate, days of supply, carrying costs
- Use technology: inventory management software, barcode scanning
- Regular audits: cycle counting to maintain accuracy
- Demand planning: collaborate with sales and marketing
- Supplier integration: share forecasts and inventory data

What specific inventory challenge are you facing?"""
    
    def _generate_forecast_response(self, query):
        """Generate demand forecasting response"""
        return """For accurate demand forecasting:
        
1. **Historical Analysis**: Use 2-3 years of sales data
2. **Seasonal Patterns**: Identify and adjust for seasonality
3. **External Factors**: Consider economic indicators, market trends
4. **Statistical Models**: Implement time series analysis
5. **Machine Learning**: Use AI for pattern recognition

I can help build a forecasting model using your historical data. 
Would you like to start with a basic time series analysis?"""
    
    def _generate_supplier_response(self, query):
        """Generate supplier management response"""
        return """For effective supplier management:
        
1. **Performance Metrics**: Track on-time delivery, quality, cost
2. **Supplier Scorecards**: Regular performance evaluations
3. **Relationship Building**: Strategic partnerships with key suppliers
4. **Risk Diversification**: Multiple suppliers for critical items
5. **Continuous Improvement**: Collaborate on process improvements

I can help create a supplier evaluation framework. What metrics are most important for your business?"""
    
    def _generate_risk_response(self, query):
        """Generate risk management response"""
        return """For supply chain risk management:
        
1. **Risk Assessment**: Identify and prioritize risks
2. **Mitigation Strategies**: Develop contingency plans
3. **Supply Chain Mapping**: Understand dependencies
4. **Monitoring Systems**: Early warning indicators
5. **Business Continuity**: Plan for disruptions

Common risks to monitor:
- Supplier financial stability
- Geopolitical events
- Natural disasters
- Transportation disruptions
- Demand volatility

Would you like help creating a risk assessment matrix?"""
    
    def _generate_cost_response(self, query):
        """Generate cost optimization response"""
        return """For supply chain cost optimization:
        
1. **Total Cost Analysis**: Consider all costs (purchase, holding, ordering)
2. **Process Optimization**: Reduce waste and improve efficiency
3. **Technology Integration**: Automation and digital tools
4. **Supplier Negotiation**: Better terms and bulk discounts
5. **Transportation**: Route optimization and mode selection

Quick wins:
- Consolidate shipments
- Negotiate better payment terms
- Implement vendor-managed inventory
- Use cross-docking facilities

What area of costs would you like to focus on first?"""
    
    def _generate_general_response(self, query):
        """Generate general supply chain response"""
        return """I'm here to help with your supply chain challenges! I can assist with:
        
📦 **Inventory Management**: Optimization, forecasting, stockout prevention
📊 **Demand Planning**: Forecasting models, capacity planning
🤝 **Supplier Management**: Performance evaluation, relationship building
⚠️ **Risk Management**: Assessment, mitigation, business continuity
💰 **Cost Optimization**: Process improvement, technology integration
🚚 **Logistics**: Transportation, warehousing, distribution

What specific supply chain challenge would you like to address today?"""
    
    def _calculate_confidence(self, query, relevant_docs):
        """Calculate confidence score for the response"""
        if not relevant_docs:
            return 0.6  # Default confidence for general responses
        
        # Higher confidence if we found relevant documents
        avg_relevance = np.mean([doc['relevance'] for doc in relevant_docs])
        return min(0.95, 0.6 + avg_relevance * 0.35)
    
    def get_conversation_summary(self):
        """Generate summary of conversation"""
        if not self.conversation_history:
            return "No conversation history yet."
        
        topics = []
        for msg in self.conversation_history:
            if msg['role'] == 'user':
                content = msg['content'].lower()
                if 'inventory' in content:
                    topics.append('inventory management')
                elif 'forecast' in content:
                    topics.append('demand forecasting')
                elif 'supplier' in content:
                    topics.append('supplier management')
                elif 'risk' in content:
                    topics.append('risk assessment')
        
        unique_topics = list(set(topics))
        
        return {
            'topics_discussed': unique_topics,
            'message_count': len(self.conversation_history),
            'duration_minutes': self._calculate_conversation_duration(),
            'next_steps': self._suggest_next_steps(unique_topics)
        }
    
    def _calculate_conversation_duration(self):
        """Calculate conversation duration in minutes"""
        if len(self.conversation_history) < 2:
            return 0
        
        start_time = datetime.fromisoformat(self.conversation_history[0]['timestamp'])
        end_time = datetime.fromisoformat(self.conversation_history[-1]['timestamp'])
        return int((end_time - start_time).total_seconds() / 60)
    
    def _suggest_next_steps(self, topics):
        """Suggest next steps based on discussed topics"""
        suggestions = []
        
        if 'inventory management' in topics:
            suggestions.append("Perform ABC analysis of your inventory")
            suggestions.append("Calculate optimal safety stock levels")
        
        if 'demand forecasting' in topics:
            suggestions.append("Implement time series forecasting model")
            suggestions.append("Set up demand monitoring alerts")
        
        if 'supplier management' in topics:
            suggestions.append("Create supplier performance scorecards")
            suggestions.append("Diversify supplier base for critical items")
        
        if 'risk assessment' in topics:
            suggestions.append("Develop business continuity plan")
            suggestions.append("Set up risk monitoring dashboard")
        
        return suggestions

# Initialize knowledge base with supply chain documents
def initialize_knowledge_base():
    """Initialize with sample supply chain knowledge base"""
    documents = [
        {
            'content': 'Inventory management involves overseeing the ordering, storing, and use of a company\'s inventory. This includes managing raw materials, work-in-progress goods, and finished products.',
            'source': 'Supply Chain Textbook'
        },
        {
            'content': 'Demand forecasting is the process of predicting future customer demand for a product using historical data, market trends, and statistical algorithms.',
            'source': 'Operations Management Guide'
        },
        {
            'content': 'Supplier relationship management focuses on developing and maintaining strong partnerships with suppliers to ensure quality, reliability, and cost-effectiveness.',
            'source': 'Procurement Best Practices'
        },
        {
            'content': 'Supply chain risk management involves identifying, assessing, and mitigating risks that could disrupt the flow of goods and services.',
            'source': 'Risk Management Framework'
        },
        {
            'content': 'Just-in-Time (JIT) inventory is a strategy where materials are ordered and received only as needed in the production process, reducing inventory holding costs.',
            'source': 'Lean Manufacturing Principles'
        }
    ]
    
    return documents
