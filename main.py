
import discord
from discord.ext import commands
import os

OWNER_ID = 1504060916575113307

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
              "`!hello` - Say hello\n"
              "`!dm @user message` - Owner-only DM",
        inline=False
    )

    embed.set_footer(text="NAYOA 2.0")
    await ctx.send(embed=embed)


@bot.command()
@commands.cooldown(1, 10, commands.BucketType.user)
async def dm(ctx, member: discord.Member, *, message: str):

    if ctx.author.id != OWNER_ID:
        return await ctx.send("❌ You are not authorized to use this command.")

    try:
        await member.send(
            f"📩 **Message from NAYOA 2.0**\n\n{message}"
        )
        await ctx.send(f"✅ DM sent to {member.display_name}!")

    except discord.Forbidden:
        await ctx.send("❌ This member cannot receive DMs from the bot.")

    except discord.HTTPException:
        await ctx.send("❌ Message could not be delivered.")


bot.run(os.environ["DISCORD_TOKEN"])

 

