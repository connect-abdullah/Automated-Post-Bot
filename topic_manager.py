#!/usr/bin/env python3
"""
Topic Manager Utility
Manage your automated post bot's topic history
"""

import json
import os
from datetime import datetime, timedelta

TOPIC_HISTORY_FILE = "topic_history.json"

def load_topic_history():
    """Load topic history from file"""
    try:
        if os.path.exists(TOPIC_HISTORY_FILE):
            with open(TOPIC_HISTORY_FILE, 'r') as f:
                return json.load(f)
    except Exception as e:
        print(f"Error loading topic history: {e}")
    return []

def save_topic_history(history):
    """Save topic history to file"""
    try:
        with open(TOPIC_HISTORY_FILE, 'w') as f:
            json.dump(history, f, indent=2)
        print("✅ Topic history saved successfully!")
    except Exception as e:
        print(f"❌ Error saving topic history: {e}")

def show_all_topics():
    """Display all topics with dates"""
    history = load_topic_history()
    if not history:
        print("📝 No topics found in history.")
        return
    
    print("\n" + "="*80)
    print(f"📚 ALL TOPICS ({len(history)} total)")
    print("="*80)
    
    for i, topic_data in enumerate(reversed(history), 1):
        date = datetime.fromisoformat(topic_data['date']).strftime("%m/%d/%Y %H:%M")
        topic = topic_data['topic']
        print(f"{i:3d}. [{date}] {topic}")
    
    print("="*80 + "\n")

def show_recent_topics(days=7):
    """Show topics from last N days"""
    history = load_topic_history()
    if not history:
        print("📝 No topics found in history.")
        return
    
    cutoff_date = datetime.now() - timedelta(days=days)
    recent_topics = [
        topic for topic in history 
        if datetime.fromisoformat(topic['date']) > cutoff_date
    ]
    
    if not recent_topics:
        print(f"📝 No topics found in the last {days} days.")
        return
    
    print("\n" + "="*80)
    print(f"📚 RECENT TOPICS (Last {days} days - {len(recent_topics)} total)")
    print("="*80)
    
    for i, topic_data in enumerate(reversed(recent_topics), 1):
        date = datetime.fromisoformat(topic_data['date']).strftime("%m/%d %H:%M")
        topic = topic_data['topic']
        print(f"{i:3d}. [{date}] {topic}")
    
    print("="*80 + "\n")

def clear_old_topics(days=30):
    """Remove topics older than N days"""
    history = load_topic_history()
    if not history:
        print("📝 No topics found in history.")
        return
    
    cutoff_date = datetime.now() - timedelta(days=days)
    original_count = len(history)
    
    recent_topics = [
        topic for topic in history 
        if datetime.fromisoformat(topic['date']) > cutoff_date
    ]
    
    removed_count = original_count - len(recent_topics)
    
    if removed_count == 0:
        print(f"✅ No topics older than {days} days found.")
        return
    
    save_topic_history(recent_topics)
    print(f"🗑️  Removed {removed_count} topics older than {days} days.")
    print(f"📊 {len(recent_topics)} topics remaining.")

def clear_all_topics():
    """Clear all topic history"""
    confirm = input("⚠️  Are you sure you want to delete ALL topic history? (yes/no): ").strip().lower()
    if confirm == "yes":
        save_topic_history([])
        print("🗑️  All topic history cleared!")
    else:
        print("❌ Operation cancelled.")

def add_manual_topic():
    """Manually add a topic to history"""
    topic = input("Enter the topic to add: ").strip()
    if not topic:
        print("❌ No topic entered.")
        return
    
    history = load_topic_history()
    history.append({
        'topic': topic,
        'date': datetime.now().isoformat()
    })
    
    save_topic_history(history)
    print(f"✅ Added topic: {topic}")

def show_stats():
    """Show topic generation statistics"""
    history = load_topic_history()
    if not history:
        print("📝 No topics found in history.")
        return
    
    # Calculate stats
    total_topics = len(history)
    
    # Topics by time period
    now = datetime.now()
    today = sum(1 for t in history if datetime.fromisoformat(t['date']).date() == now.date())
    this_week = sum(1 for t in history if datetime.fromisoformat(t['date']) > now - timedelta(days=7))
    this_month = sum(1 for t in history if datetime.fromisoformat(t['date']) > now - timedelta(days=30))
    
    # Most recent and oldest
    dates = [datetime.fromisoformat(t['date']) for t in history]
    oldest = min(dates).strftime("%m/%d/%Y")
    newest = max(dates).strftime("%m/%d/%Y")
    
    print("\n" + "="*50)
    print("📊 TOPIC STATISTICS")
    print("="*50)
    print(f"Total topics generated: {total_topics}")
    print(f"Topics today: {today}")
    print(f"Topics this week: {this_week}")
    print(f"Topics this month: {this_month}")
    print(f"Date range: {oldest} → {newest}")
    print("="*50 + "\n")

def main():
    """Main menu"""
    while True:
        print("\n🤖 TOPIC MANAGER")
        print("="*30)
        print("1. Show all topics")
        print("2. Show recent topics (7 days)")
        print("3. Show recent topics (30 days)")
        print("4. Show statistics")
        print("5. Add manual topic")
        print("6. Clear old topics (30+ days)")
        print("7. Clear ALL topics")
        print("0. Exit")
        print("="*30)
        
        choice = input("Choose an option: ").strip()
        
        if choice == "1":
            show_all_topics()
        elif choice == "2":
            show_recent_topics(7)
        elif choice == "3":
            show_recent_topics(30)
        elif choice == "4":
            show_stats()
        elif choice == "5":
            add_manual_topic()
        elif choice == "6":
            clear_old_topics(30)
        elif choice == "7":
            clear_all_topics()
        elif choice == "0":
            print("👋 Goodbye!")
            break
        else:
            print("❌ Invalid option. Please try again.")

if __name__ == "__main__":
    main() 