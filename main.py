import os
import asyncio
import discord
from discord.ext import commands

# =========================
# CONFIGURATION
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

# =========================
# EXTENSIONS
# ======================== # 
EXTENSIONS = [
    "tickets",
    "moderation",
    "owner_request",
    "vouch",
    "dm",
    "afk",
    "website_api"
    
]



# =========================
# PUBLIC COMMANDS
# =========================

PUBLIC_COMMANDS = {
    "ping",
    "hello",
    "help",
    "serverinfo",
    "create",
    "claim",
    "close",
    "kick",
    "ban",
    "unban",
    "timeout",
    "untimeout",
    "warn",
    "warnings",
    "clear",
    "lock",
    "unlock",
    "vouch",
    "vouches"
}


# =========================
# OWNER PROTECTION
# =========================

@bot.check
async def command_access(ctx):

    if ctx.command is None:
        return True

    if ctx.command.name in PUBLIC_COMMANDS:
        return True

    return ctx.author.id == OWNER_ID


# =========================
# GENERAL COMMANDS
# =========================

@bot.command()
async def ping(ctx):
    await ctx.send(
        f"🏓 Pong! `{round(bot.latency * 1000)}ms`"
    )


@bot.command()
async def hello(ctx):
    await ctx.send(
        f"Hello {ctx.author.mention}! 👋"
    )


@bot.command()
async def serverinfo(ctx):

    if ctx.guild is None:
        return await ctx.send(
            "Use this command inside a server."
        )

    guild = ctx.guild

    embed = discord.Embed(
        title=f"📊 {guild.name}",
        color=discord.Color.blurple()
    )

    embed.add_field(
        name="Members",
        value=str(guild.member_count)
    )

    embed.add_field(
        name="Server ID",
        value=str(guild.id)
    )

    embed.add_field(
        name="Server Owner",
        value=f"<@{guild.owner_id}>"
    )

    if guild.icon:
        embed.set_thumbnail(url=guild.icon.url)

    await ctx.send(embed=embed)


@bot.command()
async def help(ctx):

    embed = discord.Embed(
        title="NAYOA 2.0 | HELP",
        description=(
            "**GENERAL**\n"
            "`$ping` `$hello` `$serverinfo` `$help`\n\n"

            "**TICKETS**\n"
            "`$create` `$claim` `$close`\n\n"

            "**MODERATION**\n"
            "`$kick` `$ban` `$unban`\n"
            "`$timeout` `$untimeout`\n"
            "`$warn` `$warnings`\n"
            "`$clear` `$lock` `$unlock`\n\n"

            "**VOUCH**\n"
            "`$vouch` `$vouches`\n\n"

            "**OWNER**\n"
            "Owner-only commands are restricted."
        ),
        color=discord.Color.blurple()
    )

    embed.set_footer(
        text="NAYOA 2.0 | Administration System"
    )

    await ctx.send(embed=embed)


# =========================
# BOT EVENTS
# =========================

@bot.event
async def on_ready():

    print("==========================")
    print(f"ONLINE: {bot.user}")
    print(f"BOT ID: {bot.user.id}")
    print("==========================")

    await bot.change_presence(
        activity=discord.Game(
            name="NAYOA 2.0 | $help"
        )
    )


@bot.event
async def on_command_error(ctx, error):

    if isinstance(error, commands.CommandNotFound):
        return

    if isinstance(error, commands.MissingRequiredArgument):
        return await ctx.send(
            "❌ Missing required argument."
        )

    if isinstance(error, commands.MemberNotFound):
        return await ctx.send(
            "❌ Member not found."
        )

    if isinstance(error, commands.MissingPermissions):
        return await ctx.send(
            "🔒 You don't have the required permissions."
        )

    if isinstance(error, commands.CheckFailure):
        return await ctx.send(
            "🔒 You don't have permission to use this command."
        )

    print(f"ERROR: {error}")

    await ctx.send(
        "❌ Something went wrong."
    )


# =========================
# STARTUP
# =========================

async def main():

    token = os.getenv("DISCORD_TOKEN")

    if not token:
        raise RuntimeError(
            "DISCORD_TOKEN is missing!"
        )

    async with bot:

        for extension in EXTENSIONS:

            try:
                await bot.load_extension(extension)
                print(f"LOADED: {extension}")

            except Exception as error:
                print(
                    f"FAILED: {extension}: {error}"
                )

        await bot.start(token)


asyncio.run(main())
