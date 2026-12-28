try:
    import openai_agents
except ModuleNotFoundError as error:
    print(type(error).__name__ + ":", error.name)
    print("Importa agents, no openai_agents.")
