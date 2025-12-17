# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is a **PDF Voice Agent** project that enables conversational learning from PDF documents using Amazon Nova Sonic for real-time speech-to-speech interactions. The goal is to segment PDF content for RAG-based retrieval and facilitate natural voice conversations to learn concepts from books.

The codebase currently contains sample implementations of Nova Sonic bidirectional streaming that will serve as the foundation for the voice agent.

## Commands

```bash
# Setup
python -m venv .venv
source .venv/bin/activate  # macOS/Linux
pip install -r requirements.txt --force-reinstall

# Required: Set AWS credentials before running
export AWS_ACCESS_KEY_ID="your-access-key"
export AWS_SECRET_ACCESS_KEY="your-secret-key"
export AWS_DEFAULT_REGION="us-east-1"

# Run implementations
python nova_sonic_simple.py      # Basic event structure demo (no barge-in)
python nova_sonic.py             # Full bidirectional with barge-in support
python nova_sonic.py --debug     # Verbose logging
python nova_sonic_tool_use.py    # With tool integration examples
```

## Architecture

### Core Components

**BedrockStreamManager** - Manages the bidirectional WebSocket-like stream with AWS Bedrock Nova Sonic. Handles:
- Session lifecycle (sessionStart → promptStart → content events → sessionEnd)
- Audio input encoding (base64 LPCM at 16kHz)
- Audio output decoding (24kHz)
- Barge-in detection via `{ "interrupted" : true }` text events
- Tool use request/response flow (in tool_use variant)

**AudioStreamer** - Handles PyAudio streams for microphone capture and speaker playback:
- Uses callback-based input for non-blocking mic capture
- Manages async output queue for response audio playback
- Coordinates with BedrockStreamManager's barge-in flag to clear audio queue on interruption

### Event Flow

Nova Sonic uses a specific event protocol over the bidirectional stream:
1. `sessionStart` - Initialize with inference config (maxTokens, temperature, topP)
2. `promptStart` - Configure audio output (voice, sample rate) and tool definitions
3. `contentStart` → `textInput`/`audioInput` → `contentEnd` - Send content blocks
4. Response events: `textOutput`, `audioOutput`, `toolUse`
5. `promptEnd` → `sessionEnd` - Clean shutdown

### Tool Use Pattern (nova_sonic_tool_use.py)

Tools are defined in `promptStart.toolConfiguration.tools` with JSON schemas. The flow:
1. Model emits `toolUse` event with toolName, toolUseId, and parameters
2. `contentEnd` with type=TOOL signals tool execution needed
3. Send `TOOL_CONTENT_START_EVENT` → `toolResult` → `contentEnd` back to model
4. Model continues with audio response incorporating tool result

**ToolProcessor** class handles async tool execution (e.g., getDateAndTimeTool, trackOrderTool).

## Audio Configuration

- Input: 16kHz, mono, 16-bit PCM (LPCM), base64 encoded
- Output: 24kHz, mono, 16-bit PCM (LPCM), base64 encoded
- Chunk size: 512-1024 frames per buffer
- Voice options configured via `voiceId` in audioOutputConfiguration (default: "matthew")

## Future Integration Points

For the PDF RAG component:
- System prompt in `initialize_stream()` should be extended with document context
- Tool definitions can include a retrieval tool for semantic search over PDF chunks
- Consider adding conversation history management for multi-turn learning sessions

## Dependencies

- `aws_sdk_bedrock_runtime` - Bedrock streaming client
- `smithy_aws_core` - AWS credential resolution
- `pyaudio` - Audio I/O (requires portaudio: `brew install portaudio` on macOS)
- `rx` - RxPy for reactive streams (used in nova_sonic.py)
- `pytz` - Timezone handling for tool examples

## Known Issues

- Use headphones for testing - PyAudio echo handling causes unexpected interruptions with open speakers
- Python 3.12 required


You can ignore the *.pdf files because they are very large.  