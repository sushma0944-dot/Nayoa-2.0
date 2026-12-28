
import discord
from discord.ext import commands
import os

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents,
    help_command=None
)

@bot.event
async def on_ready():
    print(f"NAYOA 2.0 online as {bot.user}")

@bot.command()
async def ping(ctx):
    await ctx.send(f"Pong! {round(bot.latency * 1000)}ms 🥀")

@bot.command()
async def hello(ctx):
    await ctx.send(f"Hello {ctx.author.mention}!")

@bot.command()
async def help(ctx):
    embed = discord.Embed(
        title="🥀 NAYOA 2.0",
        description=(
            "Hi! This is NAYOA 2.0, a Discord bot. 🥀\n\n"
            "If you need any help, contact @scriptwr159 "
            "or contact Bunniy."
        ),
        color=discord.Color.blurple()
    )

    embed.add_field(
        name="⚙️ General",
        value="`!ping` - Check latency\n"
              "`!hello` - Say hello",
        inline=False
    )

    embed.set_footer(text="NAYOA 2.0")

    await ctx.send(embed=embed)

bot.run(os.environ["DISCORD_TOKEN"])
 

