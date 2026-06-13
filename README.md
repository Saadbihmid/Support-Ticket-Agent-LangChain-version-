# Support Ticket Agent — LangChain Version

An AI-powered customer support agent built with LangChain and the Gemini API. This is a rebuild of my [scratch version](https://github.com/Saadbihmid/Support-Ticket-Agent) using LangChain, built to understand what frameworks actually abstract away.

## Background

After building the scratch version manually, I rebuilt the same agent using LangChain to directly compare the two approaches. The logic is identical — the difference is in how much LangChain handles automatically vs what I had to build myself the first time.

## What the agent does

The agent reads a customer support ticket, holds a multi-turn conversation if it needs more information, then makes a final decision on how to handle it.

```
Customer sends ticket
  ↓
Agent classifies it (billing, shipping, technical, general)
  ↓
Agent chooses a tool:
  → ask_for_more        — asks a follow-up question, keeps conversation going
  → reply_to_customer   — drafts a response to the customer
  → escalate_to_human   — sends an email to a human agent via Resend
  → close_ticket        — closes the ticket and logs the full conversation
  ↓
Final decision gets logged to logs.json
```

## What I learned building this

- How LangChain's `AgentExecutor` and `create_tool_calling_agent` replace the manual while loop and JSON parsing from the scratch version
- How `@tool` decorator replaces manual tool maps and routing logic
- How `MessagesPlaceholder` handles conversation history automatically
- The real cost of using a framework — cleaner code but noticeably slower than raw API calls
- How to integrate Resend for transactional email inside a tool

## Stack

- Python
- LangChain (`langchain-classic`, `langchain-google-genai`, `langchain-core`)
- Gemini API
- Resend (transactional email)

## Setup

1. Clone the repo
2. Install dependencies:
```bash
pip install langchain-classic langchain-google-genai langchain-core resend python-dotenv
```
3. Create a `.env` file:
```
GOOGLE_API_KEY=your_key_here
RESEND_API_KEY=your_key_here
SUPPORT_EMAIL=your@gmail.com
```
4. Run the agent:
```bash
python agent_langchain.py
```

## Author

Saad — self-taught AI developer based in Agadir, Morocco  
GitHub: [github.com/Saadbihmid](https://github.com/Saadbihmid)