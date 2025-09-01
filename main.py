from langgraph.graph import StateGraph, START, END
from models import LLMState, create_initial_state
from generators import (
    gen_topic, gen_linkedin, gen_tweet, 
    analyze_tweet, analyze_linkedin,
    tweet_approval_condition, linkedin_approval_condition,
    post_tweet, post_linkedin, confirm_post
)

# Workflow Definition and Main Execution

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