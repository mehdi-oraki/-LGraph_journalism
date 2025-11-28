"""Main entry point for Coffee Industry Data Journalism Agent"""

import asyncio
from time import perf_counter

from agent.graph import create_coffee_agent


async def main_async():
    """Run the coffee industry news digest agent asynchronously"""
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

    start_time = perf_counter()

    try:
        final_state = await agent.ainvoke(initial_state)
        elapsed = perf_counter() - start_time
        print("\n✓ Agent execution completed successfully!")
        print(f"\nMarkdown report: {final_state.get('report_path', 'N/A')}")
        print(f"HTML report: {final_state.get('report_html_path', 'N/A')}")
        print(f"\nElapsed time: {elapsed:.2f} seconds")
    except Exception as e:
        elapsed = perf_counter() - start_time
        print(f"\n✗ Error during agent execution: {e}")
        print(f"Elapsed time before failure: {elapsed:.2f} seconds")
        raise


def main():
    """Entry point that runs the async main function"""
    asyncio.run(main_async())


if __name__ == "__main__":
    main()

