import os
from livekit import agents
from livekit.agents import AgentSession, Agent, RoomInputOptions
from livekit.plugins import google, noise_cancellation
from prompt import AGENT_INSTRUCTION, AGENT_RESPONSE

# ---------------------------
# Hardcoded Livekit and Google API keys
# ---------------------------
LIVEKIT_URL = "your LIVEKIT_URL"
LIVEKIT_API_KEY = "YOUT_LIVEKIT_API_KEY"
LIVEKIT_API_SECRET = "YOUR_LIVEKIT_API_SECRET"
GOOGLE_API_KEY = "YOUR_GOOGLE_API_KEY"

# Set the Livekit URL as an environment variable (needed by WorkerOptions)
os.environ["LIVEKIT_URL"] = LIVEKIT_URL


class Assistant(Agent):
    def __init__(self) -> None:
        super().__init__(instructions=AGENT_INSTRUCTION)


async def entrypoint(ctx: agents.JobContext):
    # Create session with Google Gemini Realtime LLM
    session = AgentSession(
        llm=google.beta.realtime.RealtimeModel(
            model="gemini-2.0-flash-exp",
            voice="Puck",
            temperature=0.8,
            instructions=AGENT_INSTRUCTION,
            api_key=GOOGLE_API_KEY,  # Google API key
        ),
    )

    # Start agent session with Livekit room
    await session.start(
        room=ctx.room,
        agent=Assistant(),
        room_input_options=RoomInputOptions(
            noise_cancellation=noise_cancellation.BVC(),
        ),
    )

    # Generate initial reply
    await session.generate_reply(
        instructions=AGENT_RESPONSE
    )


if __name__ == "__main__":
    # Start Livekit worker with hardcoded API credentials
    agents.cli.run_app(
        agents.WorkerOptions(
            entrypoint_fnc=entrypoint,
            api_key=LIVEKIT_API_KEY,       # Livekit API Key
            api_secret=LIVEKIT_API_SECRET, # Livekit API Secret
        )
    )
