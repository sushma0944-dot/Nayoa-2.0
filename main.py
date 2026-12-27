import discord
from discord.ext import commands
import os

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents
)

@bot.event
async def on_ready():
    print(f"Nayoa 2.0 online as {bot.user}")

@bot.command()
async def ping(ctx):
    await ctx.send("Nayoa 2.0 is online! 🥀")

@bot.command()
async def hello(ctx):
    await ctx.send(f"Hello {ctx.author.mention}!")

bot.run(os.environ["DISCORD_TOKEN"])
