import discord
from discord import app_commands
from discord.ext import commands
from dotenv import load_dotenv
import os

# Load the bot token from .env
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

# Your KHAETA Discord server ID
GUILD_ID = 1576027640865759294
GUILD = discord.Object(id=GUILD_ID)

# Bot setup
intents = discord.Intents.default()
bot = commands.Bot(command_prefix="!", intents=intents)


# When the bot starts
@bot.event
async def on_ready():
    print("===================================")
    print(" KHAETA ACADEMY ASSISTANT")
    print("===================================")
    print(f"Logged in as: {bot.user}")

    try:
        synced = await bot.tree.sync(guild=GUILD)
        print(f"Successfully synced {len(synced)} commands!")

    except Exception as error:
        print(f"Failed to sync commands: {error}")

    print("STATUS: ONLINE")
    print("===================================")

# /ping command
@bot.tree.command(
    name="ping",
    description="Check if the academy bot is responding.",
    guild=GUILD
)
async def ping(interaction: discord.Interaction):
    await interaction.response.send_message(
        "Pong! KHAETA Academy Assistant is operational."
    )


# /help command
@bot.tree.command(
    name="help",
    description="View the academy bot's available commands.",
    guild=GUILD
)
async def help_command(interaction: discord.Interaction):
    embed = discord.Embed(
        title="KHAETA Academy Assistant",
        description="Available bot commands:",
        color=discord.Color.dark_blue()
    )

    embed.add_field(
        name="/ping",
        value="Check whether the bot is online.",
        inline=False
    )

    embed.add_field(
        name="/help",
        value="Display the available bot commands.",
        inline=False
    )

    embed.add_field(
        name="/say",
        value="Make the bot send a message.",
        inline=False
    )

    embed.set_footer(text="Katherina Hydro Electric Advanced Training Academy")

    await interaction.response.send_message(embed=embed)


# /say command
@bot.tree.command(
    name="say",
    description="Make the bot send a message.",
    guild=GUILD
)
@app_commands.describe(message="The message you want the bot to send.")
async def say(interaction: discord.Interaction, message: str):
    channel = interaction.channel
    if channel is None:
        await interaction.response.send_message(
            "I can't access this channel to send the message.",
            ephemeral=True
        )
        return

    chunks = []
    remaining = message
    while len(remaining) > 2000:
        split_at = max(
            remaining.rfind("\n", 0, 2000),
            remaining.rfind(" ", 0, 2000)
        )
        if split_at > 0:
            chunks.append(remaining[:split_at + 1])
            remaining = remaining[split_at + 1:]
        else:
            chunks.append(remaining[:2000])
            remaining = remaining[2000:]
    chunks.append(remaining)

    await interaction.response.defer(ephemeral=True)
    try:
        for chunk in chunks:
            await channel.send(
                chunk,
                allowed_mentions=discord.AllowedMentions.none()
            )
    except discord.HTTPException:
        await interaction.edit_original_response(
            content=(
                "I couldn't send all parts of the message. Some earlier "
                "parts may already be posted; check the bot's channel "
                "permissions and try again."
            )
        )
        return

    await interaction.delete_original_response()


# Start the bot
if not TOKEN:
    raise ValueError("DISCORD_TOKEN was not found in your .env file.")

bot.run(TOKEN)