import discord
from discord.ext import commands

OWNER_ID = 1504060916575113307

class DM(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="dm")
    async def send_dm(self, ctx, member: discord.Member, *, message):
        if ctx.author.id != OWNER_ID:
            return await ctx.send("🔒 Owner only!")

        try:
            await member.send(message)
            await ctx.send(f"✅ DM sent to {member.mention}!")
        except discord.Forbidden:
            await ctx.send("❌ Their DMs are closed.")
        except discord.HTTPException:
            await ctx.send("❌ Could not send the DM.")

async def setup(bot):
    await bot.add_cog(DM(bot))
