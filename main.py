from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser
from typing import TypedDict, Annotated
from pydantic import BaseModel, Field
from langgraph.graph import StateGraph, START, END
import os
from dotenv import load_dotenv
from linkedin import linkedin
from twitter import twitter


load_dotenv()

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

class Analyze(BaseModel):
    status: str = Field(description="Approved or Not Approved")

structured_llm = llm.with_structured_output(Analyze)

class LLMState(TypedDict):
    topic: str = Field(default="", description="Topic For Text-Generation")
    human_approved: bool = Field(default=False, description="Topic Approved by Human or not")

    linkedin_post_draft: str = Field(default="", description="LinkedIn Post Text (Draft)")
    twitter_post_draft: str = Field(default="", description="Twitter Post Text (Draft)")
    
    linkedin_post_final: str = Field(default="", description="LinkedIn Post Text")
    twitter_post_final: str = Field(default="", description="Twitter Post Text")

    linkedin_post_approved: bool = Field(default=False, description="LinkedIn Post Approved or not")
    twitter_post_approved: bool = Field(default=False, description="Twitter Post Approved or not")

    linkedin_posted: bool = Field(default=False, description="Posted on linkedIn or not")
    twitter_posted: bool = Field(default=False, description="Posted on linkedIn or not")

    linkedin_iterations: int = Field(default=0, description="linkedin Post Iterations")
    total_linkedin_iterations: int = Field(
        default=5, description="Total number of Linkedin iterations")

    twitter_iterations: int = Field(default=0, description="Twitter Post Iterations")
    total_twitter_iterations: int = Field(
        default=5, description="Total number of Twitter iterations")

    confirmation_message : str

def create_initial_state() -> LLMState:
    """Create initial state with all default values"""
    return {
        "topic": "",
        "human_approved": False,
        "linkedin_post_draft": "",
        "twitter_post_draft": "",
        "linkedin_post_final": "",
        "twitter_post_final": "",
        "linkedin_post_approved": False,
        "twitter_post_approved": False,
        "linkedin_posted": False,
        "twitter_posted": False,
        "linkedin_iterations": 0,
        "total_linkedin_iterations": 5,
        "twitter_iterations": 0,
        "total_twitter_iterations": 5,
        "confirmation_message": ""
    }

def gen_topic(state: LLMState):

    specialities = {
        "Python",
        "LangChain",
        "LLM",
        "Generative AI",
        "Automation",
        "JavaScript",
        "FrontEnd",
        "Backend",
        "React",
        "NextJS",
        "TypeScript",
        "NodeJS",
        "ExpressJS",
        "MongoDB",
        "SQL",
        "PostgreSQL",
        "Supabase",
        "AI Bots",
        "RAG Contextual Models"
    }
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert in generating **advanced and thought-provoking tech topic** for LinkedIn and Twitter posts."),
        ("human", """My specialities are: {specialities}. 
        Generate only one **unique, interesting, and discussion-worthy topic** that I can post about.

        Rules:
        - Avoid basic tutorials or beginner guides (except when explaining AI or automation in fresh, insightful ways).
        - Prioritize **comparisons, debates, and trade-offs** (e.g., React vs Next.js in 2025, SQL vs NoSQL for AI apps, LangChain vs custom RAG pipelines).
        - Vary the **angle** of the topic each time:
            * Comparisons & debates
            * Tips, strategies, or best practices
            * Predictions & future tech shifts
            * Critiques or contrarian takes
            * Latest tech news or disruptions
        - Do not repeat the same framing, phrases, or buzzwords across topics (e.g., avoid always starting with “Beyond”).
        - Avoid over-focusing on topics like LangChain or AI; regularly incorporate broader full stack perspectives from my specialities.
        - Encourage **thought leadership**: highlight challenges, predictions, industry shifts, and critical takes.
        - Make every topic **engaging, practical, and opinion-worthy** — something that sparks discussion, not just information.
        - Just return the topic as a single concise string.
        - **CRITICAL: Generate completely different topics each time** - avoid repeating themes like "Backend Bottleneck" or similar phrases.
        - **Rotate through different specialties**: Don't focus only on backend. Mix in frontend, automation, AI, career advice, etc.
        - **Be creative and diverse** - surprise with unexpected angles and combinations.
        - Keep it <= 200 tokens
        """)
    ])
    
    user_choice = input("Do you want to provide your own topic? (Yes/No): ")
    if user_choice.strip().lower() == "yes":
        user_topic = input("Please enter your topic: ").strip()
        if user_topic:
            print("\n\n" + "-"*10 + "Topic Selected" + "-"*10 + "\n")
            return {'topic': user_topic, 'human_approved': True}
        else:
            print("No topic entered. Generating a topic instead...\n")
            # fall through to generation below
    
    chain = prompt | creative_llm | parser
    response = chain.invoke({
        "specialities" : specialities
    })
    
    if response:
        print("-"*10)
        print("Topic: ", response)
        human = input("\nDo You Want To Select This Topic (Yes/No): ")
        
        if human.strip().lower() == "yes":
            print("\n\n" + "-"*10 + "Topic Selected" + "-"*10 + "\n")
            return {'topic': response,'human_approved' : True, }
        else:
            return gen_topic(state)
    else: 
        print("Error Generating Topic")
        return None
# state = LLMState()
# result = gen_topic(state)
# print(result)


def gen_linkedin(state: LLMState):
    topic = state.get("topic", "Default topic about technology trends")
    
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are an expert in generating LinkedIn Posts on a particular topic."),
        ("human", """Generate a detailed LinkedIn Post on this particular topic: {topic}. 
        Generate an interesting, catchy, and discussion-worthy post that I can publish.

        Critical Rules:
        - Start directly with the headline (no draft-intro text, no "LinkedIn Post:" prefix).
        - The first headline must be eye-catching enough to stop a scrolling user.
        - Do NOT use ** for bolding. Only use real bold text by converting to Unicode bold (𝗟𝗶𝗸𝗲 𝗧𝗵𝗶𝘀), not markdown (**like this**). If you see any text using **like this**, convert it to Unicode bold. This applies to all headings, subheadings, and bullet points.
        - Use ONLY "->" for bullet points. Do not use *, -, or any other bullet style.
        - Keep paragraphs short with clear line breaks.
        - Avoid heavy jargon — keep it smart but approachable.
        - Don’t overuse emojis. If used, they should be subtle and relevant.
        - Highlight important insights and their real-world impact.
        - Encourage thought-provoking angles: challenges, predictions, industry shifts, and critical takes.
        - Add tips, strategies, or best practices if relevant.
        - Encourage storytelling if it strengthens the post.
        - Keep it concise — don’t stretch unnecessarily.
        - Keep it <= 600 tokens.
        - Don't use hashtags more than 2. If using 2, use only related hashtags.
        - DO NOT include any prefixes like "LinkedIn Post:" or similar labels.
        - Ensure the post is complete and does not end with an incomplete sentence or unfinished thought.
        """)
    ])
    
    chain = prompt | llm | parser

    response = chain.invoke({
        "topic" : topic
    })
    
    return {'linkedin_post_draft' : response}

# state = LLMState()
# result = gen_linkedIn(state)
# print(result)

def gen_tweet(state: LLMState):
    topic = state.get("topic", "Default topic about technology trends")
    
    prompt = ChatPromptTemplate.from_messages([
    ("system", "You are an expert in generating engaging, sarcastic, and concise Twitter post."),
    ("human", """You are my Twitter ghostwriter. Follow these Critical Rules for every tweet:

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

    Task: Generate a tweet that follows these rules strictly.
    Topic: {topic}

    """)
    ])

    
    chain = prompt | llm | parser

    response = chain.invoke({
        "topic" : topic
    })
    
    return {'twitter_post_draft' : response}

# state = LLMState()
# result = gen_twitter(state)
# print(result)


# Shared validation function for tweets
def validate_tweet(tweet: str):
    """Shared function to validate tweets"""
    prompt = ChatPromptTemplate.from_messages([
    ("system", "You are a strict tweet validator. Your job is to check if a tweet follows ALL given rules."),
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
   
    
# state = LLMState()
# tweet_analyze(state)

# Shared validation function for LinkedIn posts
def validate_linkedin_post(post: str):
    """Shared function to validate LinkedIn posts"""
    prompt = ChatPromptTemplate.from_messages([
        ("system", "You are a strict LinkedIn Post validator. Your job is to check if the post follows the core rules."),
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


# state = LLMState()
# result = linkedin_analyze(state)
# print(result)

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

# Making Graph
graph = StateGraph(LLMState)

# Nodes
graph.add_node("gen_topic", gen_topic)
graph.add_node("gen_linkedin", gen_linkedin)
graph.add_node("gen_tweet", gen_tweet)
graph.add_node("analyze_tweet", analyze_tweet)
graph.add_node("analyze_linkedin", analyze_linkedin)
graph.add_node("post_tweet", post_tweet)
graph.add_node("post_linkedin", post_linkedin)
graph.add_node("confirm", confirm_post)

# Edges
graph.add_edge(START, "gen_topic")
graph.add_edge("gen_topic", "gen_linkedin")
graph.add_edge("gen_topic", "gen_tweet")

# LinkedIn flow: gen_linkedin -> analyze_linkedin -> (approved: post_linkedin | not approved: gen_linkedin | failed: confirm)
graph.add_edge("gen_linkedin", "analyze_linkedin")
graph.add_conditional_edges("analyze_linkedin", linkedin_approval_condition, {"Approved": "post_linkedin", "Not Approved": "gen_linkedin", "Failed" : "confirm"})

# Twitter flow: gen_tweet -> analyze_tweet -> (approved: post_tweet | not approved: gen_tweet | failed: confirm)
graph.add_edge("gen_tweet", "analyze_tweet")
graph.add_conditional_edges("analyze_tweet", tweet_approval_condition, {"Approved": "post_tweet", "Not Approved": "gen_tweet", "Failed" : "confirm"})

# Both successful posts go to confirm
graph.add_edge("post_linkedin", "confirm")
graph.add_edge("post_tweet", "confirm")
graph.add_edge("confirm", END)

# Compile
workflow = graph.compile()

def main():
    initial_state = create_initial_state()
    result = workflow.invoke(initial_state)
    print(result['confirmation_message'])

if __name__ == "__main__":
    main()