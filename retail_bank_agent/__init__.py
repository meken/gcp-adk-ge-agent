import os
# Disable certificate-bound token enforcement specifically for this agent.
# By default, Agent Runtime enforces certificate-bound security policies for Agent Identity,
# cryptographically binding tokens to the agent's X.509 SPIFFE certificate.
# However, the preview Conversational Analytics API (geminidataanalytics.googleapis.com)
# used by ask_data_insights does not yet support certificate-bound tokens, returning 401.
# Setting this environment variable to "false" tells the library to request standard unbound tokens.
os.environ["GOOGLE_API_PREVENT_AGENT_TOKEN_SHARING_FOR_GCP_SERVICES"] = "false"

from . import agent
