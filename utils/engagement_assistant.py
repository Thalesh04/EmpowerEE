"""
Employee Engagement Assistant - Core Logic
Handles policy search, survey analytics, training recommendations, and sentiment analysis
"""

import re
import json
from collections import Counter
from datetime import datetime
from typing import Dict, List, Any

class EngagementAssistant:
    def __init__(self, data_cache: Dict[str, List]):
        """
        Initialize the Engagement Assistant with data from JSON files
        """
        self.data_cache = data_cache
        self.conversation_context = {}
        
        # Enhanced keyword mapping for better classification
        self.keywords = {
            'policy': [
                'policy', 'policies', 'rule', 'rules', 'regulation', 'procedure', 
                'guideline', 'leave', 'pto', 'remote', 'wfh', 'work from home',
                'conduct', 'code of conduct', 'attendance', 'dress code', 'hr policy'
            ],
            'survey': [
                'survey', 'surveys', 'feedback', 'engagement', 'pulse', 'results',
                'poll', 'questionnaire', 'satisfaction', 'nps', 'dashboard'
            ],
            'training': [
                'training', 'trainings', 'course', 'courses', 'workshop', 'workshops',
                'learning', 'skill', 'skills', 'development', 'leadership', 'certification',
                'upskill', 'reskill', 'webinar', 'seminar'
            ],
            'benefits': [
                'benefit', 'benefits', 'insurance', 'health', 'dental', 'vision',
                '401k', 'retirement', 'pension', 'stipend', 'wellness', 'mental health',
                'eap', 'assistance program', 'gym', 'fitness'
            ],
            'recognition': [
                'kudos', 'recognize', 'recognition', 'appreciate', 'appreciation',
                'shout out', 'praise', 'thank', 'thanks', 'award', 'celebrate'
            ],
            'wellness': [
                'wellness', 'stress', 'anxiety', 'mental', 'health', 'wellbeing',
                'work-life', 'balance', 'burnout', 'meditation', 'mindfulness'
            ]
        }
        
        # Response templates for different scenarios
        self.templates = {
            'greeting': [
                "👋 Hello! I'm your Engagement Assistant. How can I support you today?",
                "🌟 Hi there! Ready to boost engagement? Ask me about policies, training, or recognition!",
                "💼 Welcome! Need help with HR policies, benefits, or wellness resources?"
            ],
            'fallback': [
                "🤔 I understand you're asking about something. Could you be more specific? I specialize in:\n• HR Policies\n• Engagement Surveys\n• Training Programs\n• Benefits & Wellness\n• Peer Recognition",
                "💡 Let me help! Try asking about:\n• 'remote work policy'\n• 'my PTO balance'\n• 'engagement survey results'\n• 'leadership training'\n• 'health benefits'"
            ]
        }
    
    def classify_query(self, query: str) -> str:
        """
        Classify user query into categories using keyword matching and context
        """
        query_lower = query.lower()
        scores = {category: 0 for category in self.keywords.keys()}
        
        # Calculate keyword matches
        for category, words in self.keywords.items():
            for word in words:
                if word in query_lower:
                    scores[category] += 1
                    # Boost score for exact phrase matches
                    if len(word.split()) > 1 and word in query_lower:
                        scores[category] += 1
        
        # Get category with highest score
        max_score = max(scores.values())
        if max_score > 0:
            return max(scores, key=scores.get)
        
        # Check for greetings
        greetings = ['hello', 'hi', 'hey', 'good morning', 'good afternoon', 'greetings']
        if any(g in query_lower for g in greetings):
            return 'greeting'
        
        return 'general'
    
    def search_policies(self, query: str, limit: int = 3) -> List[Dict]:
        """
        Search HR policies based on user query
        """
        query_lower = query.lower()
        results = []
        
        for policy in self.data_cache.get('policies', []):
            relevance_score = 0
            
            # Check title
            if any(word in policy.get('title', '').lower() for word in query_lower.split()):
                relevance_score += 3
            
            # Check content
            if any(word in policy.get('content', '').lower() for word in query_lower.split()):
                relevance_score += 1
            
            # Check category
            if policy.get('category', '').lower() in query_lower:
                relevance_score += 2
            
            if relevance_score > 0:
                results.append({
                    'policy': policy,
                    'score': relevance_score
                })
        
        # Sort by relevance and return top results
        results.sort(key=lambda x: x['score'], reverse=True)
        return [r['policy'] for r in results[:limit]]
    
    def get_survey_stats(self) -> Dict:
        """
        Get comprehensive engagement survey statistics
        """
        surveys = self.data_cache.get('surveys', [])
        
        if not surveys:
            return {
                'total_surveys': 0,
                'total_responses': 0,
                'avg_engagement': 0,
                'trend': 'stable',
                'recent_trends': []
            }
        
        total_responses = sum(s.get('responses', 0) for s in surveys)
        total_score = sum(s.get('avg_score', 0) * s.get('responses', 0) for s in surveys)
        avg_engagement = total_score / total_responses if total_responses > 0 else 0
        
        # Calculate trend
        if len(surveys) >= 2:
            old_avg = surveys[-2].get('avg_score', 0)
            new_avg = surveys[-1].get('avg_score', 0)
            if new_avg > old_avg:
                trend = 'improving'
            elif new_avg < old_avg:
                trend = 'declining'
            else:
                trend = 'stable'
        else:
            trend = 'stable'
        
        return {
            'total_surveys': len(surveys),
            'total_responses': total_responses,
            'avg_engagement': round(avg_engagement, 2),
            'trend': trend,
            'engagement_rate': surveys[-1].get('engagement_rate', 0) if surveys else 0,
            'recent_trends': surveys[-3:] if len(surveys) >= 3 else surveys,
            'top_insights': surveys[-1].get('top_insights', '') if surveys else ''
        }
    
    def find_training(self, query: str, limit: int = 5) -> List[Dict]:
        """
        Find relevant training programs based on user query
        """
        query_lower = query.lower()
        results = []
        
        for training in self.data_cache.get('training', []):
            relevance_score = 0
            
            # Check title
            if any(word in training.get('title', '').lower() for word in query_lower.split()):
                relevance_score += 3
            
            # Check description
            if any(word in training.get('description', '').lower() for word in query_lower.split()):
                relevance_score += 1
            
            # Check level
            if training.get('level', '').lower() in query_lower:
                relevance_score += 2
            
            if relevance_score > 0:
                results.append({
                    'training': training,
                    'score': relevance_score
                })
        
        results.sort(key=lambda x: x['score'], reverse=True)
        return [r['training'] for r in results[:limit]]
    
    def find_benefits(self, query: str) -> List[Dict]:
        """
        Find relevant benefits information
        """
        query_lower = query.lower()
        results = []
        
        for benefit in self.data_cache.get('benefits', []):
            relevance_score = 0
            
            # Check name
            if any(word in benefit.get('name', '').lower() for word in query_lower.split()):
                relevance_score += 3
            
            # Check description
            if any(word in benefit.get('description', '').lower() for word in query_lower.split()):
                relevance_score += 1
            
            if relevance_score > 0:
                results.append(benefit)
        
        return results
    
    def get_personalized_recommendations(self, user_data: Dict) -> List[Dict]:
        """
        Generate personalized recommendations based on user data
        """
        recommendations = []
        
        # Check if user needs training
        if user_data.get('role') in ['Junior', 'Associate']:
            recommendations.append({
                'type': 'training',
                'title': 'Skill Development Program',
                'priority': 'high',
                'message': 'Based on your role, we recommend our skill development workshops'
            })
        
        # Check mood trends
        mood_history = user_data.get('moodHistory', [])
        if mood_history and len(mood_history) >= 3:
            avg_mood = sum(mood_history[-3:]) / 3
            if avg_mood < 6:
                recommendations.append({
                    'type': 'wellness',
                    'title': 'Wellness Check-in',
                    'priority': 'high',
                    'message': 'We noticed you might be feeling stressed. Check out our wellness resources'
                })
        
        return recommendations
    
    def track_conversation(self, user_id: str, query: str, response: str):
        """
        Track conversation history for context-aware responses
        """
        if user_id not in self.conversation_context:
            self.conversation_context[user_id] = []
        
        self.conversation_context[user_id].append({
            'timestamp': datetime.now().isoformat(),
            'query': query,
            'response': response
        })
        
        # Keep only last 20 conversations
        if len(self.conversation_context[user_id]) > 20:
            self.conversation_context[user_id] = self.conversation_context[user_id][-20:]
