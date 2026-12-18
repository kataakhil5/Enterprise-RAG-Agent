import os
import re

from dotenv import load_dotenv
from groq import Groq

from src.retrieval.rag import generate_answer


load_dotenv()

api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError(
        "GROQ_API_KEY not found in .env"
    )

groq_client = Groq(
    api_key=api_key
)

MODEL_NAME = "openai/gpt-oss-20b"


# ============================================================
# CALCULATOR
# ============================================================

def calculate(expression):
    """
    Safe calculator for basic mathematical
    expressions.
    """

    expression = expression.strip()

    # Allow only numbers and basic operators
    if not re.fullmatch(
        r"[0-9+\-*/().%\s]+",
        expression
    ):
        return (
            "I can only calculate basic "
            "mathematical expressions."
        )

    try:
        result = eval(
            expression,
            {
                "__builtins__": {}
            },
            {}
        )

        return str(result)

    except Exception:
        return (
            "I couldn't calculate that "
            "expression."
        )


# ============================================================
# GENERAL AI
# ============================================================

def general_ai(
    question,
    conversation_history=None
):
    """
    General-purpose AI response.
    """

    messages = [
        {
            "role": "system",
            "content": (
                "You are JARVIS, a helpful "
                "enterprise AI assistant."
            )
        }
    ]

    if conversation_history:

        for message in conversation_history:

            role = message.get(
                "role"
            )

            content = message.get(
                "content"
            )

            if role in {
                "user",
                "assistant"
            } and content:

                messages.append(
                    {
                        "role": role,
                        "content": content
                    }
                )

    messages.append(
        {
            "role": "user",
            "content": question
        }
    )

    try:

        response = (
            groq_client
            .chat
            .completions
            .create(
                model=MODEL_NAME,
                messages=messages,
                temperature=0.2
            )
        )

        return (
            response
            .choices[0]
            .message
            .content
            .strip()
        )

    except Exception as e:

        print(
            f"[AGENT] General AI error: {e}"
        )

        return (
            "I was unable to generate "
            "a response right now."
        )


# ============================================================
# INTENT DETECTION
# ============================================================

def detect_intent(question):
    """
    Determine whether the user is asking
    for calculation, document information,
    or general AI.
    """

    text = question.lower().strip()

    # --------------------------------------------------------
    # CALCULATOR
    # --------------------------------------------------------

    calculator_patterns = [
        r"^\s*\d+\s*[\+\-\*/]\s*\d+",
        r"calculate",
        r"what is \d+",
        r"solve \d+",
        r"\d+\s*[\+\-\*/]\s*\d+",
    ]

    for pattern in calculator_patterns:

        if re.search(
            pattern,
            text
        ):
            return "calculator"

    # --------------------------------------------------------
    # RAG / DOCUMENT
    # --------------------------------------------------------

    rag_keywords = [
        "according to",
        "according",
        "policy",
        "document",
        "file",
        "pdf",
        "txt",
        "uploaded",
        "company",
        "leave",
        "working hours",
        "annual leave",
        "employee",
        "employees",
        "summarize",
        "summary",
        "what does the document",
        "what does this file",
        "in the document",
        "in this file",
        "from the document",
        "from this file",
        "show me",
        "print",
        "list the contents",
    ]

    for keyword in rag_keywords:

        if keyword in text:
            return "rag"

    return "general"


# ============================================================
# GRAPH-LIKE AGENT ENTRY
# ============================================================

def run_agent(
    question,
    user_id=None,
    conversation_history=None,
    filename=None
):
    """
    Main JARVIS agent.

    Routes the request to:
        - Calculator
        - RAG
        - General AI
    """

    question = question.strip()

    if not question:

        return {
            "answer": (
                "Please enter a question."
            ),
            "tool_used": "NONE",
            "sources": []
        }

    print()
    print("=" * 60)
    print("[AGENT] JARVIS REQUEST")
    print("=" * 60)

    print(
        f"[AGENT] User ID: {user_id}"
    )

    print(
        f"[AGENT] Question: {question}"
    )

    print(
        f"[AGENT] Filename: {filename}"
    )

    intent = detect_intent(
        question
    )

    print(
        f"[AGENT] Intent: {intent}"
    )

    # ========================================================
    # CALCULATOR
    # ========================================================

    if intent == "calculator":

        expression = question

        expression = re.sub(
            r"(?i)calculate",
            "",
            expression
        )

        expression = re.sub(
            r"(?i)what is",
            "",
            expression
        )

        expression = re.sub(
            r"(?i)solve",
            "",
            expression
        )

        expression = expression.strip()

        answer = calculate(
            expression
        )

        return {
            "answer": answer,
            "tool_used": "CALCULATOR",
            "sources": []
        }

    # ========================================================
    # RAG
    # ========================================================

    if intent == "rag":

        answer, sources = generate_answer(
            query=question,
            user_id=user_id,
            filename=filename
        )

        return {
            "answer": answer,
            "tool_used": "RAG",
            "sources": sources
        }

    # ========================================================
    # GENERAL AI
    # ========================================================

    answer = general_ai(
        question=question,
        conversation_history=conversation_history
    )

    return {
        "answer": answer,
        "tool_used": "GENERAL_AI",
        "sources": []
    }


# ============================================================
# COMPATIBILITY FUNCTION
# ============================================================

def invoke_agent(
    question,
    user_id=None,
    conversation_history=None,
    filename=None
):
    return run_agent(
        question=question,
        user_id=user_id,
        conversation_history=conversation_history,
        filename=filename
    )


# ============================================================
# SIMPLE GRAPH COMPATIBILITY OBJECT
# ============================================================

class JARVISGraph:

    def invoke(self, state):

        question = state.get(
            "question",
            ""
        )

        user_id = state.get(
            "user_id"
        )

        conversation_history = state.get(
            "conversation_history",
            []
        )

        filename = state.get(
            "filename"
        )

        result = run_agent(
            question=question,
            user_id=user_id,
            conversation_history=conversation_history,
            filename=filename
        )

        return {
            "messages": state.get(
                "messages",
                []
            ),
            "question": question,
            "answer": result[
                "answer"
            ],
            "tool_used": result[
                "tool_used"
            ],
            "sources": result[
                "sources"
            ]
        }


graph = JARVISGraph()


# ============================================================
# TEST
# ============================================================

if __name__ == "__main__":

    print(
        "JARVIS Agent Test"
    )

    while True:

        question = input(
            "\nYou: "
        ).strip()

        if question.lower() in {
            "exit",
            "quit"
        }:
            break

        result = run_agent(
            question=question
        )

        print()
        print(
            "JARVIS:",
            result["answer"]
        )

        print(
            "Tool:",
            result["tool_used"]
        )

        if result["sources"]:

            print(
                "Sources:"
            )

            for source in result[
                "sources"
            ]:

                print(
                    f"- {source}"
                )