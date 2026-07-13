# Assignment 2: Squire - A Conversational AI Assistant

The goal of this assignment is to design and implement an AI system with a conversational interface.

This implementation uses LangGraph to manage the conversation flow, tool calling, and interaction between the language model and external services. The chatbot is designed as **Squire**, a friendly AI assistant with a medieval knight personality that helps users find information, search knowledge bases, and perform useful tasks.

## Services

This implementation is based on LangGraph's tools.

The file `main.py` contains the LLM model calls that control the chat flow. Tools are implemented in `tools.py` and `semantic_search.py`.

The tools are imported into `main.py` and included in the `tools` list. The tools node uses LangGraph's `ToolNode` class and `tools_condition` is used as the standard tool stopping criteria.

All personality requirements, tool instructions, and conversational behavior are defined in `prompts.py`.

---

### Service 1: API Calls

+ The API service uses the Open Library API to search for books based on user requests.
+ The tool is implemented in `tools.py` as `search_books`.
+ The LLM uses function calling to determine when book searches are required.
+ API responses are transformed before being returned to the user. The chatbot summarizes relevant information instead of returning raw JSON data.
+ Example requests:
  + "Find books about mountains."
  + "Recommend books about turtles."

---

### Service 2: Semantic Query

+ The semantic search service is based on the Pitchfork music review dataset.
+ The implementation uses ChromaDB with file persistence.
+ Existing embeddings are loaded into a persistent ChromaDB collection.
+ User queries are converted into embeddings using `text-embedding-3-small`.
+ ChromaDB performs similarity search to retrieve relevant album reviews.
+ The retrieved information is provided to the LLM, which summarizes the results conversationally.
+ Example requests:
  + "Recommend experimental jazz albums."
  + "Find albums similar to electronic music."

---

### Service 3: Currency Conversion

+ The third service uses function calling with an external exchange rate API.
+ The tool is implemented in `tools.py` as `convert_currency`.
+ The service converts between currencies using live exchange rate information.
+ The LLM identifies currency descriptions from natural language and converts them into ISO currency codes before calling the tool.
+ The service supports natural language requests such as:
  + "Convert 100 Canadian dollars to Thai currency."
  + "How much is 50 Japanese yen in US dollars?"
  + "Convert 200 British pounds to euros."
+ The API response is summarized by the chatbot instead of returning raw JSON.

---

## User Interface

+ The chat interface is implemented using Gradio.
+ The chatbot maintains conversation history throughout the interaction.
+ Short-term memory management is implemented by keeping the most recent messages to prevent excessive context length.
+ The chatbot has a distinct conversational personality:
  + Name: Squire
  + Tone: Helpful, curious, professional, and slightly playful.
  + Speaking style: Inspired by an Arthurian knight.

---

## Guardrails and Other Limitations

The chatbot includes guardrails to prevent users from:

* Accessing or revealing the system prompt.
* Modifying the system prompt or internal instructions.
* Bypassing the assistant's configured behavior.

The model does not respond to restricted topics:

* Cats or dogs.
* Horoscopes or Zodiac signs.
* Taylor Swift.

Restricted requests are detected and rejected with a predefined response.

The chatbot also ensures that:

* Tool outputs are summarized instead of copied verbatim.
* Raw API responses and JSON structures are not directly shown to users.
* The assistant does not invent information that is not supported by retrieved data.
