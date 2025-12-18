#!/usr/bin/env python3
"""
Atomic Habits Voice Reader - Voice-controlled audiobook using Nova Sonic.
Say things like "start reading" or "read from paragraph 10" to begin.
"""

import asyncio
import base64
import json
import uuid
import pyaudio
from pathlib import Path
from aws_sdk_bedrock_runtime.client import BedrockRuntimeClient, InvokeModelWithBidirectionalStreamOperationInput
from aws_sdk_bedrock_runtime.models import InvokeModelWithBidirectionalStreamInputChunk, BidirectionalInputPayloadPart
from aws_sdk_bedrock_runtime.config import Config
from smithy_aws_core.identity.environment import EnvironmentCredentialsResolver

# Audio configuration
INPUT_SAMPLE_RATE = 16000
OUTPUT_SAMPLE_RATE = 24000
CHANNELS = 1
FORMAT = pyaudio.paInt16
CHUNK_SIZE = 1024


class VoiceReader:
    def __init__(self, book_path: str, model_id='amazon.nova-sonic-v1:0', region='us-east-1'):
        self.model_id = model_id
        self.region = region
        self.book_path = Path(book_path)
        self.client = None
        self.stream = None
        self.response_task = None
        self.is_active = False
        self.prompt_name = str(uuid.uuid4())
        self.content_name = str(uuid.uuid4())
        self.audio_content_name = str(uuid.uuid4())
        self.audio_queue = asyncio.Queue()
        self.role = None
        self.display_assistant_text = False

        # Book content
        self.paragraphs = []
        self.current_paragraph = 0
        self._load_book()

        # Tool handling
        self.tool_name = ""
        self.tool_use_id = ""
        self.tool_content = {}

    def _load_book(self):
        if self.book_path.exists():
            content = self.book_path.read_text(encoding='utf-8')
            self.paragraphs = [
                p.strip() for p in content.split('\n\n')
                if p.strip() and len(p.strip()) > 20
            ]
            print(f"Loaded {len(self.paragraphs)} paragraphs")
        else:
            print(f"Error: Book not found at {self.book_path}")

    def _initialize_client(self):
        config = Config(
            endpoint_uri=f"https://bedrock-runtime.{self.region}.amazonaws.com",
            region=self.region,
            aws_credentials_identity_resolver=EnvironmentCredentialsResolver(),
        )
        self.client = BedrockRuntimeClient(config=config)

    def _get_system_prompt(self):
        return f"""You are an audiobook narrator for "Atomic Habits" by James Clear.

CURRENT POSITION: Paragraph {self.current_paragraph + 1} of {len(self.paragraphs)}

YOUR JOB:
When the user asks you to read or start, use the getParagraph tool to get the text, then read it aloud word for word. Read naturally and clearly like a professional narrator.

COMMANDS YOU RESPOND TO:
- "start reading" or "begin" → Read from current position
- "read paragraph 5" or "go to paragraph 10" → Jump to that paragraph
- "next" or "continue" → Read the next paragraph
- "stop" or "pause" → Stop reading and wait

IMPORTANT:
- Use the getParagraph tool to get the actual text to read
- Read the text EXACTLY as written - don't summarize or paraphrase
- After finishing a paragraph, WAIT for the user to say "next" or "continue" before getting the next one
- Do NOT automatically get the next paragraph - always wait for the user's command
- Take your time reading - speak at a comfortable audiobook pace

When you start, greet the user briefly and ask where they'd like to start."""

    def _get_tool_config(self):
        schema = json.dumps({
            "type": "object",
            "properties": {
                "paragraph_number": {
                    "type": "integer",
                    "description": "The paragraph number to retrieve (1-indexed)"
                }
            },
            "required": ["paragraph_number"]
        })

        return {
            "tools": [
                {
                    "toolSpec": {
                        "name": "getParagraph",
                        "description": f"Get a paragraph from the book to read aloud. There are {len(self.paragraphs)} paragraphs total.",
                        "inputSchema": {"json": schema}
                    }
                }
            ]
        }

    async def send_event(self, event_json):
        event = InvokeModelWithBidirectionalStreamInputChunk(
            value=BidirectionalInputPayloadPart(bytes_=event_json.encode('utf-8'))
        )
        await self.stream.input_stream.send(event)

    async def start_session(self):
        if not self.client:
            self._initialize_client()

        self.stream = await self.client.invoke_model_with_bidirectional_stream(
            InvokeModelWithBidirectionalStreamOperationInput(model_id=self.model_id)
        )
        self.is_active = True

        # Session start
        session_start = json.dumps({
            "event": {
                "sessionStart": {
                    "inferenceConfiguration": {
                        "maxTokens": 2048,
                        "topP": 0.9,
                        "temperature": 0.7
                    }
                }
            }
        })
        await self.send_event(session_start)

        # Prompt start with tool
        prompt_start = json.dumps({
            "event": {
                "promptStart": {
                    "promptName": self.prompt_name,
                    "textOutputConfiguration": {"mediaType": "text/plain"},
                    "audioOutputConfiguration": {
                        "mediaType": "audio/lpcm",
                        "sampleRateHertz": 24000,
                        "sampleSizeBits": 16,
                        "channelCount": 1,
                        "voiceId": "matthew",
                        "encoding": "base64",
                        "audioType": "SPEECH"
                    },
                    "toolUseOutputConfiguration": {"mediaType": "application/json"},
                    "toolConfiguration": self._get_tool_config()
                }
            }
        })
        await self.send_event(prompt_start)

        # System prompt
        text_start = json.dumps({
            "event": {
                "contentStart": {
                    "promptName": self.prompt_name,
                    "contentName": self.content_name,
                    "type": "TEXT",
                    "interactive": False,
                    "role": "SYSTEM",
                    "textInputConfiguration": {"mediaType": "text/plain"}
                }
            }
        })
        await self.send_event(text_start)

        text_input = json.dumps({
            "event": {
                "textInput": {
                    "promptName": self.prompt_name,
                    "contentName": self.content_name,
                    "content": self._get_system_prompt()
                }
            }
        })
        await self.send_event(text_input)

        text_end = json.dumps({
            "event": {
                "contentEnd": {
                    "promptName": self.prompt_name,
                    "contentName": self.content_name
                }
            }
        })
        await self.send_event(text_end)

        # Start response processing
        self.response_task = asyncio.create_task(self._process_responses())

    async def send_text_prompt(self, text: str):
        """Send a text message to trigger the model."""
        text_content_name = str(uuid.uuid4())

        text_start = json.dumps({
            "event": {
                "contentStart": {
                    "promptName": self.prompt_name,
                    "contentName": text_content_name,
                    "type": "TEXT",
                    "interactive": True,
                    "role": "USER",
                    "textInputConfiguration": {"mediaType": "text/plain"}
                }
            }
        })
        await self.send_event(text_start)

        text_input = json.dumps({
            "event": {
                "textInput": {
                    "promptName": self.prompt_name,
                    "contentName": text_content_name,
                    "content": text
                }
            }
        })
        await self.send_event(text_input)

        text_end = json.dumps({
            "event": {
                "contentEnd": {
                    "promptName": self.prompt_name,
                    "contentName": text_content_name
                }
            }
        })
        await self.send_event(text_end)

    async def start_audio_input(self):
        audio_start = json.dumps({
            "event": {
                "contentStart": {
                    "promptName": self.prompt_name,
                    "contentName": self.audio_content_name,
                    "type": "AUDIO",
                    "interactive": True,
                    "role": "USER",
                    "audioInputConfiguration": {
                        "mediaType": "audio/lpcm",
                        "sampleRateHertz": 16000,
                        "sampleSizeBits": 16,
                        "channelCount": 1,
                        "audioType": "SPEECH",
                        "encoding": "base64"
                    }
                }
            }
        })
        await self.send_event(audio_start)

    async def send_audio_chunk(self, audio_bytes):
        if not self.is_active:
            return
        try:
            blob = base64.b64encode(audio_bytes).decode('utf-8')
            audio_event = json.dumps({
                "event": {
                    "audioInput": {
                        "promptName": self.prompt_name,
                        "contentName": self.audio_content_name,
                        "content": blob
                    }
                }
            })
            await self.send_event(audio_event)
        except Exception as e:
            if self.is_active:
                print(f"[Audio send error: {e}]")

    async def send_tool_result(self, tool_use_id: str, result: dict):
        """Send tool result back to the model."""
        tool_content_name = str(uuid.uuid4())

        tool_start = json.dumps({
            "event": {
                "contentStart": {
                    "promptName": self.prompt_name,
                    "contentName": tool_content_name,
                    "interactive": False,
                    "type": "TOOL",
                    "role": "TOOL",
                    "toolResultInputConfiguration": {
                        "toolUseId": tool_use_id,
                        "type": "TEXT",
                        "textInputConfiguration": {"mediaType": "text/plain"}
                    }
                }
            }
        })
        await self.send_event(tool_start)

        tool_result = json.dumps({
            "event": {
                "toolResult": {
                    "promptName": self.prompt_name,
                    "contentName": tool_content_name,
                    "content": json.dumps(result)
                }
            }
        })
        await self.send_event(tool_result)

        tool_end = json.dumps({
            "event": {
                "contentEnd": {
                    "promptName": self.prompt_name,
                    "contentName": tool_content_name
                }
            }
        })
        await self.send_event(tool_end)

    async def end_session(self):
        if not self.is_active:
            return
        self.is_active = False
        try:
            prompt_end = json.dumps({"event": {"promptEnd": {"promptName": self.prompt_name}}})
            await self.send_event(prompt_end)
            session_end = json.dumps({"event": {"sessionEnd": {}}})
            await self.send_event(session_end)
            await self.stream.input_stream.close()
        except:
            pass

    async def _process_responses(self):
        try:
            while self.is_active:
                try:
                    output = await self.stream.await_output()
                    result = await output[1].receive()

                    if result.value and result.value.bytes_:
                        response_data = result.value.bytes_.decode('utf-8')
                        json_data = json.loads(response_data)

                        if 'event' in json_data:
                            event = json_data['event']

                            if 'contentStart' in event:
                                content_start = event['contentStart']
                                self.role = content_start.get('role')
                                if 'additionalModelFields' in content_start:
                                    fields = json.loads(content_start['additionalModelFields'])
                                    self.display_assistant_text = fields.get('generationStage') == 'SPECULATIVE'

                            elif 'textOutput' in event:
                                text = event['textOutput']['content']
                                if self.role == "ASSISTANT" and self.display_assistant_text:
                                    print(f"Narrator: {text}")
                                elif self.role == "USER":
                                    print(f"You: {text}")

                            elif 'audioOutput' in event:
                                audio_content = event['audioOutput']['content']
                                audio_bytes = base64.b64decode(audio_content)
                                await self.audio_queue.put(audio_bytes)

                            elif 'toolUse' in event:
                                self.tool_name = event['toolUse']['toolName']
                                self.tool_use_id = event['toolUse']['toolUseId']
                                self.tool_content = event['toolUse']
                                print(f"[Getting paragraph...]")

                            elif 'contentEnd' in event and event.get('contentEnd', {}).get('type') == 'TOOL':
                                await self._handle_tool()

                except Exception as inner_e:
                    if self.is_active and "Timed out" not in str(inner_e):
                        print(f"[Error: {inner_e}]")
                    if "Timed out" in str(inner_e):
                        print(f"\n[Connection timed out]")
                        self.is_active = False
                        break

        except Exception as e:
            if self.is_active:
                print(f"Response error: {e}")

    async def _handle_tool(self):
        """Handle getParagraph tool."""
        content = self.tool_content.get('content', '{}')
        try:
            params = json.loads(content) if isinstance(content, str) else content
        except:
            params = {}

        para_num = params.get('paragraph_number', self.current_paragraph + 1)
        idx = para_num - 1  # Convert to 0-indexed

        if 0 <= idx < len(self.paragraphs):
            self.current_paragraph = idx
            paragraph_text = self.paragraphs[idx]
            print(f"\n{'='*60}")
            print(f"PARAGRAPH {para_num}/{len(self.paragraphs)}")
            print(f"{'='*60}")
            print(paragraph_text[:200] + "..." if len(paragraph_text) > 200 else paragraph_text)
            print(f"{'='*60}\n")

            await self.send_tool_result(self.tool_use_id, {
                "paragraph_number": para_num,
                "total_paragraphs": len(self.paragraphs),
                "text": paragraph_text,
                "instruction": "Read this text aloud exactly as written at a comfortable pace. When done, wait silently for the user to say 'next' or 'continue'."
            })
        else:
            await self.send_tool_result(self.tool_use_id, {
                "error": f"Paragraph {para_num} not found. Valid range: 1-{len(self.paragraphs)}"
            })

    async def play_audio(self):
        p = pyaudio.PyAudio()
        stream = p.open(
            format=FORMAT,
            channels=CHANNELS,
            rate=OUTPUT_SAMPLE_RATE,
            output=True
        )

        try:
            while self.is_active:
                try:
                    audio_data = await asyncio.wait_for(self.audio_queue.get(), timeout=0.1)
                    stream.write(audio_data)
                except asyncio.TimeoutError:
                    continue
        except Exception as e:
            print(f"Audio error: {e}")
        finally:
            stream.stop_stream()
            stream.close()
            p.terminate()

    async def capture_audio_continuous(self):
        """Capture mic audio continuously."""
        p = pyaudio.PyAudio()
        stream = p.open(
            format=FORMAT,
            channels=CHANNELS,
            rate=INPUT_SAMPLE_RATE,
            input=True,
            frames_per_buffer=CHUNK_SIZE
        )

        try:
            while self.is_active:
                try:
                    audio_data = stream.read(CHUNK_SIZE, exception_on_overflow=False)
                    await self.send_audio_chunk(audio_data)
                    await asyncio.sleep(0.001)
                except Exception as e:
                    if self.is_active:
                        print(f"[Capture error: {e}]")
                    await asyncio.sleep(0.05)
        except Exception as e:
            if self.is_active:
                print(f"Capture error: {e}")
        finally:
            stream.stop_stream()
            stream.close()
            p.terminate()


async def main():
    print("\n" + "="*60)
    print("  ATOMIC HABITS VOICE READER")
    print("="*60)
    print("\nSay 'start reading' or 'read from paragraph 5' to begin.")
    print("Say 'next' to continue, 'stop' to pause.")
    print("Press Enter to exit.\n")

    script_dir = Path(__file__).parent
    book_path = script_dir / "docs" / "atomic-habits-book.md"

    reader = VoiceReader(book_path=str(book_path))
    if not reader.paragraphs:
        print("Error: No book content")
        return

    print("Starting session...")
    await reader.start_session()

    # Start playback
    playback_task = asyncio.create_task(reader.play_audio())

    # Trigger greeting (like working script)
    await reader.send_text_prompt("Hello! Please introduce yourself as the Atomic Habits audiobook narrator and ask where I'd like to start.")

    # Start audio input
    await reader.start_audio_input()

    # Wait for greeting
    await asyncio.sleep(3)

    # Start mic capture
    capture_task = asyncio.create_task(reader.capture_audio_continuous())

    print("Listening... speak into your microphone.")
    print("-"*60)

    # Wait for Enter
    await asyncio.get_event_loop().run_in_executor(None, input)

    # Cleanup
    reader.is_active = False

    for task in [playback_task, capture_task]:
        if not task.done():
            task.cancel()

    await reader.end_session()
    if reader.response_task and not reader.response_task.done():
        reader.response_task.cancel()

    print("\nDone.")


if __name__ == "__main__":
    asyncio.run(main())
