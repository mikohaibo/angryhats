#!/usr/bin/env python3
"""
Six Thinking Hats AI Discussion Script
=====================================

This script implements the Six Thinking Hats methodology using AI agents.
Each agent represents one of the six thinking hats and contributes to a
dynamic discussion from their unique perspective.

Requirements:
- requests library (pip install requests)
- beautifulsoup4 library (pip install beautifulsoup4)
- python-dotenv library (pip install python-dotenv)

Local LLM Setup (choose one):
1. Ollama (recommended): Install from https://ollama.ai/
   - Run: ollama pull llama3.2:1b (lightweight, fast)
   - Or: ollama pull phi3:mini (Microsoft's efficient model)
   - Or: ollama pull gemma2:2b (Google's compact model)

2. Alternative: Create a .env file with OpenAI API key if you prefer:
   OPENAI_API_KEY=your-api-key-here
   LLM_PROVIDER=openai
"""

import os
import sys
import time
import requests
from bs4 import BeautifulSoup
from typing import List, Dict, Optional
import json
import random

try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    print("Please install the python-dotenv library: pip install python-dotenv")
    sys.exit(1)

try:
    from agents import WhiteHatAgent, RedHatAgent, BlackHatAgent, YellowHatAgent, GreenHatAgent, BlueHatAgent
    from agent_config import DISCUSSION_SETTINGS
except ImportError:
    print("Please make sure agents.py and agent_config.py are in the same directory")
    sys.exit(1)

class LLMProvider:
    """Unified interface for different LLM providers"""
    
    def __init__(self):
        self.provider = os.getenv('LLM_PROVIDER', 'ollama').lower()
        self.ollama_url = os.getenv('OLLAMA_URL', 'http://localhost:11434')
        self.model = os.getenv('LLM_MODEL', 'llama3.2:1b')
        
        if self.provider == 'openai':
            try:
                import openai
                self.openai_client = openai.OpenAI(api_key=os.getenv('OPENAI_API_KEY'))
            except ImportError:
                print("OpenAI selected but openai library not installed: pip install openai")
                sys.exit(1)
        
        # Test connection
        if not self._test_connection():
            print(f"Failed to connect to {self.provider}. Please check your setup.")
            sys.exit(1)
    
    def _test_connection(self) -> bool:
        """Test connection to the LLM provider"""
        try:
            if self.provider == 'ollama':
                response = requests.get(f"{self.ollama_url}/api/tags", timeout=5)
                return response.status_code == 200
            elif self.provider == 'openai':
                return bool(os.getenv('OPENAI_API_KEY'))
            return False
        except Exception:
            return False
    
    def generate_response(self, system_prompt: str, user_prompt: str, max_tokens: int = 200, temperature: float = 0.8) -> str:
        """Generate response using the configured LLM provider"""
        try:
            if self.provider == 'ollama':
                return self._generate_ollama_response(system_prompt, user_prompt, max_tokens, temperature)
            elif self.provider == 'openai':
                return self._generate_openai_response(system_prompt, user_prompt, max_tokens, temperature)
            else:
                return "Error: Unknown LLM provider"
        except Exception as e:
            return f"Error generating response: {str(e)}"
    
    def _generate_ollama_response(self, system_prompt: str, user_prompt: str, max_tokens: int, temperature: float) -> str:
        """Generate response using Ollama"""
        prompt = f"{system_prompt}\n\n{user_prompt}"
        
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {
                "temperature": temperature,
                "num_predict": max_tokens
            }
        }
        
        response = requests.post(f"{self.ollama_url}/api/generate", json=payload, timeout=60)
        response.raise_for_status()
        
        result = response.json()
        return result.get('response', '').strip()
    
    def _generate_openai_response(self, system_prompt: str, user_prompt: str, max_tokens: int, temperature: float) -> str:
        """Generate response using OpenAI API"""
        response = self.openai_client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=max_tokens,
            temperature=temperature
        )
        return response.choices[0].message.content.strip()

# Global LLM provider instance
llm_provider = None

def get_llm_provider():
    """Get the global LLM provider instance"""
    global llm_provider
    if llm_provider is None:
        llm_provider = LLMProvider()
    return llm_provider
    
class DynamicSixHatsDiscussion:
    """Class to manage the dynamic Six Thinking Hats discussion"""
    def __init__(self, use_moderator: bool = True):
        self.agents = {
            'white': WhiteHatAgent(),
            'red': RedHatAgent(),
            'black': BlackHatAgent(),
            'yellow': YellowHatAgent(),
            'green': GreenHatAgent(),
        }
        
        self.use_moderator = use_moderator
        if use_moderator:
            self.moderator = BlueHatAgent()
        
        self.discussion_history = []
        self.participant_interactions = {}  # Track who's been talking to whom
        
    def extract_content_from_url(self, url: str) -> str:
        """Extract text content from a URL"""
        try:
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
            }
            response = requests.get(url, headers=headers, timeout=10)
            response.raise_for_status()
            
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Remove script and style elements
            for script in soup(["script", "style"]):
                script.decompose()
            
            # Get text content
            text = soup.get_text()
            
            # Clean up the text
            lines = (line.strip() for line in text.splitlines())
            chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
            text = ' '.join(chunk for chunk in chunks if chunk)
            
            # Limit text length for processing
            return text[:2000] + "..." if len(text) > 2000 else text
            
        except Exception as e:
            return f"Error extracting content from URL: {str(e)}"
    
    def get_next_speakers(self, last_speaker: str = None) -> List[str]:
        """Determine who should speak next based on the conversation flow"""
        if not self.discussion_history:
            # First round - get random participants
            participants = list(self.agents.keys())
            random.shuffle(participants)
            return participants[:DISCUSSION_SETTINGS['min_participants_per_round']]
        
        last_response = self.discussion_history[-1] if self.discussion_history else None
        potential_speakers = []
        
        # Check which agents want to respond to the last comment
        for agent_type, agent in self.agents.items():
            if agent_type != last_speaker and agent.should_respond(last_response, self.discussion_history):
                potential_speakers.append(agent_type)
        
        # If no one wants to respond, pick some random participants
        if not potential_speakers:
            available_agents = [k for k in self.agents.keys() if k != last_speaker]
            potential_speakers = random.sample(
                available_agents, 
                min(DISCUSSION_SETTINGS['min_participants_per_round'], len(available_agents))
            )
        
        # Limit the number of speakers
        max_speakers = DISCUSSION_SETTINGS['max_participants_per_round']
        if len(potential_speakers) > max_speakers:
            potential_speakers = potential_speakers[:max_speakers]
        
        return potential_speakers
    
    def should_moderator_intervene(self) -> bool:
        """Determine if the moderator should step in"""
        if not self.use_moderator or len(self.discussion_history) < 3:
            return False

        # Don't intervene if the last speaker was the moderator
        if self.discussion_history and self.discussion_history[-1]['hat_type'] == 'blue':
            return False

        # Intervene every 4-6 responses, but not right after own intervention
        if len(self.discussion_history) % random.randint(4, 6) == 0:
            return True

        # Intervene if conversation is getting repetitive or stuck, but not right after own intervention
        recent_responses = self.discussion_history[-3:]
        if len(set(r['hat_type'] for r in recent_responses)) <= 2:
            return True

        return False
    
    def start_discussion(self, topic_input: str, max_exchanges: int = 15) -> List[Dict]:
        """Start the dynamic Six Thinking Hats discussion"""
        
        # Check if input is a URL
        if topic_input.startswith('http'):
            print(f"Extracting content from URL: {topic_input}")
            content = self.extract_content_from_url(topic_input)
            topic = f"Article content: {content}"
        else:
            topic = topic_input
        
        self.discussion_history = []
        
        print(f"\n{'='*60}")
        print(f"STARTING DYNAMIC SIX THINKING HATS DISCUSSION")
        print(f"{'='*60}")
        print(f"Topic: {topic_input}")
        print(f"Max exchanges: {max_exchanges}")
        print(f"{'='*60}\n")
        
        # Initial round - get some participants to start
        current_speakers = self.get_next_speakers()
        
        exchange_count = 0
        last_speaker = None
        
        while exchange_count < max_exchanges:
            # Check if moderator should intervene
            if self.should_moderator_intervene():
                print("🔵 MODERATOR STEPS IN:")
                moderator_response = self.moderator.generate_moderation_response(topic, self.discussion_history)
                
                entry = {
                    'exchange': exchange_count + 1,
                    'hat_type': 'blue',
                    'hat_name': 'Moderator',
                    'response': moderator_response,
                    'timestamp': time.time()
                }
                
                self.discussion_history.append(entry)
                print(f"   {moderator_response}\n")
                print("-" * 50)
                
                exchange_count += 1
                time.sleep(DISCUSSION_SETTINGS['sleep_timeout'])
                
                # Get new speakers after moderation
                current_speakers = self.get_next_speakers(last_speaker)
                continue
            
            # Regular participant responses
            if not current_speakers:
                current_speakers = self.get_next_speakers(last_speaker)
            
            # Pick one speaker from the current potential speakers
            speaker = random.choice(current_speakers)
            current_speakers.remove(speaker)
            
            agent = self.agents[speaker]
            
            # Determine what they're responding to
            responding_to = self.discussion_history[-1] if self.discussion_history else None
            
            # Generate response
            response = agent.generate_response(topic, self.discussion_history, responding_to)
            
            entry = {
                'exchange': exchange_count + 1,
                'hat_type': speaker,
                'hat_name': agent.name,
                'response': response,
                'timestamp': time.time(),
                'responding_to': responding_to['hat_name'] if responding_to else None
            }
            
            self.discussion_history.append(entry)
            
            # Display the response
            response_prefix = f"➤ {responding_to['hat_name']}: " if responding_to else ""
            print(f"{self._get_hat_emoji(speaker)} {agent.name.upper()}: {response_prefix}{response}\n")
            
            last_speaker = speaker
            exchange_count += 1
            
            # If no more current speakers, get new ones
            if not current_speakers:
                current_speakers = self.get_next_speakers(last_speaker)
            
            time.sleep(DISCUSSION_SETTINGS['sleep_timeout'])
        
        # # Final summary
        # if self.use_moderator:
        #     final_summary = self.generate_final_summary(topic)
        #     print(f"\n{'='*60}")
        #     print("FINAL SUMMARY")
        #     print(f"{'='*60}")
        #     print(final_summary)
        #     print(f"{'='*60}\n")
        
        return self.discussion_history
    
    def _get_hat_emoji(self, hat_type: str) -> str:
        """Get emoji for each hat type"""
        emojis = {
            'white': '⚪',
            'red': '🔴',
            'black': '⚫',
            'yellow': '🟡',
            'green': '🟢',
            'blue': '🔵'
        }
        return emojis.get(hat_type, '🎩')
    
    def generate_final_summary(self, topic: str) -> str:
        """Generate a final summary of the discussion"""
        summary_prompt = f"""
Based on this dynamic discussion about: {topic}

Discussion flow:
{self._format_history_for_summary()}

Create a final summary that captures:
1. The main viewpoints that emerged
2. Key insights from each perspective
3. Areas where participants agreed or disagreed
4. Most important takeaways
5. Potential next steps or recommendations

Write this like you're summarizing a real meeting for people who weren't there.
Keep it conversational and practical.
"""
        
        try:
            llm = get_llm_provider()
            return llm.generate_response(
                system_prompt=f"You are a skilled facilitator summarizing a Six Thinking Hats discussion.",
                user_prompt=summary_prompt,
                max_tokens=500,
                temperature=0.5
            )
        except Exception as e:
            return f"Error generating summary: {str(e)}"
    
    def _format_history_for_summary(self) -> str:
        """Format discussion history for summary generation"""
        formatted = ""
        for entry in self.discussion_history:
            if entry['hat_type'] != 'blue':  # Exclude moderator from summary input
                responding_to = f" (responding to {entry['responding_to']})" if entry.get('responding_to') else ""
                formatted += f"- {entry['hat_name']}{responding_to}: {entry['response']}\n"
        return formatted
    
    def export_discussion(self, filename: str) -> None:
        """Export discussion to JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump(self.discussion_history, f, indent=2, ensure_ascii=False)
        print(f"Discussion exported to {filename}")

def main():
    """Main function to run the Six Thinking Hats discussion"""
    
    print("Welcome to the Dynamic Six Thinking Hats Discussion System!")
    print("=" * 60)
    
    # Check LLM setup
    try:
        llm = get_llm_provider()
        print(f"Using LLM provider: {llm.provider}")
        if llm.provider == 'ollama':
            print(f"Model: {llm.model}")
        print("")
    except Exception as e:
        print(f"LLM setup error: {e}")
        print("\nPlease ensure you have either:")
        print("1. Ollama installed and running with a model (recommended)")
        print("2. OpenAI API key in .env file")
        sys.exit(1)
    
    # Get input from user
    topic_input = input("Enter your topic or paste a URL: ").strip()
    
    if not topic_input:
        print("Please provide a topic or URL.")
        sys.exit(1)
    
    # Ask about moderator
    use_moderator = input("Use moderator (Blue Hat)? (y/n, default: y): ").strip().lower()
    use_moderator = use_moderator != 'n'
    
    # Ask about number of exchanges
    try:
        max_exchanges = int(input("Maximum number of exchanges (default: 15): ") or "15")
    except ValueError:
        max_exchanges = 15
    
    # Initialize and start discussion
    discussion = DynamicSixHatsDiscussion(use_moderator=use_moderator)
    
    try:
        print(f"\nStarting discussion with {DISCUSSION_SETTINGS['sleep_timeout']}s delays between responses...")
        print("The participants will respond dynamically based on what others say.\n")
        
        history = discussion.start_discussion(topic_input, max_exchanges)
        
        # Ask if user wants to export
        export = input("\nWould you like to export the discussion to a JSON file? (y/n): ").strip().lower()
        if export == 'y':
            filename = input("Enter filename (default: discussion.json): ").strip() or "discussion.json"
            discussion.export_discussion(filename)
        
        print("\nDiscussion completed successfully!")
        print(f"Total exchanges: {len(history)}")
        
    except KeyboardInterrupt:
        print("\nDiscussion interrupted by user.")
    except Exception as e:
        print(f"An error occurred: {str(e)}")

if __name__ == "__main__":
    main()