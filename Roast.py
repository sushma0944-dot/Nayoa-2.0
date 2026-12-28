
import discord
from discord.ext import commands
import os


class Roast(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command()
    async def roast(self, ctx, member: discord.Member):
        if member.bot:
            return await ctx.send("🤖 You can't roast a bot!")

        if member.id == ctx.author.id:
            return await ctx.send("💀 You can't roast yourself!")

        video_path = os.path.join(
            os.path.dirname(__file__),
            "gojo_roast.mp4"
        )

        if not os.path.exists(video_path):
            return await ctx.send("❌ Gojo video not found!")

        embed = discord.Embed(
            title="🔥 GOJO ROAST ACTIVATED",
            description=(
                f"{ctx.author.mention} roasted {member.mention}!\n\n"
                "💀 GOJO HAS ENTERED THE CHAT."
            ),
            color=discord.Color.blurple()
        )

        try:
            await ctx.send(
                embed=embed,
                file=discord.File(video_path)
            )
        except discord.HTTPException:
            await ctx.send("❌ Video upload failed. Check its size.")


async def setup(bot):
    await bot.add_cog(Roast(bot))
