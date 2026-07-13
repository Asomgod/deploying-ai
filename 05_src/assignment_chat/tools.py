from langchain.tools import tool
import requests
import json


@tool
def search_books(topic: str, limit: int = 5) -> str:
    """
    Search Open Library for books about a topic.

    Args:
        topic: The subject or keyword to search for.
        limit: Number of books to return.

    Returns:
        JSON string containing book information.
    """

    url = "https://openlibrary.org/search.json"

    params = {
        "q": topic,
        "limit": limit
    }

    response = requests.get(
        url,
        params=params,
        timeout=10
    )

    if response.status_code != 200:
        return json.dumps({
            "error": "Unable to retrieve book information."
        })

    data = response.json()
    docs = data.get("docs", [])

    if not docs:
        return json.dumps({
            "topic": topic,
            "books": []
        })

    books = []

    for book in docs[:limit]:

        books.append({
            "title": book.get("title", "Unknown title"),
            "author": book.get("author_name", ["Unknown author"])[0],
            "year": book.get("first_publish_year", "Unknown year")
        })

    return json.dumps(
        {
            "topic": topic,
            "books": books
        },
        indent=2
    )


@tool
def convert_currency(
    amount: float,
    from_currency: str,
    to_currency: str
) -> str:
    """
    Convert an amount from one currency to another.

    The calling agent should convert natural language currency
    descriptions into ISO currency codes before calling this tool.

    Examples:
        "Canadian dollars" -> CAD
        "Thai currency" -> THB
        "Japanese money" -> JPY

    Args:
        amount: Amount to convert.
        from_currency: ISO currency code (e.g. USD, CAD, THB).
        to_currency: ISO currency code (e.g. CAD, EUR, JPY).

    Returns:
        JSON string containing the conversion result.
    """

    from_currency = from_currency.upper()
    to_currency = to_currency.upper()

    url = f"https://open.er-api.com/v6/latest/{from_currency}"

    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()

        data = response.json()

        rates = data.get("rates", {})

        if to_currency not in rates:
            return json.dumps({
                "error": f"Currency '{to_currency}' not found."
            })

        rate = rates[to_currency]
        converted = amount * rate

        return json.dumps(
            {
                "amount": amount,
                "from": from_currency,
                "to": to_currency,
                "exchange_rate": round(rate, 6),
                "converted_amount": round(converted, 2)
            },
            indent=2
        )

    except Exception:
        return json.dumps({
            "error": "Unable to retrieve exchange rates."
        })