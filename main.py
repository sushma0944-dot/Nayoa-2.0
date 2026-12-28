
import discord
from discord.ext import commands
import os

OWNER_ID = 1504060916575113307

intents = discord.Intents.default()
intents.message_content = True


class NayoaBot(commands.Bot):    
    async def 
    setup_hook(self):
        extensions = [
            "tickets",
            "moderation",
            "owner_request",
            "vouch",
            "coowners",
            "fun",
            "roast"
        ]

        for extension in extensions:
            try:
                await self.load_extension(extension)
                print(f"Loaded: {extension}")
            except Exception as e:
                print(f"ERROR loading {extension}: {e}"

    


bot = NayoaBot(
    command_prefix=commands.when_mentioned_or("!", "$"),
    intents=intents,
    help_command=None
)


# OWNER-ONLY CHECK, EXCEPT VOUCH COMMANDS

@bot.check
async def global_owner_check(ctx):
    if ctx.command is None:
        return True

    name = ctx.command.name

    # Public commands
    if name in (
        "vouch", "vouches",
        "ping", "hello", "help",
        "serverinfo",
        "8ball", "coinflip", "dice",
        "choose", "ship", "rate",
        "joke", "fact", "rps",
        "reverse", "mock", "hug",
        "highfive", "hack", "compliment",
        "fortune", "meme", "roast"
    ):
        return True

    # Only main owner can manage co-owners
    if name in ("addowner", "removeowner"):
        return ctx.author.id == OWNER_ID

    # Main owner and co-owners
    return ctx.author.id in getattr(
        bot, "owner_ids", {OWNER_ID}
    )



@bot.event
async def on_ready():
    print(f"NAYOA 2.0 online as {bot.user}")


# PING
@bot.command()
async def ping(ctx):
    await ctx.send(
        f"🏓 Pong! {round(bot.latency * 1000)}ms 🥀"
    )


# HELLO
@bot.command()
async def hello(ctx):
    await ctx.send(f"Hello {ctx.author.mention}! 🥀")


# HELP
@bot.command()
async def help(ctx):
    embed = discord.Embed(
        title="🥀 NAYOA 2.0",
        description="Your Ultimate Discord Companion.",
        color=discord.Color.blurple()
    )

    embed.add_field(
        name="⚙️ General",
        value="`!ping` - Check latency\n"
              "`!hello` - Say hello",
        inline=False
    )

    embed.add_field(
        name="🎫 Tickets",
        value="`$create` - Create ticket\n"
              "`$claim` - Claim ticket\n"
              "`$close` - Close ticket",
        inline=False
    )

    embed.add_field(
        name="🛡️ Moderation",
        value="`$kick @user` - Kick member\n"
              "`$ban @user` - Ban member\n"
              "`$unban USER_ID` - Unban member\n"
              "`$timeout @user minutes` - Timeout\n"
              "`$untimeout @user` - Remove timeout\n"
              "`$warn @user reason` - Warn member\n"
              "`$warnings @user` - View warnings\n"
              "`$clear number` - Clear messages\n"
              "`$lock` - Lock channel\n"
              "`$unlock` - Unlock channel",
        inline=False
    )

    embed.add_field(
        name="🥀 Vouch System",
        value="`$vouch @user reason` - Give a vouch\n"
              "`$vouches @user` - View vouches",
        inline=False
    )

    embed.add_field(
        name="👑 Owner",
        value="`!dm @user message` - Send an embed DM",
        inline=False
    )

    embed.set_footer(text="Developer: @scripwr159")

    await ctx.send(embed=embed)


# OWNER DM COMMAND
@bot.command()
@commands.cooldown(1, 10, commands.BucketType.user)
async def dm(ctx, member: discord.Member, *, message: str):
    embed = discord.Embed(
        title="📩 Message from NAYOA 2.0",
        description=message,
        color=discord.Color.blurple()
    )

    embed.set_footer(text="NAYOA 2.0 • Official Message")

    try:
        await member.send(embed=embed)
        await ctx.send(f"✅ Embed DM sent to {member.display_name}!")
    except discord.Forbidden:
        await ctx.send("❌ This member cannot receive DMs.")
    except discord.HTTPException:
        await ctx.send("❌ Message could not be delivered.")


# COMMAND ERROR HANDLER
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CheckFailure):
        await ctx.send("🔒 Owner only! You cannot use this command.")

    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("❌ Missing argument. Check `!help`.")

    elif isinstance(error, commands.MemberNotFound):
        await ctx.send("❌ Member not found.")

    elif isinstance(error, commands.CommandOnCooldown):
        await ctx.send(
            f"⏳ Try again in {error.retry_after:.1f} seconds."
        )

    elif isinstance(error, commands.CommandNotFound):
        return

    else:
        print(f"Command error: {error}")
        await ctx.send("❌ Something went wrong.")


bot.run(os.environ["DISCORD_TOKEN"])


