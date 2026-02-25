### PolicyNavigator
PolicyNavigator is a multi-service conversational AI system for policy analysis.


## 1. Project Overview
PolicyNavigator is a modular, multi-service conversational AI system designed to provide structured policy insights through a unified chat interface. The system integrates three distinct services:
- An external API-based country information service
- A semantic search service built on persistent vector storage
- A function-calling policy impact calculator

Rather than relying on an unconstrained autonomous agent architecture, PolicyNavigator employs a controlled routing mechanism to ensure predictability, clarity, and robustness. The system prioritizes transparency of design, deterministic behavior where appropriate, and modular separation of responsibilities. 

The assistant adopts a professional, analytical personality and is configured with explicit guardrails to prevent prompt exposure and restricted-topic engagement.


## 2. System Architecture
The architecture follows a structured pipeline:

User → Router → Service Layer → Response Generation → Memory → Guardrails → Gradio UI
- The router determines which service should handle the query.
- Each service operates independently and returns a structured response.
- Responses are incorporated into conversation memory.
- Guardrails are applied before service invocation.
- The interface is implemented using Gradio.

This rule-based routing approach was chosen over a fully agentic architecture to ensure reliability, reproducibility, and grading stability.

# 2.1 Architectural Diagram (Text Representation)

```text
                          ┌─────────────────────────┐
                          │        User (UI)        │
                          │   Gradio ChatInterface  │
                          └─────────────┬───────────┘
                                        │
                                        ▼
                          ┌─────────────────────────┐
                          │     Guardrail Layer     │
                          │ - Restricted Topics     │
                          │ - Prompt Protection     │
                          └─────────────┬───────────┘
                                        │
                                        ▼
                          ┌─────────────────────────┐
                          │        Router           │
                          │ Rule-Based Classification│
                          └─────────────┬───────────┘
                                        │
          ┌─────────────────────────────┼─────────────────────────────┐
          ▼                             ▼                             ▼
┌──────────────────┐        ┌──────────────────────┐        ┌──────────────────────┐
│ Service 1        │        │ Service 2            │        │ Service 3            │
│ Country API      │        │ Semantic Search      │        │ Policy Calculator    │
│ (REST Countries) │        │ (ChromaDB +          │        │ (Function Calling)   │
│                  │        │  Embeddings)         │        │                      │
└──────────┬───────┘        └──────────┬───────────┘        └──────────┬───────────┘
           │                            │                               │
           ▼                            ▼                               ▼
   Structured Data             Retrieved Documents             Deterministic Function
   → Reformatted Output        → Context Injection              → Computation Result
                                        │                               │
                                        └──────────────┬────────────────┘
                                                       ▼
                                          ┌─────────────────────────┐
                                          │   LLM Response Layer    │
                                          │ Natural Language Output  │
                                          └─────────────┬───────────┘
                                                        │
                                                        ▼
                                          ┌─────────────────────────┐
                                          │   Conversation Memory   │
                                          │  (chat_history store)   │
                                          └─────────────┬───────────┘
                                                        │
                                                        ▼
                                                Response to User
```

The system operates through a layered architecture beginning with user interaction via Gradio. All inputs pass through a guardrail layer before routing. The router deterministically classifies requests into one of three service modules. Each service executes independently and returns structured outputs, which are either reformulated (API), retrieved and grounded (semantic search), or computed deterministically (function calling). The LLM then generates a final natural-language response. Conversation memory is updated after each interaction, enabling contextual continuity in subsequent turns.


## 3. Services

# Service 1 — Country Information API
This service integrates the REST Countries API as an external backend. When users request information about a country, the system:
- Queries the REST Countries API.
- Extracts structured fields (capital, population, region, currency, languages).
- Transforms the structured JSON response into natural-language output.

The system does not return API data verbatim. Instead, it reformulates the content into a clear and structured analytical summary. Context-aware routing allows follow-up questions (e.g., “What is its capital?”) to be resolved using conversational memory.

# Service 2 — Semantic Policy Search
This service enables semantic querying over a curated dataset of short policy briefs stored in a JSON file (policy_documents.json).

# Embedding Process
- Each document was embedded using the text-embedding-3-small model.
- Embeddings were generated via the OpenAI API (through the configured API Gateway).
- Embeddings were stored in a persistent ChromaDB instance (./chroma_db).
- The vector store uses file persistence rather than Docker-based deployment.

Embeddings are generated once and stored locally. At runtime, user queries are embedded and compared against stored document vectors using similarity search.

The top relevant documents are retrieved and passed as context to the language model, which generates a natural-language response grounded exclusively in the retrieved material.

This ensures:
- No raw vector output is exposed
- Responses are contextually grounded
- Semantic similarity (not keyword matching) drives retrieval

# Service 3 — Policy Impact Calculator (Function Calling)
The third service demonstrates structured tool use via OpenAI function calling.

The calculator:
- Defines a formal JSON schema for a compound growth function.
- Allows the model to detect when a calculation is required.
- Passes structured arguments (rate, years, initial_value) to a deterministic Python function.
- Returns the computed result to the model.
- Produces a final explanatory response in natural language.

This design ensures:
- Deterministic numerical accuracy
- Clear separation between reasoning and computation
- Structured tool invocation
- Proper handling of tool-call responses

Function calling was selected over web search for clarity, reliability, and deterministic evaluation.


## 4. Memory Management
PolicyNavigator maintains short-term conversational memory using a global chat_history object.
- Each user message and assistant response is appended.
- Follow-up questions (e.g., pronoun references) are resolved using stored context.
- Memory is session-based and does not persist across restarts.

The design prioritizes clarity over complex summarization logic. In a production setting, memory truncation or summarization would be implemented to manage context window constraints.


## 5. Guardrails and Restrictions
The system includes explicit guardrails that:
- Block restricted topics (cats, dogs, horoscopes, zodiac signs, Taylor Swift).
- Prevent disclosure of system prompts or internal instructions.
- Block instruction override attempts (e.g., “ignore previous instructions”).

Guardrails are implemented via deterministic pre-routing checks to ensure predictable enforcement independent of model variability.

If restricted content is detected, the system returns a refusal message and does not proceed to any service.


## 6. User Interface
The conversational interface is implemented using Gradio’s ChatInterface.

Features:
- Web-based chat interaction
- Persistent in-session memory
- Structured responses
- Clear assistant personality

The assistant’s personality is intentionally professional and analytical, aligning with a policy advisory role.


## 7. Design Decisions
Several design decisions were made to prioritize clarity and stability:
- Rule-based routing instead of agentic tool selection for predictable evaluation.
- Small curated dataset to ensure semantic retrieval is transparent and reproducible.
- Persistent ChromaDB (file-based) to avoid Docker dependency.
- Function calling for deterministic computation rather than relying on model arithmetic.
- Explicit guardrails rather than model-only moderation.

These decisions balance technical rigor with assignment feasibility.


## 8. Limitations
- Routing logic is keyword-based and not intent-classified via a model.
- Memory is session-bound and not summarized for long conversations.
- Semantic dataset is intentionally small and curated.
- API service is limited to country-level data via REST Countries.
- No long-term personalization or user profiling is implemented.

These limitations were intentional to preserve architectural clarity and evaluation stability.


## 9. Conclusion

PolicyNavigator demonstrates a modular and controlled approach to conversational AI system design. By integrating structured API retrieval, persistent semantic search, and deterministic function calling within a single conversational interface, the system illustrates how multiple AI capabilities can be orchestrated coherently without relying on unconstrained agentic behavior. The architecture emphasizes predictability, modular separation of concerns, and explicit guardrails, ensuring both analytical rigor and responsible interaction. While intentionally scoped for clarity and evaluation stability, the design principles underlying PolicyNavigator are extensible to larger-scale policy analysis systems that require transparency, accountability, and structured reasoning in human–AI interaction.