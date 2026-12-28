
import os
import discord
from discord.ext import commands

# =========================
# NAYOA 2.0 CONFIG
# =========================

OWNER_ID = 1504060916575113307

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(
    command_prefix=commands.when_mentioned_or("!", "$"),
    intents=intents,
    help_command=None
)

bot.owner_ids = {OWNER_ID}


# =========================
# LOAD EXTENSIONS
# =========================

EXTENSIONS = [
    "tickets",
    "moderation",
    "owner_request",
    "vouch",
    "fun",
    "roast"
]


# =========================
# PUBLIC COMMANDS
# =========================

@bot.command()
async def ping(ctx):
    await ctx.send(
        f"🏓 Pong! `{round(bot.latency * 1000)}ms`"
    )


@bot.command()
async def hello(ctx):
    await ctx.send(f"Hello {ctx.author.mention}! 👋")


@bot.command()
async def serverinfo(ctx):
    if ctx.guild is None:
        return await ctx.send("Use this command in a server.")

    guild = ctx.guild

    embed = discord.Embed(
        title=f"📊 {guild.name}",
        color=discord.Color.blurple()
    )

    embed.add_field(name="Members", value=str(guild.member_count))
    embed.add_field(name="Server ID", value=str(guild.id))
    embed.add_field(name="Owner", value=f"<@{guild.owner_id}>")

    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)

    await ctx.send(embed=embed)


@bot.command()
async def help(ctx):
    embed = discord.Embed(
        title="NAYOA 2.0 | Commands",
        description=(
            "**General**\n"
            "`$ping` `$hello` `$serverinfo` `$help`\n\n"

            "**Tickets**\n"
            "`$create` `$claim` `$close`\n\n"

            "**Moderation**\n"
            "`$kick` `$ban` `$unban` `$timeout` "
            "`$untimeout` `$warn` `$warnings` "
            "`$clear` `$lock` `$unlock`\n\n"

            "**Fun**\n"
            "`$8ball` `$coinflip` `$dice` `$choose` "
            "`$ship` `$rate` `$joke` `$fact` `$rps` "
            "`$reverse` `$mock` `$hug` `$highfive` "
            "`$hack` `$compliment` `$fortune` `$meme`\n\n"

            "**Other**\n"
            "`$vouch` `$vouches` `$roast`"
        ),
        color=discord.Color.blurple()
    )

    await ctx.send(embed=embed)


# =========================
# COMMAND ACCESS
# =========================

PUBLIC_COMMANDS = {
    "ping", "hello", "serverinfo", "help",
    "create", "claim", "close",
    "kick", "ban", "unban", "timeout",
    "untimeout", "warn", "warnings",
    "clear", "lock", "unlock",
    "vouch", "vouches",
    "8ball", "coinflip", "dice", "choose",
    "ship", "rate", "joke", "fact", "rps",
    "reverse", "mock", "hug", "highfive",
    "hack", "compliment", "fortune", "meme",
    "roast"
}


@bot.check
async def command_access(ctx):
    if ctx.command is None:
        return True

    if ctx.command.name in PUBLIC_COMMANDS:
        return True

    return ctx.author.id == OWNER_ID


# =========================
# EVENTS
# =========================

@bot.event
async def on_ready():
    print(f"✅ {bot.user} is online!")
    await bot.change_presence(
        activity=discord.Game(name="NAYOA 2.0 | $help")
    )


@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        return

    if isinstance(error, commands.MissingRequiredArgument):
        return await ctx.send("❌ Missing command argument.")

    if isinstance(error, commands.MemberNotFound):
        return await ctx.send("❌ Member not found.")

    if isinstance(error, commands.MissingPermissions):
        return await ctx.send("🔒 You don't have the required permissions.")

    if isinstance(error, commands.CheckFailure):
        return await ctx.send("🔒 You don't have permission to use this command.")

    print(f"Command error: {error}")
    await ctx.send("❌ Something went wrong.")


# =========================
# START BOT
# =========================

async def main():
    token = os.getenv("DISCORD_TOKEN")

    if not token:
        raise RuntimeError("DISCORD_TOKEN is missing from hosting variables.")

    async with bot:
        for extension in EXTENSIONS:
            try:
                await bot.load_extension(extension)
                print(f"✅ Loaded: {extension}")
            except Exception as error:
                print(f"❌ Failed to load {extension}: {error}")

        await bot.start(token)


import asyncio
asyncio.run(main())




