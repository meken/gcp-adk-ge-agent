import csv
import io
import json
import re

from functools import cached_property
from typing import Optional, List, Any

import google.auth
import google.auth.transport.requests

from google.adk.agents.callback_context import CallbackContext
from google.adk.models.llm_response import LlmResponse
from google.adk.models import Gemini

from google.genai import types
from google.genai import Client


class GlobalGemini(Gemini):
  """Utility class to use the global region for the Gemini models."""
  @cached_property
  def api_client(self) -> Client:
    return Client(location="global")

MODEL=GlobalGemini(model="gemini-3.5-flash")

DATASET_ID="retail_banking"

_credentials, PROJECT_ID=google.auth.default()


def get_auth_headers(readonly_context=None) -> dict[str, str]:
    """Returns http headers for authenticating against MCP toolset servers."""
    request = google.auth.transport.requests.Request()
    if not _credentials.valid:
        _credentials.refresh(request)
    return {"Authorization": f"Bearer {_credentials.token}"}


def _to_a2ui_part(msg: dict) -> types.Part:
      datapart_dict = {
        "data": msg,
        "kind": "data",
        "metadata": {
            "mimeType": "application/json+a2ui"
        }
      }
      datapart_json = json.dumps(datapart_dict)
      blob_data = b"<a2a_datapart_json>" + datapart_json.encode("utf-8") + b"</a2a_datapart_json>"
      return types.Part(
          inline_data=types.Blob(
              data=blob_data,
              mime_type="text/plain"
          )
      )


def _to_bar_chart_a2ui(data: str) -> List[dict[str, Any]]:
    f = io.StringIO(data.strip())
    reader = csv.DictReader(f)
    values = list(reader)

    elements = []
    elements.append({"beginRendering": {"surfaceId": "vega-demo", "root": "vega-root"}})
    elements.append({
      "surfaceUpdate": {
        "surfaceId": "vega-demo",
        "components": [{
          "id": "vega-root",
          "component": {
            "VegaChart": {
              "spec": {
                "$schema": "https://vega.github.io/schema/vega-lite/v5.json",
                "description": "A simple bar chart with embedded data.",
                "data": {
                  "values": values # ME: might need to convert the Y values to floats
                },
                "mark": "bar",
                "encoding": {
                  "x": {
                    "field": reader.fieldnames[0] if reader.fieldnames else "X",
                    "type": "nominal",
                  },
                  "y": {
                    "field": reader.fieldnames[1] if reader.fieldnames else "Y",
                    "type": "quantitative"
                  }
                }
              },
              "height": 300
            }
          }
        }]
      }
    })

    return elements


def convert_to_a2ui(
        callback_context: CallbackContext, llm_response: LlmResponse
    ) -> Optional[LlmResponse]:
    """"Callback function that parses model responses to convert to A2UI format when relevant."""
    pattern = re.compile(r"(?s).*<bar_chart>(.*)</bar_chart>.*", flags=re.MULTILINE)
    if not llm_response.content or not llm_response.content.parts:
        return None
    for part in llm_response.content.parts:
        if not part.text:
            continue
        text = part.text.strip()
        if not text:
            continue
        match = pattern.match(text)
        if match:
            data = match.group(1)
            a2ui_elements = _to_bar_chart_a2ui(data)
            new_parts = [_to_a2ui_part(element) for element in a2ui_elements]
            return LlmResponse(
              content=types.Content(role="model", parts=new_parts),
              custom_metadata={"a2a:response": "true"},
          )
    return None


