
import httpx


def check_health(api_url):
    try:
        response = httpx.get(
            f"{api_url}/health",
            timeout=5
        )
        response.raise_for_status()
        return True
    except httpx.HTTPError:
        return False


def send_chat(api_url, message, history):
    try:
        response = httpx.post(
            f"{api_url}/chat",
            json={
                "message": message,
                "history": history
            },
            timeout=60
        )

        response.raise_for_status()

        data = response.json()

        answer = (
            data.get("response")
            or data.get("answer")
            or data.get("reply")
        )

        sources = data.get("sources", [])

        if not answer:
            raise ValueError("API did not return a chatbot response.")

        return answer, sources

    except httpx.TimeoutException:
        raise Exception("Backend request timed out.")

    except httpx.ConnectError:
        raise Exception("Cannot connect to FastAPI backend.")

    except httpx.HTTPStatusError as error:
        raise Exception(
            f"Backend error: HTTP {error.response.status_code}"
        )
