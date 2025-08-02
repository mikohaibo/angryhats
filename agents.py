"""
Six Thinking Hats Agents
========================

This module contains the agent classes for the Six Thinking Hats discussion.
"""

import os
import requests
from typing import List, Dict
from agent_config import AGENT_CONFIGS, ROGUE_AGENT_CONFIGS

class SixHatsAgent:
    """Base class for Six Thinking Hats agents"""
    
    def __init__(self, hat_type: str):
        config = ROGUE_AGENT_CONFIGS[hat_type]
        self.hat_type = hat_type
        self.name = config['name']
        self.personality = config['personality']
        self.focus = config['focus']
        self.speaking_style = config['speaking_style']
        self.conversation_history = []
        
    def should_respond(self, last_response: Dict, discussion_history: List[Dict]) -> bool:
        """Determine if this agent should respond to the last comment"""
        if not last_response:
            return False
            
        # Don't respond to yourself
        if last_response['hat_type'] == self.hat_type:
            return False
        
        # Check if the last response contains trigger words or concepts relevant to this hat
        response_text = last_response['response'].lower()
        
        # Hat-specific response triggers
        triggers = self._get_response_triggers()
        
        # Check for trigger words
        for trigger in triggers:
            if trigger in response_text:
                return True
                
        # Check if directly addressed or contradicted
        if self.hat_type in response_text or self.name.lower() in response_text:
            return True
            
        return False
    
    def _get_response_triggers(self) -> List[str]:
        """Get words/phrases that would trigger a response from this agent"""
        triggers = {
            'white': ['fact', 'data', 'evidence', 'proof', 'information', 'study', 'research', 'number', 'statistic'],
            'red': ['feel', 'emotion', 'love', 'hate', 'excited', 'worried', 'scared', 'happy', 'gut', 'intuition'],
            'black': ['risk', 'problem', 'danger', 'concern', 'worry', 'fail', 'wrong', 'mistake', 'issue'],
            'yellow': ['benefit', 'opportunity', 'advantage', 'positive', 'good', 'success', 'win', 'help'],
            'green': ['idea', 'creative', 'alternative', 'different', 'new', 'innovative', 'solution', 'approach'],
            'blue': ['summary', 'focus', 'next', 'decision', 'agree', 'consensus', 'conclusion']
        }
        # triggers = {
        #     'white': ['fakt', 'dane', 'dowód', 'informacja', 'badanie', 'liczba', 'statystyka'],
        #     'red': ['czuję', 'emocja', 'miłość', 'nienawiść', 'podekscytowany', 'zmartwiony', 'przestraszony', 'szczęśliwy', 'intuicja'],
        #     'black': ['ryzyko', 'problem', 'niebezpieczeństwo', 'obawa', 'porażka', 'błąd', 'kwestia'],
        #     'yellow': ['korzyść', 'szansa', 'zaleta', 'pozytyw', 'dobro', 'sukces', 'wygrana', 'pomoc'],
        #     'green': ['pomysł', 'kreatywny', 'alternatywa', 'inny', 'nowy', 'innowacyjny', 'rozwiązanie', 'podejście'],
        #     'blue': ['podsumowanie', 'skupienie', 'następny', 'decyzja', 'zgoda', 'konsensus', 'wniosek']
        # }
        return triggers.get(self.hat_type, [])
    
    def generate_response(self, topic: str, discussion_history: List[Dict], responding_to: Dict = None) -> str:
        """Generate a response based on the agent's thinking hat perspective"""
        
        # Build context from discussion history
        context = self._build_context(discussion_history, responding_to)
        
        # Create the prompt for this specific hat
        prompt = self._create_prompt(topic, context, responding_to)
        
        try:
            # Import here to avoid circular import
            from six_hats_discussion import get_llm_provider
            
            llm = get_llm_provider()
            return llm.generate_response(
                system_prompt=f"{self.personality}\n\nSpeaking style: {self.speaking_style}",
                user_prompt=prompt,
                max_tokens=200,
                temperature=0.8
            )
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    def _build_context(self, discussion_history: List[Dict], responding_to: Dict = None) -> str:
        """Build context from previous discussion points"""
        if not discussion_history:
            return "This is the start of our discussion."
        
        context = "Recent discussion:\n"
        
        # Include last few responses for context
        recent_responses = discussion_history[-4:]
        for entry in recent_responses:
            context += f"- {entry['hat_name']}: {entry['response']}\n"
        
        # If responding to someone specific, highlight that
        if responding_to:
            context += f"\nYou are specifically responding to {responding_to['hat_name']}'s comment: \"{responding_to['response']}\"\n"
        
        return context
    
    def _create_prompt(self, topic: str, context: str, responding_to: Dict = None) -> str:
        """Create a prompt specific to this hat's perspective"""
        
        base_prompt = f"""
Topic: {topic}

{context}

Your role: Focus on {self.focus}

"""
        
        if responding_to:
            base_prompt += f"Respond to what {responding_to['hat_name']} just said, from your perspective as the {self.name}. "
        else:
            base_prompt += f"Share your perspective as the {self.name}. "
        base_prompt += """
Keep it conversational and natural - like you're talking to friends, not giving a lecture. 
Be direct and honest. Stay focused on your hat's perspective but engage with what others are saying.
Keep your response to 2-3 sentences max.
"""
        
        return base_prompt

class WhiteHatAgent(SixHatsAgent):
    def __init__(self):
        super().__init__('white')

class RedHatAgent(SixHatsAgent):
    def __init__(self):
        super().__init__('red')

class BlackHatAgent(SixHatsAgent):
    def __init__(self):
        super().__init__('black')

class YellowHatAgent(SixHatsAgent):
    def __init__(self):
        super().__init__('yellow')

class GreenHatAgent(SixHatsAgent):
    def __init__(self):
        super().__init__('green')

class BlueHatAgent(SixHatsAgent):
    def __init__(self):
        super().__init__('blue')
    
    def generate_moderation_response(self, topic: str, discussion_history: List[Dict]) -> str:
        """Generate a moderation response to guide the discussion"""
        
        context = self._build_context(discussion_history)
        
        prompt = f"""
Topic: {topic}

{context}

As the moderator, help guide this discussion forward. You can:
- Summarize key points that have been made
- Point out areas of agreement or disagreement
- Ask questions to clarify positions
- Suggest what the group should focus on next
- Help resolve conflicts between different perspectives

Keep it brief and helpful. Talk like a good meeting facilitator, not a robot.
"""
        
        try:
            # Import here to avoid circular import
            from six_hats_discussion import get_llm_provider
            
            llm = get_llm_provider()
            return llm.generate_response(
                system_prompt=f"{self.personality}\n\nSpeaking style: {self.speaking_style}",
                user_prompt=prompt,
                max_tokens=250,
                temperature=0.6
            )
        except Exception as e:
            return f"Error generating moderation response: {str(e)}"