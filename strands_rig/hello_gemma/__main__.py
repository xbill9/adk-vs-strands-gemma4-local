"""Chat with the agent in the terminal: python3 -m hello_gemma (from agents/), or make run."""

from .agent import make_agent


def main():
    agent = make_agent()
    print(
        "weather_time_agent on",
        agent.model.config["model_id"],
        "- empty line or Ctrl-D quits",
    )
    while True:
        try:
            q = input("\n[user]: ").strip()
        except EOFError:
            break
        if not q:
            break
        print("[weather_time_agent]: ", end="", flush=True)
        agent(q)
        print()


if __name__ == "__main__":
    main()
