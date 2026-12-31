"""Google Gemini LLM integration for AuraLib LK."""

from fastapi import HTTPException, status
from google import genai
from google.genai import types

from .config import GEMINI_API_KEY, GEMINI_MODEL


def is_gemini_configured() -> bool:
    return bool(GEMINI_API_KEY and GEMINI_API_KEY != "your_gemini_api_key_here")


def _get_client() -> genai.Client:
    if not is_gemini_configured():
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Gemini API key is not configured. Add GEMINI_API_KEY to backend/.env and restart the backend.",
        )
    return genai.Client(api_key=GEMINI_API_KEY)


def _format_catalogue_context(books: list[dict]) -> str:
    lines = []
    for book in books[:40]:
        tags = book.get("tags") or []
        if isinstance(tags, str):
            tags = [tags]
        avail = book.get("availableCopies", 0)
        total = book.get("totalCopies", 0)
        lines.append(
            f"- \"{book.get('title', 'Untitled')}\" by {book.get('author', 'Unknown')} "
            f"[{book.get('category', 'General')}] "
            f"({avail}/{total} available, rating {book.get('rating', 'N/A')}, "
            f"year {book.get('publicationYear') or book.get('year') or 'N/A'}) "
            f"Tags: {', '.join(tags[:5])} | Summary: {(book.get('description') or book.get('synopsis') or '')[:140]}"
        )
    return "\n".join(lines) if lines else "No books are currently registered in the catalogue."


def _format_user_context(user: dict | None, user_loans: list[dict]) -> str:
    if not user:
        return "Current reader: Guest (not signed in)."
    active = [l for l in user_loans if l.get("status") in {"approved", "overdue"}]
    pending = [l for l in user_loans if l.get("status") == "pending"]
    returned = [l for l in user_loans if l.get("status") == "returned"]
    active_str = ", ".join(f"\"{l.get('bookTitle')}\" (due {l.get('dueDate')}, status: {l.get('status')})" for l in active) or "None"
    pending_str = ", ".join(f"\"{l.get('bookTitle')}\"" for l in pending) or "None"
    return (
        f"Current reader: {user.get('name')} (role: {user.get('role')}, membershipId: {user.get('membershipId', 'N/A')}, "
        f"maxBorrowLimit: {user.get('maxBorrowLimit', 5)}).\n"
        f"Active loans ({len(active)}): {active_str}.\n"
        f"Pending borrow requests ({len(pending)}): {pending_str}.\n"
        f"Previously returned books count: {len(returned)}."
    )


def chat_with_librarian(
    message: str,
    history: list[dict],
    books: list[dict],
    settings: dict,
    user: dict | None,
    user_loans: list[dict],
) -> dict:
    """Grounded RAG-style library assistant powered by Google Gemini."""
    client = _get_client()

    system_instruction = (
        f"You are the AI Reading Assistant for {settings.get('libraryName', 'AuraLib LK')}.\n"
        f"Library rules: Loan duration is {settings.get('loanDurationDays', 14)} days, "
        f"max borrow limit is {settings.get('maxBorrowLimit', 5)} books, "
        f"overdue fine is LKR {settings.get('finePerDay', 20)}/day, "
        f"operating hours: {settings.get('operatingHours', 'Mon-Sat: 08:00 - 20:00')}.\n\n"
        f"{_format_user_context(user, user_loans)}\n\n"
        f"LIVE LIBRARY CATALOGUE (only recommend books from this list when suggesting AuraLib holdings):\n"
        f"{_format_catalogue_context(books)}\n\n"
        "Instructions:\n"
        "- Be warm, concise, and helpful (keep answers under 160 words unless asked for a detailed reading path).\n"
        "- Always ground book recommendations and availability strictly in the LIVE LIBRARY CATALOGUE above.\n"
        "- Never invent books or availability numbers not listed in the catalogue.\n"
        "- If a user asks about a topic not in the catalogue, say so honestly and suggest the closest available titles.\n"
        "- You may reply in English or Sinhala/Singlish matching the user's language."
    )

    conversation_lines = []
    for turn in history[-8:]:
        role = "Reader" if turn.get("sender") == "user" or turn.get("role") == "user" else "Librarian"
        text = (turn.get("text") or "").strip()
        if text:
            conversation_lines.append(f"{role}: {text}")
    conversation_lines.append(f"Reader: {message.strip()}")
    prompt = "\n".join(conversation_lines) + "\nLibrarian:"

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                system_instruction=system_instruction,
                temperature=0.5,
                max_output_tokens=450,
            ),
        )
        reply_text = (response.text or "").strip()
        if not reply_text:
            raise ValueError("Empty response from Gemini")
        return {"reply": reply_text, "model": GEMINI_MODEL}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Gemini API request failed: {exc}",
        ) from exc


def summarize_book(book: dict) -> dict:
    """Generate a concise executive takeaway and key themes for a catalogue book."""
    client = _get_client()

    tags = book.get("tags") or []
    if isinstance(tags, str):
        tags = [tags]

    prompt = (
        "Provide a concise, insightful library reader briefing for the following book.\n"
        f"Title: {book.get('title', 'Untitled')}\n"
        f"Author: {book.get('author', 'Unknown')}\n"
        f"Category: {book.get('category', 'General')}\n"
        f"Year: {book.get('publicationYear') or book.get('year') or 'N/A'}\n"
        f"Tags: {', '.join(tags)}\n"
        f"Description: {book.get('synopsis') or book.get('description') or ''}\n\n"
        "Format your answer cleanly in 3 short parts (under 120 words total):\n"
        "1. Executive Takeaway (2 sentences)\n"
        "2. Key Themes (3 bullet points)\n"
        "3. Ideal Reader (1 sentence)"
    )

    try:
        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config=types.GenerateContentConfig(
                temperature=0.4,
                max_output_tokens=300,
            ),
        )
        summary_text = (response.text or "").strip()
        if not summary_text:
            raise ValueError("Empty summary from Gemini")
        return {"summary": summary_text, "model": GEMINI_MODEL}
    except HTTPException:
        raise
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail=f"Gemini API request failed: {exc}",
        ) from exc
