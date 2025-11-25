"""Main entry point for Coffee Industry Data Journalism Agent"""

from agent.graph import create_coffee_agent


def main():
    """Run the coffee industry news digest agent"""
    print("Starting Coffee Industry News Digest Agent...")
    print("=" * 60)

    agent = create_coffee_agent()

    initial_state = {
        "news_items": [],
        "news_sources": [],
        "intel_sources": [],
        "report_path": "",
        "report_html_path": "",
    }

    try:
        final_state = agent.invoke(initial_state)
        print("\n✓ Agent execution completed successfully!")
        print(f"\nMarkdown report: {final_state.get('report_path', 'N/A')}")
        print(f"HTML report: {final_state.get('report_html_path', 'N/A')}")
    except Exception as e:
        print(f"\n✗ Error during agent execution: {e}")
        raise


if __name__ == "__main__":
    main()

