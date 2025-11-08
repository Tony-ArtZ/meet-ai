"""Advanced profile analyzer for creating comprehensive virtual profiles."""
import google.generativeai as genai
from typing import Dict, List, Optional
import re
from src.config import Config


class ProfileAnalyzer:
    """
    Create comprehensive virtual profiles including:
    - Personality analysis
    - Communication style
    - Interests and dislikes
    - Social media presence analysis
    - Professional persona
    - Potential conversation topics
    """
    
    def __init__(self):
        """Initialize profile analyzer with Gemini."""
        genai.configure(api_key=Config.GEMINI_API_KEY)
        self.model = genai.GenerativeModel(Config.GEMINI_MODEL)
    
    def analyze_comprehensive_profile(self, raw_data: Dict[str, any]) -> Dict[str, any]:
        """
        Create comprehensive virtual profile from raw scraped data.
        
        Args:
            raw_data: Dictionary containing:
                - linkedin_data: LinkedIn profile information
                - web_data: List of web scraping results
                - social_media: Social media data (if available)
                - name: Person's name
                
        Returns:
            Comprehensive profile dictionary
        """
        profile = {
            'name': raw_data.get('name', 'Unknown'),
            'professional_summary': {},
            'personality_traits': {},
            'communication_style': {},
            'interests': {},
            'social_presence': {},
            'conversation_topics': [],
            'do_not_mention': [],
            'rapport_building_tips': []
        }
        
        # Analyze professional identity
        profile['professional_summary'] = self._analyze_professional_identity(raw_data)
        
        # Analyze personality from online presence
        profile['personality_traits'] = self._infer_personality(raw_data)
        
        # Analyze communication style
        profile['communication_style'] = self._analyze_communication_style(raw_data)
        
        # Extract interests and dislikes
        interests_dislikes = self._extract_interests_dislikes(raw_data)
        profile['interests'] = interests_dislikes['interests']
        profile['dislikes'] = interests_dislikes['dislikes']
        
        # Analyze social media presence
        profile['social_presence'] = self._analyze_social_presence(raw_data)
        
        # Generate conversation topics
        profile['conversation_topics'] = self._generate_conversation_topics(raw_data)
        
        # Generate rapport building tips
        profile['rapport_building_tips'] = self._generate_rapport_tips(profile)
        
        return profile
    
    def _analyze_professional_identity(self, raw_data: Dict) -> Dict:
        """Analyze professional identity and career trajectory."""
        linkedin = raw_data.get('linkedin_data', {})
        web_results = raw_data.get('web_data', [])
        
        # Compile professional text
        prof_text = f"""
Name: {raw_data.get('name')}
Headline: {linkedin.get('headline', 'N/A')}
About: {linkedin.get('about', 'N/A')}
Experience: {', '.join(linkedin.get('experience', []))}
Education: {', '.join(linkedin.get('education', []))}
Skills: {', '.join(linkedin.get('skills', []))}
        """
        
        # Add web content
        for web in web_results:
            if web.get('success'):
                prof_text += f"\n{web.get('text_content', '')[:500]}"
        
        prompt = f"""Analyze this professional profile and provide insights:

{prof_text}

Provide a JSON-formatted analysis with:
1. current_role: Their current position/role
2. career_stage: (early-career/mid-career/senior/executive)
3. expertise_areas: List of 3-5 main expertise areas
4. career_trajectory: Brief description of career path
5. professional_goals: Inferred professional goals/ambitions
6. industry_influence: Level of influence (emerging/established/thought-leader)

Return ONLY valid JSON, no markdown formatting."""
        
        try:
            response = self.model.generate_content(prompt)
            text = response.text.strip()
            # Remove markdown code blocks if present
            text = re.sub(r'```json\s*|\s*```', '', text)
            
            import json
            return json.loads(text)
        except Exception as e:
            print(f"Error analyzing professional identity: {e}")
            return {
                'current_role': linkedin.get('headline', 'Unknown'),
                'career_stage': 'unknown',
                'expertise_areas': linkedin.get('skills', [])[:3],
                'career_trajectory': 'Unable to determine',
                'professional_goals': 'Unknown',
                'industry_influence': 'unknown'
            }
    
    def _infer_personality(self, raw_data: Dict) -> Dict:
        """Infer personality traits from online presence."""
        linkedin = raw_data.get('linkedin_data', {})
        web_results = raw_data.get('web_data', [])
        
        # Compile text for analysis
        text_content = f"""
About: {linkedin.get('about', '')}
Headline: {linkedin.get('headline', '')}
        """
        
        for web in web_results[:3]:
            if web.get('success'):
                text_content += f"\n{web.get('text_content', '')[:300]}"
        
        prompt = f"""Based on this person's online presence, infer their personality traits:

{text_content}

Analyze how they present themselves online and provide a JSON response with:
1. big_five: {{
   "openness": (1-10 scale with reasoning),
   "conscientiousness": (1-10 scale with reasoning),
   "extraversion": (1-10 scale with reasoning),
   "agreeableness": (1-10 scale with reasoning),
   "neuroticism": (1-10 scale with reasoning)
}}
2. communication_preferences: ["direct/indirect", "formal/casual", "detailed/concise"]
3. work_style: "collaborative/independent/balanced"
4. decision_making: "analytical/intuitive/balanced"
5. energy_level: "high/moderate/calm"
6. red_flags: Any concerning patterns (empty list if none)

Return ONLY valid JSON."""
        
        try:
            response = self.model.generate_content(prompt)
            text = response.text.strip()
            text = re.sub(r'```json\s*|\s*```', '', text)
            
            import json
            return json.loads(text)
        except Exception as e:
            print(f"Error inferring personality: {e}")
            return {
                'big_five': {
                    'openness': {'score': 5, 'reasoning': 'Insufficient data'},
                    'conscientiousness': {'score': 5, 'reasoning': 'Insufficient data'},
                    'extraversion': {'score': 5, 'reasoning': 'Insufficient data'},
                    'agreeableness': {'score': 5, 'reasoning': 'Insufficient data'},
                    'neuroticism': {'score': 5, 'reasoning': 'Insufficient data'}
                },
                'communication_preferences': ['balanced'],
                'work_style': 'unknown',
                'decision_making': 'unknown',
                'energy_level': 'unknown',
                'red_flags': []
            }
    
    def _analyze_communication_style(self, raw_data: Dict) -> Dict:
        """Analyze how the person communicates."""
        linkedin = raw_data.get('linkedin_data', {})
        
        about_text = linkedin.get('about', '')
        headline = linkedin.get('headline', '')
        
        prompt = f"""Analyze the communication style from this text:

Headline: {headline}
About: {about_text}

Provide JSON analysis:
1. tone: "formal/professional/casual/creative"
2. language_complexity: "simple/moderate/complex"
3. self_presentation: "humble/confident/boastful/balanced"
4. buzzword_usage: (1-10 scale) how much they use industry buzzwords
5. storytelling_style: "data-driven/narrative/mixed"
6. likely_response_style: How they likely respond in meetings
7. pet_peeves: Inferred communication pet peeves

Return ONLY valid JSON."""
        
        try:
            response = self.model.generate_content(prompt)
            text = response.text.strip()
            text = re.sub(r'```json\s*|\s*```', '', text)
            
            import json
            return json.loads(text)
        except Exception as e:
            print(f"Error analyzing communication: {e}")
            return {
                'tone': 'professional',
                'language_complexity': 'moderate',
                'self_presentation': 'balanced',
                'buzzword_usage': 5,
                'storytelling_style': 'mixed',
                'likely_response_style': 'Unknown',
                'pet_peeves': []
            }
    
    def _extract_interests_dislikes(self, raw_data: Dict) -> Dict:
        """Extract interests and potential dislikes."""
        linkedin = raw_data.get('linkedin_data', {})
        web_results = raw_data.get('web_data', [])
        
        # Compile all text
        all_text = f"""
{linkedin.get('about', '')}
{linkedin.get('headline', '')}
Skills: {', '.join(linkedin.get('skills', []))}
        """
        
        for web in web_results[:3]:
            if web.get('success'):
                all_text += f"\n{web.get('text_content', '')[:500]}"
        
        prompt = f"""Extract interests and potential dislikes from this profile:

{all_text}

Provide JSON with:
1. professional_interests: List of work-related interests
2. personal_interests: Inferred personal interests (hobbies, causes)
3. topics_they_discuss: Topics they frequently mention
4. potential_dislikes: Things they might not like (inferred from absence or negative mentions)
5. values: Core values they express
6. causes_they_support: Any causes/movements they support

Return ONLY valid JSON."""
        
        try:
            response = self.model.generate_content(prompt)
            text = response.text.strip()
            text = re.sub(r'```json\s*|\s*```', '', text)
            
            import json
            result = json.loads(text)
            return {
                'interests': {
                    'professional': result.get('professional_interests', []),
                    'personal': result.get('personal_interests', []),
                    'discussion_topics': result.get('topics_they_discuss', []),
                    'values': result.get('values', []),
                    'causes': result.get('causes_they_support', [])
                },
                'dislikes': result.get('potential_dislikes', [])
            }
        except Exception as e:
            print(f"Error extracting interests: {e}")
            return {
                'interests': {
                    'professional': linkedin.get('skills', [])[:5],
                    'personal': [],
                    'discussion_topics': [],
                    'values': [],
                    'causes': []
                },
                'dislikes': []
            }
    
    def _analyze_social_presence(self, raw_data: Dict) -> Dict:
        """Analyze social media presence and online visibility."""
        web_results = raw_data.get('web_data', [])
        social_media = raw_data.get('social_media', {})
        
        # Count different platform mentions
        platforms = {
            'linkedin': bool(raw_data.get('linkedin_data')),
            'twitter': False,
            'github': False,
            'medium': False,
            'personal_blog': False,
            'youtube': False
        }
        
        # Check URLs for platform indicators
        for web in web_results:
            url = web.get('url', '').lower()
            if 'twitter.com' in url or 'x.com' in url:
                platforms['twitter'] = True
            elif 'github.com' in url:
                platforms['github'] = True
            elif 'medium.com' in url:
                platforms['medium'] = True
            elif 'youtube.com' in url:
                platforms['youtube'] = True
        
        # Analyze content
        all_content = []
        for web in web_results:
            if web.get('success'):
                all_content.append(web.get('text_content', '')[:300])
        
        content_text = '\n'.join(all_content)
        
        prompt = f"""Analyze this person's online presence:

Platforms found: {', '.join([p for p, v in platforms.items() if v])}
Content sample: {content_text[:1000]}

Provide JSON:
1. visibility_level: "low/moderate/high/very-high"
2. content_creator: Are they actively creating content? (true/false)
3. thought_leadership: Do they share opinions/insights? (1-10 scale)
4. engagement_style: "lurker/occasional/active/influencer"
5. online_persona: "professional/personal/mixed"
6. consistency: How consistent is their message? (1-10)

Return ONLY valid JSON."""
        
        try:
            response = self.model.generate_content(prompt)
            text = response.text.strip()
            text = re.sub(r'```json\s*|\s*```', '', text)
            
            import json
            analysis = json.loads(text)
            analysis['platforms'] = platforms
            return analysis
        except Exception as e:
            print(f"Error analyzing social presence: {e}")
            return {
                'platforms': platforms,
                'visibility_level': 'moderate',
                'content_creator': False,
                'thought_leadership': 5,
                'engagement_style': 'unknown',
                'online_persona': 'professional',
                'consistency': 5
            }
    
    def _generate_conversation_topics(self, raw_data: Dict) -> List[Dict]:
        """Generate potential conversation topics and icebreakers."""
        linkedin = raw_data.get('linkedin_data', {})
        
        all_text = f"""
Name: {raw_data.get('name')}
Headline: {linkedin.get('headline', '')}
About: {linkedin.get('about', '')}
Experience: {', '.join(linkedin.get('experience', [])[:3])}
Skills: {', '.join(linkedin.get('skills', [])[:5])}
        """
        
        prompt = f"""Generate conversation topics for meeting this person:

{all_text}

Provide JSON with array of topics, each containing:
1. topic: The topic itself
2. category: "work/personal/shared-interest/current-events"
3. opening_line: Suggested way to bring it up
4. relevance_score: (1-10) how relevant to them
5. risk_level: "safe/moderate/risky"

Include 8-10 topics. Return ONLY valid JSON array."""
        
        try:
            response = self.model.generate_content(prompt)
            text = response.text.strip()
            text = re.sub(r'```json\s*|\s*```', '', text)
            
            import json
            return json.loads(text)
        except Exception as e:
            print(f"Error generating topics: {e}")
            return [
                {
                    'topic': 'Their current role',
                    'category': 'work',
                    'opening_line': f"I'd love to hear about your work as {linkedin.get('headline', 'professional')}",
                    'relevance_score': 10,
                    'risk_level': 'safe'
                }
            ]
    
    def _generate_rapport_tips(self, profile: Dict) -> List[str]:
        """Generate tips for building rapport based on profile."""
        prompt = f"""Based on this personality profile, suggest rapport-building strategies:

Communication Style: {profile.get('communication_style', {})}
Personality: {profile.get('personality_traits', {})}
Professional Summary: {profile.get('professional_summary', {})}

Provide JSON array of 5-7 specific, actionable tips for building rapport with this person.
Each tip should be a string. Return ONLY valid JSON array."""
        
        try:
            response = self.model.generate_content(prompt)
            text = response.text.strip()
            text = re.sub(r'```json\s*|\s*```', '', text)
            
            import json
            return json.loads(text)
        except Exception as e:
            print(f"Error generating rapport tips: {e}")
            return [
                "Mirror their communication style",
                "Show genuine interest in their expertise",
                "Be prepared and professional"
            ]
    
    def generate_meeting_briefing(self, comprehensive_profile: Dict) -> str:
        """
        Generate a human-readable briefing for the meeting.
        
        Args:
            comprehensive_profile: Output from analyze_comprehensive_profile
            
        Returns:
            Formatted briefing text
        """
        name = comprehensive_profile['name']
        
        briefing = f"""
╔══════════════════════════════════════════════════════════════╗
║           MEETING BRIEFING: {name}                            
╚══════════════════════════════════════════════════════════════╝

📊 PROFESSIONAL PROFILE
{'-' * 60}
Role: {comprehensive_profile['professional_summary'].get('current_role', 'Unknown')}
Career Stage: {comprehensive_profile['professional_summary'].get('career_stage', 'Unknown')}
Expertise: {', '.join(comprehensive_profile['professional_summary'].get('expertise_areas', [])[:3])}
Influence: {comprehensive_profile['professional_summary'].get('industry_influence', 'Unknown')}

👤 PERSONALITY INSIGHTS
{'-' * 60}
Communication: {comprehensive_profile['communication_style'].get('tone', 'Unknown')}
Work Style: {comprehensive_profile['personality_traits'].get('work_style', 'Unknown')}
Decision Making: {comprehensive_profile['personality_traits'].get('decision_making', 'Unknown')}

🎯 INTERESTS & VALUES
{'-' * 60}
Professional: {', '.join(comprehensive_profile['interests'].get('professional', [])[:3])}
Personal: {', '.join(comprehensive_profile['interests'].get('personal', [])[:3])}
Values: {', '.join(comprehensive_profile['interests'].get('values', [])[:2])}

💡 RAPPORT BUILDING TIPS
{'-' * 60}
"""
        
        for i, tip in enumerate(comprehensive_profile.get('rapport_building_tips', [])[:3], 1):
            briefing += f"{i}. {tip}\n"
        
        briefing += f"""
🗣️ CONVERSATION STARTERS
{'-' * 60}
"""
        
        safe_topics = [t for t in comprehensive_profile.get('conversation_topics', []) 
                       if t.get('risk_level') == 'safe'][:3]
        
        for topic in safe_topics:
            briefing += f"• {topic.get('opening_line', topic.get('topic', ''))}\n"
        
        briefing += f"""
⚠️ CONSIDERATIONS
{'-' * 60}
"""
        
        red_flags = comprehensive_profile['personality_traits'].get('red_flags', [])
        if red_flags:
            briefing += f"Red Flags: {', '.join(red_flags)}\n"
        else:
            briefing += "No red flags identified\n"
        
        dislikes = comprehensive_profile.get('dislikes', [])
        if dislikes:
            briefing += f"Avoid Topics: {', '.join(dislikes[:3])}\n"
        
        return briefing
