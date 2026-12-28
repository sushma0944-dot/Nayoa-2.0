import discord
from discord.ext import commands

class AFK(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.afk_users = {}

    @commands.command(name="afk")
    async def afk(self, ctx, *, reason="AFK"):
        self.afk_users[ctx.author.id] = reason

        await ctx.send(
            f"💤 {ctx.author.mention} is now AFK.\n"
            f"**Reason:** {reason}"
        )

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot:
            return

        user_id = message.author.id

        if user_id in self.afk_users:
            reason = self.afk_users.pop(user_id)

            await message.channel.send(
                f"👋 Welcome back {message.author.mention}! "
                f"Your AFK status has been removed."
            )

        for user in message.mentions:
            if user.id in self.afk_users:
                await message.channel.send(
                    f"💤 {user.mention} is currently AFK.\n"
                    f"**Reason:** {self.afk_users[user.id]}"
                )

async def setup(bot):
    await bot.add_cog(AFK(bot))
