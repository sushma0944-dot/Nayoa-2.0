
import discord
from discord.ext import commands
import json
import os

DATA_FILE = "vouches.json"


class Vouch(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.vouches = self.load_data()

    def load_data(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f:
                    return json.load(f)
            except (json.JSONDecodeError, OSError):
                pass
        return {}

    def save_data(self):
        with open(DATA_FILE, "w") as f:
            json.dump(self.vouches, f, indent=4)

    @commands.command()
    async def vouch(self, ctx, member: discord.Member, *, reason: str):
        if member.bot:
            return await ctx.send("❌ You cannot vouch for bots.")

        if member.id == ctx.author.id:
            return await ctx.send("❌ You cannot vouch for yourself.")

        key = f"{ctx.guild.id}-{member.id}"

        if key not in self.vouches:
            self.vouches[key] = []

        if any(v["user_id"] == ctx.author.id for v in self.vouches[key]):
            return await ctx.send("❌ You have already vouched for this member.")

        self.vouches[key].append({
            "user_id": ctx.author.id,
            "username": str(ctx.author),
            "reason": reason[:500]
        })

        self.save_data()

        embed = discord.Embed(
            title="🥀 New Vouch!",
            description=f"{ctx.author.mention} vouched for {member.mention}!",
            color=discord.Color.blurple()
        )

        embed.add_field(name="Reason", value=reason[:500])
        embed.add_field(name="Total Vouches", value=str(len(self.vouches[key])))
        embed.set_footer(text="NAYOA 2.0 Vouch System")

        await ctx.send(embed=embed, delete_after=15)

    @commands.command()
    async def vouches(self, ctx, member: discord.Member):
        key = f"{ctx.guild.id}-{member.id}"
        records = self.vouches.get(key, [])

        embed = discord.Embed(
            title=f"🥀 Vouches for {member}",
            description=f"Total Vouches: **{len(records)}**",
            color=discord.Color.blurple()
        )

        if not records:
            embed.add_field(
                name="No Vouches",
                value="This member has no vouches yet."
            )
        else:
            for record in records[-10:]:
                embed.add_field(
                    name=f"Vouched by {record['username']}",
                    value=record["reason"],
                    inline=False
                )

        await ctx.send(embed=embed, delete_after=15)


async def setup(bot):
    await bot.add_cog(Vouch(bot))
