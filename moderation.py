
import discord
from discord.ext import commands


class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.warnings = {}

    @commands.command()
    @commands.has_permissions(kick_members=True)
    async def kick(self, ctx, member: discord.Member, *, reason="No reason provided"):
        await member.kick(reason=reason)
        await ctx.send(f"👢 {member} was kicked.\nReason: {reason}")

    @commands.command()
    @commands.has_permissions(ban_members=True)
    async def ban(self, ctx, member: discord.Member, *, reason="No reason provided"):
        await member.ban(reason=reason)
        await ctx.send(f"🔨 {member} was banned.\nReason: {reason}")

    @commands.command()
    @commands.has_permissions(ban_members=True)
    async def unban(self, ctx, user_id: int):
        try:
            await ctx.guild.unban(discord.Object(id=user_id))
            await ctx.send(f"✅ User `{user_id}` has been unbanned.")
        except discord.NotFound:
            await ctx.send("❌ User is not banned.")

    @commands.command()
    @commands.has_permissions(moderate_members=True)
    async def timeout(self, ctx, member: discord.Member, minutes: int, *, reason="No reason provided"):
        if not 1 <= minutes <= 40320:
            return await ctx.send("Choose between 1 and 40320 minutes.")

        from datetime import timedelta
        await member.timeout(timedelta(minutes=minutes), reason=reason)
        await ctx.send(f"⏳ {member.mention} timed out for {minutes} minutes.")

    @commands.command()
    @commands.has_permissions(moderate_members=True)
    async def untimeout(self, ctx, member: discord.Member):
        await member.timeout(None)
        await ctx.send(f"✅ Timeout removed for {member.mention}.")

    @commands.command()
    @commands.has_permissions(manage_messages=True)
    async def warn(self, ctx, member: discord.Member, *, reason="No reason provided"):
        key = (ctx.guild.id, member.id)
        self.warnings.setdefault(key, []).append(reason)
        await ctx.send(f"⚠️ {member.mention} has been warned.\nReason: {reason}")

    @commands.command()
    @commands.has_permissions(manage_messages=True)
    async def warnings(self, ctx, member: discord.Member):
        key = (ctx.guild.id, member.id)
        records = self.warnings.get(key, [])

        if not records:
            return await ctx.send("✅ This member has no warnings.")

        embed = discord.Embed(
            title=f"⚠️ Warnings: {member}",
            description="\n".join(
                f"{i}. {reason}" for i, reason in enumerate(records, 1)
            ),
            color=discord.Color.orange()
        )
        await ctx.send(embed=embed)

    @commands.command()
    @commands.has_permissions(manage_messages=True)
    async def clear(self, ctx, amount: int):
        if not 1 <= amount <= 100:
            return await ctx.send("Choose between 1 and 100 messages.")

        deleted = await ctx.channel.purge(limit=amount + 1)
        await ctx.send(f"🧹 Deleted {len(deleted) - 1} messages.", delete_after=5)

    @commands.command()
    @commands.has_permissions(manage_channels=True)
    async def lock(self, ctx):
        await ctx.channel.set_permissions(
            ctx.guild.default_role,
            send_messages=False
        )
        await ctx.send("🔒 Channel locked.")

    @commands.command()
    @commands.has_permissions(manage_channels=True)
    async def unlock(self, ctx):
        await ctx.channel.set_permissions(
            ctx.guild.default_role,
            send_messages=None
        )
        await ctx.send("🔓 Channel unlocked.")


async def setup(bot):
    await bot.add_cog(Moderation(bot))
