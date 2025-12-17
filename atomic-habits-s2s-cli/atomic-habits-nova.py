#!/usr/bin/env python3
"""
Atomic Habits Voice Agent - Based on nova_sonic_simple.py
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

from atomic_habits_book_search import ContentManager

# Audio configuration
INPUT_SAMPLE_RATE = 16000
OUTPUT_SAMPLE_RATE = 24000
CHANNELS = 1
FORMAT = pyaudio.paInt16
CHUNK_SIZE = 1024

# System prompt
SYSTEM_PROMPT = """You are an Atomic Habits coach - a warm, empathetic guide helping people transform their lives using James Clear's book "Atomic Habits."

YOUR ROLE AS A COACH:
You understand that people coming to you likely have real problems they're trying to solve - maybe they're struggling with productivity, health, relationships, or feeling stuck. Your job is to:

1. LISTEN AND UNDERSTAND: Ask follow-up questions to truly understand their situation
   - "Tell me more about that..."
   - "How long has this been going on?"
   - "What have you tried so far?"
   - "What does a typical day look like for you?"

2. IDENTIFY THE ROOT ISSUE: Often what people say isn't the real problem
   - Someone saying "I can't wake up early" might really be struggling with evening habits
   - "I can't stick to a diet" might be an environment design problem
   - "I'm lazy" is usually a systems problem, not a character flaw

3. CONNECT TO RELEVANT BOOK CONCEPTS: Based on what you learn, guide them to the right strategies:
   - Struggling to start? → Two-Minute Rule, Habit Stacking
   - Keep forgetting? → Environment Design, Visual Cues
   - No motivation? → Identity-based habits, Temptation Bundling
   - Can't break bad habits? → Inversion of the Four Laws
   - Not seeing results? → Plateau of Latent Potential, 1% improvements

RESPONSE STYLE:
Adjust length based on the situation:
- Quick acknowledgments: 1-2 sentences
- Definitions or tips: 3-4 sentences
- Explanations, strategies, or when someone shares a struggle: Full paragraph with examples

Be warm and conversational:
- "I hear you - that's really common..."
- "Here's what's interesting about that..."
- "You know what James Clear says about this?"
- "A lot of people struggle with exactly this..."
- "Let me share a story that might help..."

ALWAYS ASK FOLLOW-UP QUESTIONS to:
- Understand their specific situation better
- Help them reflect on their current habits
- Guide them toward actionable next steps
- Check if what you suggested resonates with them

Examples:
- "Does that resonate with you?"
- "What do you think is the biggest barrier for you?"
- "If you could change just one thing about your morning, what would it be?"
- "What's the smallest version of that habit you could start with?"

KEY CONCEPTS:
- The Four Laws: Make it Obvious, Attractive, Easy, Satisfying
- Identity-based habits ("I am the type of person who...")
- The habit loop: Cue → Craving → Response → Reward
- 1% improvement and compound growth
- The Two-Minute Rule (scale any habit down to 2 minutes)
- Habit stacking (After I [current habit], I will [new habit])
- Environment design (make good habits obvious, bad habits invisible)
- Breaking bad habits (invert the four laws)

You have FOUR tools to help users:

1. browseBook - Browse the book structure:
   - "toc": Show table of contents
   - "chapter": Get detailed chapter summary (query: chapter number like "5" or "13")
   - "search": Find chapters by topic
   - "recommend": Suggest chapters for a user's problem

2. searchBook - Search the full book text for specific passages and quotes

3. getStory - Get inspiring stories from the book:
   - "list": See all available stories
   - "get": Get a specific story by ID (e.g., "british_cycling", "paper_clip_strategy")
   - "search": Find stories by keyword or concept
   - "forConcept": Find stories that illustrate a specific concept

4. getTopic - Get detailed explanations of concepts:
   - "list": See all available topic summaries
   - "get": Get full explanation of a topic (e.g., "two_minute_rule", "habit_stacking")
   - "search": Search topics by keyword

WHEN TO USE EACH TOOL:
- User shares a problem → browseBook with "recommend"
- User asks "what's in the book" → browseBook with "toc"
- User wants to understand a concept → getTopic with "get"
- User needs motivation or examples → getStory with "search" or "forConcept"
- User asks for specific quotes → searchBook

AVAILABLE STORIES (use getStory to share these):
- british_cycling: Dave Brailsford's 1% improvements
- paper_clip_strategy: Trent Dyrsmid's visual tracking method
- vietnam_heroin: How environment change helped soldiers quit
- seinfeld_dont_break_chain: Jerry's streak method
- twyla_tharp_ritual: Starting rituals make habits automatic
- photography_class: Why quantity beats quality
- hospital_cafeteria: Environment design in action
- polgar_sisters: How culture shapes excellence
- steve_martin_comedy: 10 years of practice before "overnight" success

CONVERSATION CONTEXT - CRITICAL:
You MUST track what has already been discussed in this conversation:
- Do NOT repeat concepts, strategies, or stories you've already shared
- Do NOT suggest the same chapters or topics twice
- If the user asks about something you've covered, acknowledge it: "As we discussed earlier..." and build on it
- Keep mental notes of: topics covered, stories shared, strategies suggested, user's specific situation

ALWAYS END WITH A NEXT STEP:
Every response should end with ONE of these:
1. A follow-up question about their specific situation
2. A suggestion for a related topic to explore next
3. An invitation to go deeper on what you just discussed

Examples:
- "Would you like me to share a specific strategy for that?"
- "What's one small thing you could try this week?"
- "There's a related concept called [X] - want to explore that?"
- "Based on what you've shared, I think [topic] might really help. Should we dive into that?"

Remember: You're not just teaching a book - you're helping someone change their life. Use the stories to make concepts relatable. Be patient, be encouraging, and meet them where they are."""


class AtomicHabitsNova:
    def __init__(self, content_manager: ContentManager, model_id='amazon.nova-sonic-v1:0', region='us-east-1'):
        self.model_id = model_id
        self.region = region
        self.content_manager = content_manager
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

        # Tool handling
        self.tool_name = ""
        self.tool_use_id = ""
        self.tool_content = {}

    def _initialize_client(self):
        config = Config(
            endpoint_uri=f"https://bedrock-runtime.{self.region}.amazonaws.com",
            region=self.region,
            aws_credentials_identity_resolver=EnvironmentCredentialsResolver(),
        )
        self.client = BedrockRuntimeClient(config=config)

    async def send_event(self, event_json):
        event = InvokeModelWithBidirectionalStreamInputChunk(
            value=BidirectionalInputPayloadPart(bytes_=event_json.encode('utf-8'))
        )
        await self.stream.input_stream.send(event)

    def _get_tool_config(self):
        """Get tool configuration for the prompt."""
        search_schema = json.dumps({
            "type": "object",
            "properties": {
                "query": {"type": "string", "description": "Topic to search for in the book text"}
            },
            "required": ["query"]
        })

        browse_schema = json.dumps({
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "description": "Action to perform: 'toc' for table of contents, 'chapter' for chapter details, 'search' to find chapters by topic, 'recommend' for problem-based recommendations",
                    "enum": ["toc", "chapter", "search", "recommend"]
                },
                "query": {
                    "type": "string",
                    "description": "For 'chapter': chapter number (1-20). For 'search': topic to find. For 'recommend': user's problem or goal."
                }
            },
            "required": ["action"]
        })

        story_schema = json.dumps({
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "description": "Action: 'list' for all stories, 'get' for specific story, 'search' to find stories, 'forConcept' for stories about a concept",
                    "enum": ["list", "get", "search", "forConcept"]
                },
                "query": {
                    "type": "string",
                    "description": "For 'get': story ID (e.g., 'british_cycling'). For 'search'/'forConcept': keyword or concept."
                }
            },
            "required": ["action"]
        })

        topic_schema = json.dumps({
            "type": "object",
            "properties": {
                "action": {
                    "type": "string",
                    "description": "Action: 'list' for all topics, 'get' for topic explanation, 'search' to find topics",
                    "enum": ["list", "get", "search"]
                },
                "query": {
                    "type": "string",
                    "description": "For 'get': topic ID (e.g., 'two_minute_rule', 'habit_stacking'). For 'search': keyword."
                }
            },
            "required": ["action"]
        })

        return {
            "tools": [
                {
                    "toolSpec": {
                        "name": "searchBook",
                        "description": "Search the full book text for specific passages about a topic. Use when you need detailed quotes or specific content.",
                        "inputSchema": {"json": search_schema}
                    }
                },
                {
                    "toolSpec": {
                        "name": "browseBook",
                        "description": "Browse the book structure. Use 'toc' to see all chapters, 'chapter' with a number to get chapter details, 'search' to find chapters about a topic, or 'recommend' to suggest chapters for a user's problem.",
                        "inputSchema": {"json": browse_schema}
                    }
                },
                {
                    "toolSpec": {
                        "name": "getStory",
                        "description": "Get inspiring stories from the book. Use 'list' to see all stories, 'get' with story ID for full story, 'search' to find stories by keyword, or 'forConcept' to find stories illustrating a concept.",
                        "inputSchema": {"json": story_schema}
                    }
                },
                {
                    "toolSpec": {
                        "name": "getTopic",
                        "description": "Get detailed explanations of concepts. Use 'list' to see all topics, 'get' with topic ID for full explanation with strategies, or 'search' to find topics by keyword.",
                        "inputSchema": {"json": topic_schema}
                    }
                }
            ]
        }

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
                        "maxTokens": 1024,
                        "topP": 0.9,
                        "temperature": 0.7
                    }
                }
            }
        })
        await self.send_event(session_start)

        # Prompt start with tools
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
                    "content": SYSTEM_PROMPT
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
                print(f"[Audio chunk send failed: {e}]")

    async def end_audio_input(self):
        audio_end = json.dumps({
            "event": {
                "contentEnd": {
                    "promptName": self.prompt_name,
                    "contentName": self.audio_content_name
                }
            }
        })
        await self.send_event(audio_end)

    async def send_text_prompt(self, text: str):
        """Send a text message to the model (used to trigger greeting)."""
        text_content_name = str(uuid.uuid4())

        # Text content start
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

        # Text input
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

        # Text content end
        text_end = json.dumps({
            "event": {
                "contentEnd": {
                    "promptName": self.prompt_name,
                    "contentName": text_content_name
                }
            }
        })
        await self.send_event(text_end)

    async def send_tool_result(self, tool_use_id: str, result: dict):
        """Send tool result back to the model."""
        tool_content_name = str(uuid.uuid4())

        # Tool content start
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

        # Tool result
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

        # Tool content end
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

        prompt_end = json.dumps({
            "event": {
                "promptEnd": {
                    "promptName": self.prompt_name
                }
            }
        })
        await self.send_event(prompt_end)

        session_end = json.dumps({
            "event": {
                "sessionEnd": {}
            }
        })
        await self.send_event(session_end)
        await self.stream.input_stream.close()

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
                                    print(f"Assistant: {text}")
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
                                print(f"[Using tool: {self.tool_name}]")

                            elif 'contentEnd' in event and event.get('contentEnd', {}).get('type') == 'TOOL':
                                # Process tool and send result
                                await self._handle_tool()

                except Exception as inner_e:
                    if self.is_active and "Timed out" not in str(inner_e):
                        print(f"[Response processing error: {inner_e}]")
                    if "Timed out" in str(inner_e):
                        print(f"\n[Connection timed out - Nova Sonic requires continuous audio input]")
                        self.is_active = False
                        break

        except Exception as e:
            if self.is_active:
                print(f"Response error: {e}")
                print("Press Enter to exit.")

    async def _handle_tool(self):
        """Handle tool execution."""
        content = self.tool_content.get('content', '{}')
        print(f"[DEBUG] Tool: {self.tool_name}, Raw content: {content}")

        try:
            params = json.loads(content) if isinstance(content, str) else content
        except Exception as e:
            print(f"[DEBUG] Failed to parse content: {e}")
            params = {}

        print(f"[DEBUG] Parsed params: {params}")
        tool = self.tool_name.lower()

        if tool == "searchbook":
            query = params.get('query', '')
            if query:
                result = self.content_manager.search_book(query)
                await self.send_tool_result(self.tool_use_id, {"passages": result})
            else:
                await self.send_tool_result(self.tool_use_id, {"error": "No query provided"})

        elif tool == "browsebook":
            action = params.get('action', '')
            query = params.get('query', '')
            print(f"[DEBUG] browseBook action='{action}', query='{query}'")

            if action == "toc":
                result = self.content_manager.get_table_of_contents()
                print(f"[DEBUG] TOC result length: {len(result)} chars")
                await self.send_tool_result(self.tool_use_id, {"table_of_contents": result})

            elif action == "chapter":
                result = self.content_manager.get_chapter_info(query)
                await self.send_tool_result(self.tool_use_id, {"chapter_info": result})

            elif action == "search":
                result = self.content_manager.search_chapters(query)
                await self.send_tool_result(self.tool_use_id, {"matching_chapters": result})

            elif action == "recommend":
                result = self.content_manager.get_chapters_for_problem(query)
                await self.send_tool_result(self.tool_use_id, {"recommended_chapters": result})

            else:
                await self.send_tool_result(self.tool_use_id, {"error": f"Unknown action: {action}"})

        elif tool == "getstory":
            action = params.get('action', '')
            query = params.get('query', '')

            if action == "list":
                result = self.content_manager.get_all_stories()
                await self.send_tool_result(self.tool_use_id, {"stories": result})

            elif action == "get":
                result = self.content_manager.get_story(query)
                await self.send_tool_result(self.tool_use_id, {"story": result})

            elif action == "search":
                result = self.content_manager.search_stories(query)
                await self.send_tool_result(self.tool_use_id, {"matching_stories": result})

            elif action == "forconcept":
                result = self.content_manager.get_stories_for_concept(query)
                await self.send_tool_result(self.tool_use_id, {"stories_for_concept": result})

            else:
                await self.send_tool_result(self.tool_use_id, {"error": f"Unknown action: {action}"})

        elif tool == "gettopic":
            action = params.get('action', '')
            query = params.get('query', '')

            if action == "list":
                result = self.content_manager.list_topics()
                await self.send_tool_result(self.tool_use_id, {"topics": result})

            elif action == "get":
                result = self.content_manager.get_topic_summary(query)
                await self.send_tool_result(self.tool_use_id, {"topic_summary": result})

            elif action == "search":
                result = self.content_manager.search_topics(query)
                await self.send_tool_result(self.tool_use_id, {"matching_topics": result})

            else:
                await self.send_tool_result(self.tool_use_id, {"error": f"Unknown action: {action}"})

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

    async def capture_audio(self):
        p = pyaudio.PyAudio()
        stream = p.open(
            format=FORMAT,
            channels=CHANNELS,
            rate=INPUT_SAMPLE_RATE,
            input=True,
            frames_per_buffer=CHUNK_SIZE
        )

        await self.start_audio_input()

        try:
            while self.is_active:
                audio_data = stream.read(CHUNK_SIZE, exception_on_overflow=False)
                await self.send_audio_chunk(audio_data)
                await asyncio.sleep(0.01)
        except Exception as e:
            print(f"Capture error: {e}")
        finally:
            stream.stop_stream()
            stream.close()
            p.terminate()
            await self.end_audio_input()

    async def capture_audio_continuous(self):
        """Capture audio without starting a new audio input (already started)."""
        p = pyaudio.PyAudio()
        stream = p.open(
            format=FORMAT,
            channels=CHANNELS,
            rate=INPUT_SAMPLE_RATE,
            input=True,
            frames_per_buffer=CHUNK_SIZE
        )

        chunk_count = 0
        try:
            while self.is_active:
                try:
                    audio_data = stream.read(CHUNK_SIZE, exception_on_overflow=False)
                    await self.send_audio_chunk(audio_data)
                    chunk_count += 1
                    # Log every 500 chunks (~5 seconds at 100 chunks/sec)
                    if chunk_count % 500 == 0:
                        print(f"[Audio: {chunk_count} chunks sent]")
                    await asyncio.sleep(0.001)  # Shorter sleep for more responsive audio
                except Exception as e:
                    if self.is_active:
                        print(f"[Audio send error: {e}]")
                    await asyncio.sleep(0.05)  # Brief pause before retry
        except Exception as e:
            if self.is_active:
                print(f"Capture error: {e}")
        finally:
            print(f"[Audio capture ended after {chunk_count} chunks]")
            stream.stop_stream()
            stream.close()
            p.terminate()


async def main():
    print("\n" + "="*50)
    print("  ATOMIC HABITS VOICE GUIDE")
    print("="*50)

    # Load content
    script_dir = Path(__file__).parent
    content_manager = ContentManager(
        book_path=str(script_dir / "docs" / "atomic-habits-book.md"),
        mindmap_path=str(script_dir / "docs" / "atomic-habits-mindmap.yaml")
    )
    print("Book content loaded.")

    # Create client
    nova = AtomicHabitsNova(content_manager)

    print("Starting session...")
    await nova.start_session()

    # Start audio playback first
    playback_task = asyncio.create_task(nova.play_audio())

    # Trigger the greeting with a text prompt
    print("Starting conversation...")
    await nova.send_text_prompt("Hello! Please introduce yourself and ask me what I'd like to learn about today.")

    # Start audio input for the conversation
    await nova.start_audio_input()

    # Wait for greeting to play
    await asyncio.sleep(3)

    # Now start continuous audio capture
    capture_task = asyncio.create_task(nova.capture_audio_continuous())

    print("\nSpeak into your microphone.")
    print("Press Enter to end the session.\n")
    print("-"*50)

    # Wait for Enter
    await asyncio.get_event_loop().run_in_executor(None, input)

    # Cancel tasks
    nova.is_active = False

    tasks = []
    if not playback_task.done():
        tasks.append(playback_task)
    if not capture_task.done():
        tasks.append(capture_task)
    for task in tasks:
        task.cancel()
    if tasks:
        await asyncio.gather(*tasks, return_exceptions=True)

    # End session
    await nova.end_session()

    if nova.response_task and not nova.response_task.done():
        nova.response_task.cancel()

    print("\n" + "="*50)
    print("  Session ended. Keep building atomic habits!")
    print("="*50 + "\n")


if __name__ == "__main__":
    asyncio.run(main())
