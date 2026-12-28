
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
    await ctx.send(f"🏓 Pong! Latency: {round(bot.latency * 1000)}ms")

@bot.command()
async def hello(ctx):
    await ctx.send(f"Hello {ctx.author.mention}! 🥀")

@bot.command()
async def help(ctx):
    embed = discord.Embed(
        title="NAYOA 2.0 Commands",
        description="Here are my available commands 🥀",
        color=discord.Color.blurple()
    )
    embed.add_field(
        name="General",
        value="`!ping` - Check bot latency\n`!hello` - Say hello\n`!serverinfo` - Server information\n`!userinfo` - Your user information\n`!avatar` - Show your avatar",
        inline=False
    )
    await ctx.send(embed=embed)

@bot.command()
async def serverinfo(ctx):
    guild = ctx.guild
    if guild is None:
        return await ctx.send("This command requires a server.")
    embed = discord.Embed(
        title=guild.name,
        color=discord.Color.blurple()
    )
    embed.add_field(name="Members", value=guild.member_count)
    embed.add_field(name="Owner", value=guild.owner.mention if guild.owner else "Unknown")
    await ctx.send(embed=embed)

@bot.command()
async def userinfo(ctx):
    user = ctx.author
    embed = discord.Embed(
        title="User Information",
        color=discord.Color.blurple()
    )
    embed.set_thumbnail(url=user.display_avatar.url)
    embed.add_field(name="Username", value=user.name)
    embed.add_field(name="User ID", value=user.id)
    embed.add_field(name="Created", value=discord.utils.format_dt(user.created_at, "R"))
    await ctx.send(embed=embed)

@bot.command()
async def avatar(ctx):
    embed = discord.Embed(
        title=f"{ctx.author.name}'s Avatar",
        color=discord.Color.blurple()
    )
    embed.set_image(url=ctx.author.display_avatar.url)
    await ctx.send(embed=embed)

bot.run(os.environ["DISCORD_TOKEN"])

