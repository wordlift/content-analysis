"""Optional framework adapters. No model or LLM credentials needed."""

from examples.discovery.benchmark import predict


def link_mention(text: str, mention: str, start: int) -> str:
    """Resolve an English mention to a Wikidata QID or NIL. Use public text only and a zero-based character offset."""
    return predict(text, mention, start)


def langchain_tool():
    from langchain_core.tools import StructuredTool

    return StructuredTool.from_function(link_mention)


def llamaindex_tool():
    from llama_index.core.tools import FunctionTool

    return FunctionTool.from_defaults(fn=link_mention)


if __name__ == "__main__":
    example = {"text": "Jordan won six championships with the Chicago Bulls.", "mention": "Jordan", "start": 0}
    print("LangChain", langchain_tool().invoke(example))
    print("LlamaIndex", llamaindex_tool().call(**example))
