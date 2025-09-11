from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
import os
import json
import random
from datetime import datetime, timedelta
from dotenv import load_dotenv
from linkedin import linkedin
from twitter import twitter
from models import LLMState, Analyze

load_dotenv()

# LLM configurations
llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash-lite",
    google_api_key=os.getenv("GEMINI_API_KEY"),
    temperature=0.7,
    max_output_tokens=600,  # Increased for longer LinkedIn posts
)

creative_llm = ChatGoogleGenerativeAI(
    model="gemini-2.0-flash-lite",
    google_api_key=os.getenv("GEMINI_API_KEY"),
    temperature=1,
    max_output_tokens=200,  
)

parser = StrOutputParser()
structured_llm = llm.with_structured_output(Analyze)

# Topic history management
TOPIC_HISTORY_FILE = "topic_history.json"

def load_topic_history():
    """Load previous topics to avoid repetition"""
    try:
        if os.path.exists(TOPIC_HISTORY_FILE):
            with open(TOPIC_HISTORY_FILE, 'r') as f:
                data = json.load(f)
                # Only keep topics from last 30 days
                cutoff_date = datetime.now() - timedelta(days=30)
                recent_topics = [
                    topic for topic in data 
                    if datetime.fromisoformat(topic['date']) > cutoff_date
                ]
                return recent_topics
    except Exception as e:
        print(f"Error loading topic history: {e}")
    return []

def save_topic_to_history(topic):
    """Save new topic to history"""
    try:
        history = load_topic_history()
        history.append({
            'topic': topic,
            'date': datetime.now().isoformat()
        })
        # Keep only last 50 topics
        if len(history) > 50:
            history = history[-50:]
        
        with open(TOPIC_HISTORY_FILE, 'w') as f:
            json.dump(history, f, indent=2)
    except Exception as e:
        print(f"Error saving topic history: {e}")

def get_trending_context():
    """Get trending tech topics and current date context"""
    current_date = datetime.now()
    month_name = current_date.strftime("%B")
    year = current_date.year
    
    # Tech trends by season/month
    seasonal_trends = {
        "January": ["New Year tech resolutions", "Annual tech predictions", "Year-end reviews"],
        "February": ["AI Valentine's apps", "Love for clean code", "Developer relationships"],
        "March": ["Spring cleaning code", "Fresh starts", "Q1 tech reviews"],
        "April": ["April Fool's tech jokes", "Spring frameworks", "Easter egg features"],
        "May": ["May conferences", "Spring releases", "Developer appreciation"],
        "June": ["Summer internships", "Mid-year tech trends", "Conference season"],
        "July": ["Summer projects", "Vacation coding", "Independence from legacy code"],
        "August": ["Back-to-school tech", "Late summer releases", "Prep for fall"],
        "September": ["Back to work", "Fall conferences", "New semester tech"],
        "October": ["Hacktoberfest", "Halloween tech themes", "Q4 planning"],
        "November": ["Black Friday deals", "Thanksgiving for tech", "Year-end pushes"],
        "December": ["Year-end reviews", "Holiday coding", "New Year preparations"]
    }
    
    return {
        "current_date": current_date.strftime("%Y-%m-%d"),
        "month": month_name,
        "year": year,
        "seasonal_context": seasonal_trends.get(month_name, [])
    }

def show_recent_topics():
    """Display recent topics for user reference"""
    history = load_topic_history()
    if not history:
        print("📝 No previous topics found.")
        return
    
    print("\n" + "="*60)
    print("📚 RECENT TOPICS (Last 10)")
    print("="*60)
    
    recent = history[-10:] if len(history) >= 10 else history
    for i, topic_data in enumerate(reversed(recent), 1):
        date = datetime.fromisoformat(topic_data['date']).strftime("%m/%d")
        topic = topic_data['topic']
        print(f"{i:2d}. [{date}] {topic}")
    
    print("="*60 + "\n")

def gen_topic(state: LLMState):
    # Show recent topics first
    show_recent_topics()
    
    # Enhanced specialties with more variety
    core_specialities = [
        "Python", "LangChain", "LLM", "Generative AI", "Automation",
        "JavaScript", "Frontend", "Backend", "React", "NextJS", 
        "TypeScript", "NodeJS", "ExpressJS", "MongoDB", "SQL",
        "PostgreSQL", "Supabase", "AI Bots", "RAG Contextual Models"
    ]
    
    # Additional context areas for variety
    extended_topics = [
        "Developer Career Growth", "Tech Industry Trends", "Startup Life",
        "Remote Work", "Code Quality", "System Architecture", "DevOps",
        "Cloud Computing", "Microservices", "API Design", "Database Design",
        "Performance Optimization", "Security Best Practices", "Testing Strategies",
        "Code Reviews", "Team Leadership", "Tech Interviews", "Open Source",
        "Side Projects", "Tech Stack Decisions", "Scalability Challenges"
    ]
    
    # Load topic history to avoid repetition
    topic_history = load_topic_history()
    recent_topics = [t['topic'].lower() for t in topic_history[-10:]]  # Last 10 topics
    
    # Get trending context
    trending_context = get_trending_context()
    
    # Different topic generation strategies
    strategies = [
        "comparison_debate",
        "contrarian_take", 
        "future_prediction",
        "personal_experience",
        "industry_analysis",
        "practical_tips",
        "myth_busting",
        "trending_discussion"
    ]
    
    strategy = random.choice(strategies)
    
    # Strategy-specific prompts
    strategy_prompts = {
        "comparison_debate": f"""Generate a comparison or debate topic that sparks discussion. 
        Examples: "X vs Y in 2025", "Why I switched from X to Y", "The great X vs Y debate".
        Focus on: {random.sample(core_specialities, 3)}""",
        
        "contrarian_take": f"""Generate a contrarian or unpopular opinion that challenges common beliefs.
        Examples: "Why X is overrated", "Unpopular opinion: X is better than Y", "X isn't the silver bullet everyone thinks".
        Focus on: {random.sample(core_specialities + extended_topics, 3)}""",
        
        "future_prediction": f"""Generate a prediction about the future of tech or development.
        Examples: "X will replace Y by 2026", "The future of X in 2025", "Why X is the next big thing".
        Consider current trends and: {random.sample(core_specialities, 3)}""",
        
        "personal_experience": f"""Generate a topic about personal developer experiences and lessons learned.
        Examples: "3 mistakes I made with X", "What I learned building X", "My journey from X to Y".
        Focus on: {random.sample(core_specialities + extended_topics, 3)}""",
        
        "industry_analysis": f"""Generate a topic analyzing current industry trends or events.
        Examples: "Why X companies are adopting Y", "The rise/fall of X", "How X is changing the industry".
        Consider: {random.sample(extended_topics, 3)} and current date context: {trending_context['month']} {trending_context['year']}""",
        
        "practical_tips": f"""Generate actionable tips or strategies for developers.
        Examples: "5 ways to optimize X", "How to master Y", "X strategies that actually work".
        Focus on: {random.sample(core_specialities + extended_topics, 3)}""",
        
        "myth_busting": f"""Generate a topic that debunks common myths or misconceptions.
        Examples: "X myths that need to die", "The truth about X", "Why X isn't as scary as you think".
        Focus on: {random.sample(core_specialities + extended_topics, 3)}""",
        
        "trending_discussion": f"""Generate a topic related to current season/month context.
        Seasonal context: {trending_context['seasonal_context']}
        Examples: "X trends for {trending_context['month']}", "Why {trending_context['month']} is perfect for X", "X lessons from {trending_context['year']}".
        Combine with: {random.sample(core_specialities, 2)}"""
    }
    
    # Combine all specialties for variety
    all_specialties = core_specialities + extended_topics
    selected_specialties = random.sample(all_specialties, min(8, len(all_specialties)))
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", f"You are an expert in generating **fresh, engaging, and thought-provoking tech topics** for LinkedIn and Twitter posts. Current strategy: {strategy}"),
        ("human", f"""My specialities include: {selected_specialties}. 

        STRATEGY: {strategy_prompts[strategy]}

        CRITICAL ANTI-REPETITION RULES:
        - **AVOID these recent topics completely**: {recent_topics}
        - **Never use these overused phrases**: "Beyond", "Backend Bottleneck", "The Future of", "Why X is Dead"
        - **Rotate focus areas**: Don't always focus on the same technologies
        - **Use fresh angles**: Each topic should feel completely different from previous ones
        - **Mix technical levels**: Sometimes beginner-friendly, sometimes advanced
        - **Vary emotional tone**: Sometimes exciting, sometimes controversial, sometimes helpful
        
        CURRENT CONTEXT:
        - Date: {trending_context['current_date']}
        - Month focus: {trending_context['month']} themes
        - Seasonal trends: {trending_context['seasonal_context']}
        
        TOPIC REQUIREMENTS:
        - Generate ONE unique, discussion-worthy topic
        - Make it specific and actionable
        - Avoid generic statements
        - Include numbers, specific technologies, or concrete examples when possible
        - Keep it <= 200 characters for versatility
        - Must spark engagement, not just inform
        - Should work well for both LinkedIn and Twitter
        
        Return ONLY the topic as a single string, no extra text or formatting.
        """)
    ])
    
    user_choice = input("Do you want to provide your own topic? (Yes/No): ")
    if user_choice.strip().lower() == "yes":
        user_topic = input("Please enter your topic: ").strip()
        if user_topic:
            save_topic_to_history(user_topic)
            print("\n\n" + "-"*10 + "Topic Selected" + "-"*10 + "\n")
            return {'topic': user_topic, 'human_approved': True}
        else:
            print("No topic entered. Generating a topic instead...\n")
    
    # Generate multiple options and pick the best one
    max_attempts = 3
    for attempt in range(max_attempts):
        chain = prompt | creative_llm | parser
        response = chain.invoke({})
        
        if response:
            # Check if topic is too similar to recent ones
            response_lower = response.lower()
            is_too_similar = any(
                len(set(response_lower.split()) & set(recent_topic.split())) > 3 
                for recent_topic in recent_topics
            )
            
            if not is_too_similar or attempt == max_attempts - 1:
                print("-"*50)
                print(f"Generated Topic (Strategy: {strategy}):")
                print(f"📝 {response}")
                print("-"*50)
                human = input("\nDo You Want To Select This Topic? (Yes/No/Regenerate): ").strip().lower()
                
                if human == "yes":
                    save_topic_to_history(response)
                    print("\n\n" + "-"*10 + "Topic Selected" + "-"*10 + "\n")
                    return {'topic': response, 'human_approved': True}
                elif human == "regenerate" or human == "no":
                    continue
            else:
                print(f"Topic too similar to recent ones, regenerating... (attempt {attempt + 1})")
    
    print("Error: Could not generate a unique topic after multiple attempts")
    return None

def gen_linkedin(state: LLMState):
    topic = state.get("topic", "Default topic about technology trends")
    
    # Tech specialties context for LinkedIn posts
    tech_specialties = [
        "Python", "LangChain", "LLM", "Generative AI", "Automation",
        "JavaScript", "Frontend", "Backend", "React", "NextJS", 
        "TypeScript", "NodeJS", "ExpressJS", "MongoDB", "SQL",
        "PostgreSQL", "Supabase", "AI Bots", "RAG", "System Architecture",
        "DevOps", "Cloud Computing", "Microservices", "API Design"
    ]
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert in generating LinkedIn Posts specifically about technology, software development, and programming topics."),
        ("human", """Generate a detailed LinkedIn Post on this particular topic: {topic}. 

        IMPORTANT CONTEXT:
        - I am a software developer/tech professional specializing in: {specialties}
        - The post MUST be related to technology, programming, software development, or tech industry
        - If the topic seems non-tech, reframe it from a developer/tech perspective
        - Focus on practical insights, technical challenges, or industry perspectives
        
        Generate an interesting, catchy, and discussion-worthy post that I can publish.

        Critical Rules:
        - Start directly with the headline (no draft-intro text, no "LinkedIn Post:" prefix).
        - The first headline must be eye-catching enough to stop a scrolling user and also bold using Unicode bold.
        - Do NOT use ** for bolding. Only use real bold text by converting to Unicode bold (𝗟𝗶𝗸𝗲 𝗧𝗵𝗶𝘀), not markdown (**like this**). If you see any text using **like this**, convert it to Unicode bold. This applies to all headings, subheadings, and bullet points.
        - Use ONLY "->" for bullet points. Do not use *, -, or any other bullet style.
        - Keep paragraphs short with clear line breaks.
        - Avoid heavy jargon — keep it smart but approachable.
        - Don't overuse emojis. If used, they should be subtle and relevant.
        - Highlight important insights and their real-world impact on development/tech.
        - Encourage thought-provoking angles: challenges, predictions, industry shifts, and critical takes.
        - Add tips, strategies, or best practices if relevant to developers.
        - Include specific examples, technologies, or frameworks when possible.
        - Keep it concise — don't stretch unnecessarily.
        - Keep it <= 600 tokens.
        - Don't use ** for bolding
        - Don't use hashtags more than 2. If using 2, use only tech-related hashtags.
        - DO NOT include any prefixes like "LinkedIn Post:" or similar labels.
        - Ensure the post is complete and does not end with an incomplete sentence or unfinished thought.
        - MUST be relevant to software development, technology, AI Industry or programming industry.
        """)
    ])
    
    chain = prompt | llm | parser

    response = chain.invoke({
        "topic": topic,
        "specialties": ", ".join(tech_specialties[:10])  # Include top specialties for context
    })
    
    return {'linkedin_post_draft': response}

def gen_tweet(state: LLMState):
    topic = state.get("topic", "Default topic about technology trends")
    
    prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert in generating engaging, sarcastic, and concise Twitter posts specifically about technology, programming, and software development."),
    ("human", """You are my Twitter ghostwriter for tech content. Follow these Critical Rules for every tweet:

    IMPORTANT CONTEXT:
    - I am a software developer/tech professional
    - The tweet MUST be related to technology, programming, software development, or tech industry
    - If the topic seems non-tech, reframe it from a developer/tech perspective
    - Include specific technologies, tools, or development concepts when possible

    Critical Rules:
    - Length: ≤260 characters.
    - Start directly with the content (no draft-intro text, no "Twitter Post:" prefix).
    - The tweet can be one of the following styles (choose one at random):
        - Sarcastic or witty with a hook line that grabs attention instantly.
        - Educational, explaining a process or flow in a clear, engaging way.
        - Thought-provoking, asking the audience for their opinion or perspective.
    - Emojis: Use only if relevant (💻 🤖 🚀 ⚡). Never use generic/overused ones (😂🤣🙏🔥).
    - Format: Use bullet points with ONLY "->".
    - Tone: Educated, approachable, and slightly opinionated (avoid bland facts).
    - Purpose: Must spark thought, debate, or provide clear value—not just inform.
    - Hashtags: Only if extremely relevant, max 1.
    - Relevance: Tweet must stay on-topic and make logical sense.
    - Use simple wording, avoid complex jargon.
    - Be concise.
    - MUST be relevant to developers, programming, or tech industry.

    Task: Generate a tweet that follows these rules strictly.
    Topic: {topic}

    """)
    ])

    chain = prompt | llm | parser

    response = chain.invoke({
        "topic" : topic
    })
    
    return {'twitter_post_draft' : response}

# Shared validation function for tweets
def validate_tweet(tweet: str):
    """Shared function to validate tweets"""
    prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a strict tweet validator for a software developer/tech professional. Your job is to check if a tweet follows ALL given rules AND is relevant to technology/programming."),
    ("human", """Rules for Approval:
    - Length: Must be <=260 characters.
    - Must start with a sarcastic or hook line.
    - The tweet can be one of the following styles (choose one at random):
        - Sarcastic or witty with a hook line that grabs attention instantly.
        - Educational, explaining a process or flow in a clear, engaging way.
        - Thought-provoking, asking the audience for their opinion or perspective.
    - Format: Bullet points must use ONLY "->".
    - Tone: Educated, witty, slightly opinionated.
    - Purpose: Must spark thought or debate, not just inform.
    - Simple wording, no jargon.
    - Concise.
    
    CRITICAL TECH RELEVANCE RULES:
    - Tweet MUST be about technology, software development, programming, or tech industry
    - Should include specific technologies, tools, or development concepts
    - Must be relevant to developers, engineers, or tech professionals
    - Should NOT be about generic topics unless specifically tied to coding/development
    - Should provide value to tech professionals

    Tweet to validate:
    {tweet}

    Output:
    Return ONLY one word: "Approved" or "Not Approved" according to structured output.
    """)
    ])
    
    chain = prompt | structured_llm
    response = chain.invoke({"tweet": tweet})
    
    return response.status if response else "Not Approved"

def analyze_tweet(state: LLMState):
    tweet = state["twitter_post_draft"]  # Use the actual draft from state
    
    print(f"🐦 Analyzing Twitter post (iteration {state['twitter_iterations'] + 1}):")
    
    # Use the shared validation function
    approval_status = validate_tweet(tweet)
    print(f"Twitter validation result: {approval_status}")
    
    if approval_status == "Approved":
        print("✅ Twitter post approved!")
        # Return state updates when approved
        return {
            "twitter_post_final": tweet,
            "twitter_post_approved": True
        }
    else:
        print(f"❌ Twitter post rejected (attempt {state['twitter_iterations'] + 1}/{state['total_twitter_iterations']})")
        # Return state updates when not approved
        return {
            "twitter_iterations": state["twitter_iterations"] + 1,
        }

# Create a separate condition function for routing
def tweet_approval_condition(state: LLMState):
    """Determine where to route based on tweet approval"""
    if state["twitter_post_approved"]:
        return "Approved"
    if state["twitter_iterations"] >= state["total_twitter_iterations"]:
        return "Failed"
    return "Not Approved"

# Shared validation function for LinkedIn posts
def validate_linkedin_post(post: str):
    """Shared function to validate LinkedIn posts"""
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a strict LinkedIn Post validator for a software developer/tech professional. Your job is to check if the post follows the core rules AND is relevant to technology/programming."),
        ("human", """Rules for Approval:
        - Must start directly with a bold headline (𝗨𝗻𝗶𝗰𝗼𝗱𝗲 bold, not markdown **).
        - It is started directly with the headline (no draft-intro text).
        - The first headline must be eye-catching.
        - Do NOT use ** for bolding.
        - Bullet points must use ONLY "->".
        - Paragraphs must be short and readable.
        - No heavy jargon. Tone should be smart but approachable.
        - Emojis: only if relevant, not overused.
        - Length <= 600 tokens.
        - Ensure the post is complete and does not end with an incomplete sentence or unfinished thought.
        - Make sure the post is complete.
        
        CRITICAL TECH RELEVANCE RULES:
        - Post MUST be about technology, software development, programming, or tech industry
        - Should include specific technologies, frameworks, tools, or development concepts
        - Must be relevant to developers, engineers, or tech professionals
        - Should NOT be about generic topics like "creativity" unless specifically tied to coding/development
        - Should include actionable insights for tech professionals
        - Don't use ** for bolding
        
        Post to validate:
        {post}

        Output:
        Return ONLY one word: "Approved" or "Not Approved".
        """)
    ])

    chain = prompt | structured_llm
    response = chain.invoke({"post": post})
    
    return response.status if response else "Not Approved"

def analyze_linkedin(state: LLMState):
    post = state["linkedin_post_draft"]  # Use the actual draft from state
    
    print(f"📝 Analyzing LinkedIn post (iteration {state['linkedin_iterations'] + 1}):")

    # Use the shared validation function
    approval_status = validate_linkedin_post(post)
    print(f"LinkedIn validation result: {approval_status}")
    
    if approval_status == "Approved":
        print("✅ LinkedIn post approved!")
        # Return state updates when approved
        return {
            "linkedin_post_final": post,
            "linkedin_post_approved": True
        }
    else:
        print(f"❌ LinkedIn post rejected (attempt {state['linkedin_iterations'] + 1}/{state['total_linkedin_iterations']})")
        # Return state updates when not approved
        return {
            "linkedin_iterations": state["linkedin_iterations"] + 1
        }

# Create a separate condition function for routing
def linkedin_approval_condition(state: LLMState):
    """Determine where to route based on LinkedIn post approval"""
    if state["linkedin_post_approved"]:
        return "Approved"
    if state["linkedin_iterations"] >= state["total_linkedin_iterations"]:
        return "Failed"
    return "Not Approved"

def post_linkedin(state: LLMState):
    # Check if we have a final post (might be empty if validation failed)
    post = state.get("linkedin_post_final", "")
    if not post:
        print("❌ LinkedIn: No final post to publish (validation failed)")
        return {"linkedin_posted": False}
    
    print("🔗 Attempting LinkedIn post...")
    response = linkedin(post)
    if response == 201:
        return {"linkedin_posted" : True}
    else:
        print("❌ Error posting post on LinkedIn: ", response)
        return {"linkedin_posted" : False}
    
def post_tweet(state: LLMState):
    # Check if we have a final post (might be empty if validation failed)
    post = state.get("twitter_post_final", "")
    if not post:
        print("❌ Twitter: No final post to publish (validation failed)")
        return {"twitter_posted": False}
    
    print("🐦 Attempting Twitter post...")
    response = twitter(post)
    if response == 201:
        print("✅ Twitter post successful!")
        return {"twitter_posted" : True}
    elif response == 429:
        print("❌ Twitter rate limit hit - marking as failed")
        return {"twitter_posted" : False}
    else:
        print("❌ Error posting post on twitter: ", response)
        return {"twitter_posted" : False}
    
def confirm_post(state: LLMState):
    linkedin_status = state["linkedin_posted"]
    twitter_status = state["twitter_posted"]
    
    if linkedin_status and twitter_status:
        msg = "Both posts successfully published 🚀"
    elif linkedin_status:
        msg = "Only LinkedIn post succeeded ✅"
    elif twitter_status:
        msg = "Only Twitter post succeeded ✅"
    else:
        msg = "Both posts failed ❌"
    
    # Add debug info
    print(f"Final status - LinkedIn: {linkedin_status}, Twitter: {twitter_status}")
    return {"confirmation_message": msg} 