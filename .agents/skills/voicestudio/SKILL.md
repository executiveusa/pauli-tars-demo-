---
name: voicestudio
description: Opt-in local VoiceStudio speech and MCP adapter for BARS.
---
Connect to the existing local service at http://127.0.0.1:3900/mcp using Streamable HTTP. Probe health and discover installed voice profiles before claiming readiness. Do not install/download a model, enable remote/cloud features, bypass authentication, or send paid requests without owner approval. TTS uses the configured loopback VOICESTUDIO_URL plus /v1/audio/speech, and fails closed for non-loopback URLs. Default voice alloy is a compatibility alias, not an actual OpenAI voice. Do not claim VoiceStudio is installed merely from this contract. Clone voices only with authorization.

Sources: https://github.com/debpalash/VoiceStudio/blob/main/docs/agentic-voice.md and https://github.com/debpalash/VoiceStudio/blob/main/docs/mcp.md.
