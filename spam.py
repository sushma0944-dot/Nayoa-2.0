
import discord
from discord.ext import commands


class Spam(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="say")
    async def say(self, ctx, *, message: str):
        await ctx.send(message)

    @commands.command(name="repeat")
    async def repeat(self, ctx, amount: int, *, message: str):
        if amount < 1 or amount > 5:
            return await ctx.send("Use a number between 1 and 5.")

        for _ in range(amount):
            await ctx.send(message)

    @commands.command(name="dm")
    async def dm(self, ctx, member: discord.Member, *, message: str):
        try:
            await member.send(message)
            await ctx.send("✅ DM sent!")
        except discord.Forbidden:
            await ctx.send("❌ This member's DMs are closed.")


async def setup(bot):
    await bot.add_cog(Spam(bot))

