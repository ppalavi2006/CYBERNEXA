import httpx

NGROK_HEADERS = {"ngrok-skip-browser-warning": "true"}


def check_health(api_url: str) -> bool:
    base_url = api_url.rstrip("/")
    try:
        response = httpx.get(
            f"{base_url}/health",
            headers=NGROK_HEADERS,
            timeout=10.0,
        )
        response.raise_for_status()
        return True
    except httpx.HTTPError:
        return False


def send_chat(
    api_url: str,
    message: str,
    history: list,
    timeout: float = 300.0,
    mode: str | None = None,
):
    base_url = api_url.rstrip("/")
    payload = {
        "message": message,
        "history": history,
    }
    if mode is not None:
        payload["mode"] = mode

    request_timeout = httpx.Timeout(
        connect=10.0,
        read=timeout,
        write=30.0,
        pool=10.0,
    )

    try:
        response = httpx.post(
            f"{base_url}/chat",
            json=payload,
            headers=NGROK_HEADERS,
            timeout=request_timeout,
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

    except httpx.TimeoutException as exc:
        raise Exception(
            f"Backend request timed out after {int(timeout)}s while waiting for inference."
        ) from exc

    except httpx.ConnectError as exc:
        raise Exception("Cannot connect to FastAPI backend.") from exc

    except httpx.HTTPStatusError as error:
        raise Exception(
            f"Backend error: HTTP {error.response.status_code}"
        ) from error


def send_compare(
    api_url: str,
    message: str,
    history: list,
    timeout: float = 600.0,
) -> dict:
    # Current Colab backend does not implement /compare; fall back to /chat
    answer, sources = send_chat(
        api_url=api_url,
        message=message,
        history=history,
        timeout=timeout,
    )
    return {"response": answer, "sources": sources}