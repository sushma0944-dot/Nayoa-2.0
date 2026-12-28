
import discord
from discord.ext import commands
import json
import os

VOUCH_FILE = "vouches.json"


class Vouch(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    def load_vouches(self):
        if not os.path.exists(VOUCH_FILE):
            return {}
        try:
            with open(VOUCH_FILE, "r") as f:
                return json.load(f)
        except (json.JSONDecodeError, OSError):
            return {}

    def save_vouches(self, data):
        with open(VOUCH_FILE, "w") as f:
            json.dump(data, f, indent=4)

    @commands.command(name="vouchleaderboard", aliases=["vouchlb"])
    async def vouchleaderboard(self, ctx):
        data = self.load_vouches()
        counts = {}

        for key, records in data.items():
            guild_id, member_id = key.split("-", 1)

            if int(guild_id) != ctx.guild.id:
                continue

            counts[int(member_id)] = len(records)

        if not counts:
            return await ctx.send("🏆 No vouches recorded yet!")

        sorted_users = sorted(
            counts.items(),
            key=lambda item: item[1],
            reverse=True
        )[:10]

        embed = discord.Embed(
            title="🏆 NAYOA Vouch Leaderboard",
            description="Top 10 most vouched members!",
            color=discord.Color.gold()
        )

        medals = ["🥇", "🥈", "🥉"]

        for position, (user_id, total) in enumerate(sorted_users):
            member = ctx.guild.get_member(user_id)
            name = member.display_name if member else f"User {user_id}"

            medal = medals[position] if position < 3 else f"`#{position + 1}`"

            embed.add_field(
                name=f"{medal} {name}",
                value=f"**{total} vouches**",
                inline=False
            )

        embed.set_footer(text="NAYOA 2.0 • Vouch Rankings")

        await ctx.send(embed=embed)

    @commands.command(name="vouch")
    async def vouch(self, ctx, member: discord.Member, *, reason: str):
        if member.bot or member.id == ctx.author.id:
            return await ctx.send("❌ Invalid vouch.", delete_after=15)

        data = self.load_vouches()
        key = f"{ctx.guild.id}-{member.id}"

        if key not in data:
            data[key] = []

        if any(
            record["user_id"] == ctx.author.id
            for record in data[key]
        ):
            return await ctx.send(
                "❌ You have already vouched for this member.",
                delete_after=15
            )

        data[key].append({
            "user_id": ctx.author.id,
            "username": str(ctx.author),
            "reason": reason[:500]
        })

        self.save_vouches(data)

        await ctx.send(
            f"✅ {member.mention} received a new vouch!",
            delete_after=15
        )

    @commands.command(name="vouches")
    async def vouches(self, ctx, member: discord.Member):
        data = self.load_vouches()
        key = f"{ctx.guild.id}-{member.id}"
        records = data.get(key, [])

        embed = discord.Embed(
            title=f"⭐ Vouches for {member.display_name}",
            description=f"Total vouches: **{len(records)}**",
            color=discord.Color.blurple()
        )

        for record in records[-10:]:
            embed.add_field(
                name=record["username"],
                value=record["reason"],
                inline=False
            )

        await ctx.send(embed=embed, delete_after=15)


async def setup(bot):
    await bot.add_cog(Vouch(bot))
