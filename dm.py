import discord
from discord.ext import commands

OWNER_ID = 1504060916575113307

class DM(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="dm")
    async def send_dm(self, ctx, member: discord.Member, *, message):
        if ctx.author.id != OWNER_ID:
            return await ctx.send("🔒 Owner only.")

        await ctx.send("⏳ Trying to send DM...")

        try:
            await member.send(message)
            await ctx.send("✅ DM sent successfully!")
        except discord.Forbidden:
            await ctx.send("❌ User has blocked DMs from this bot.")
        except Exception as error:
            await ctx.send(f"❌ Error: `{type(error).__name__}`")

async def setup(bot):
    await bot.add_cog(DM(bot))
