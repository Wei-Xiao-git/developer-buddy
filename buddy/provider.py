"""Gemini and DeepSeek JSON-action adapters; one HTTP attempt per model call."""
import json
from importlib.metadata import version

from google import genai
from google.genai import types, errors
import openai

from buddy import config
from buddy.schema import Action

DEFAULT_MODEL = config.GEMINI_MODEL  # Backward-compatible Gemini default.
DEEPSEEK_BASE_URL = "https://api.deepseek.com"
LIVE_PROVIDERS = {"Gemini Developer API", "DeepSeek API"}


class ModelUnavailable(RuntimeError):
    """A safe user-facing message; never echo provider payloads or keys."""


class GeminiPlanner:
    provider = "Gemini Developer API"
    sdk_version = version("google-genai")

    def __init__(self, api_key: str, model: str = DEFAULT_MODEL):
        if not api_key.strip():
            raise ModelUnavailable(
                "Live model is not configured. The app owner must configure "
                "GEMINI_API_KEY on the server. You do not need to enter a key. "
                "Use Replay a saved run if a previous run is available."
            )
        self.model = model
        try:
            self.client = genai.Client(
                api_key=api_key,
                http_options=types.HttpOptions(
                    api_version="v1beta", timeout=30000,
                    retry_options=types.HttpRetryOptions(attempts=1),
                ),
            )
        except Exception:
            raise ModelUnavailable("The model client could not start. The app owner must check server configuration.") from None

    def choose(self, prompt: str, context: dict) -> str:
        try:
            response = self.client.models.generate_content(
                model=self.model,
                contents=json.dumps(context, ensure_ascii=False),
                config=types.GenerateContentConfig(
                    system_instruction=prompt,
                    response_mime_type="application/json",
                    response_json_schema=Action.model_json_schema(),
                    max_output_tokens=4096,
                    automatic_continuation=False,
                    automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
                ),
            )
            if not response.text:
                raise ModelUnavailable("The model returned no usable action. Try again later.")
            return response.text
        except errors.APIError as exc:
            code = getattr(exc, "code", None)
            messages = {
                429: "Model quota or rate limit reached. Try later or replay a saved run. No tests are assumed to have passed.",
                401: "Model authentication failed. The app owner must check server credentials.",
                403: "Model access is unavailable for this account or region. The app owner must check access.",
                404: "The configured model is unavailable. The app owner must choose an eligible model.",
            }
            raise ModelUnavailable(messages.get(code, "The model service is unavailable. Try later or replay a saved run.")) from None
        except ModelUnavailable:
            raise
        except Exception as exc:
            if "timeout" in type(exc).__name__.lower():
                raise ModelUnavailable("The model request timed out after 30 seconds. Try later or replay a saved run.") from None
            raise ModelUnavailable("Could not connect to the model service. Check server configuration or try later.") from None

    def close(self):
        try:
            self.client.close()
        except Exception:
            pass  # Cleanup must not replace an already available investigation result.


class DeepSeekPlanner:
    provider = "DeepSeek API"
    sdk_version = version("openai")

    def __init__(self, api_key: str, model: str = config.DEEPSEEK_MODEL):
        if not api_key.strip():
            raise ModelUnavailable(
                "Live model is not configured. The app owner must configure "
                "DEEPSEEK_API_KEY on the server. You do not need to enter a key. "
                "Use Replay a saved run if a previous run is available."
            )
        self.model = model
        try:
            self.client = openai.OpenAI(
                api_key=api_key, base_url=DEEPSEEK_BASE_URL,
                timeout=30.0, max_retries=0,
            )
        except Exception:
            raise ModelUnavailable("The DeepSeek client could not start. The app owner must check server configuration.") from None

    def choose(self, prompt: str, context: dict) -> str:
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": prompt + "\nReturn one JSON action matching this JSON Schema:\n"
                     + json.dumps(Action.model_json_schema(), ensure_ascii=False)},
                    {"role": "user", "content": json.dumps(context, ensure_ascii=False)},
                ],
                response_format={"type": "json_object"},
                extra_body={"thinking": {"type": "disabled"}},
                max_tokens=4096, stream=False,
            )
            if not response.choices:
                raise ModelUnavailable("DeepSeek returned no usable action. Try later or replay a saved run.")
            choice = response.choices[0]
            if choice.finish_reason == "length":
                raise ModelUnavailable("DeepSeek's action was truncated at the output limit. No successful report is claimed; try again later.")
            content = choice.message.content
            if not content or not content.strip():
                raise ModelUnavailable("DeepSeek returned an empty action. Try later or replay a saved run.")
            self.last_response_metadata = {
                "model": response.model,
                "usage": response.usage.model_dump() if response.usage else None,
            }
            return content
        except openai.APITimeoutError:
            raise ModelUnavailable("The DeepSeek request timed out after 30 seconds. Try later or replay a saved run.") from None
        except openai.APIStatusError as exc:
            messages = {
                400: "DeepSeek rejected the request format. The app owner must check model configuration.",
                401: "DeepSeek authentication failed. The app owner must check DEEPSEEK_API_KEY.",
                402: "DeepSeek account balance is insufficient. The app owner must check the account; you can replay a saved run.",
                403: "DeepSeek access is denied. The app owner must check account permissions.",
                404: "The configured DeepSeek model or endpoint is unavailable. The app owner must check the model ID.",
                422: "DeepSeek rejected a request parameter. The app owner must check model configuration.",
                429: "DeepSeek rate limit reached. Try later or replay a saved run.",
            }
            raise ModelUnavailable(messages.get(exc.status_code, "The DeepSeek service is unavailable. Try later or replay a saved run.")) from None
        except ModelUnavailable:
            raise
        except Exception:
            raise ModelUnavailable("Could not connect to DeepSeek. Check server configuration or try later.") from None

    def close(self):
        try:
            self.client.close()
        except Exception:
            pass


def create_planner(settings):
    """Select exactly the configured provider; never try another key on failure."""
    if settings.provider == "gemini":
        return GeminiPlanner(settings.api_key, settings.model)
    if settings.provider == "deepseek":
        return DeepSeekPlanner(settings.api_key, settings.model)
    raise ModelUnavailable('Unsupported provider. Choose "deepseek" or "gemini" in buddy/config.py.')
