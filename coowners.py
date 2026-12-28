
import discord
from discord.ext import commands
import json
import os

MAIN_OWNER_ID = 1504060916575113307
DATA_FILE = "owners.json"


class CoOwners(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.owner_ids = {MAIN_OWNER_ID}
        bot.owner_ids = self.owner_ids
        self.load_owners()

    def load_owners(self):
        if os.path.exists(DATA_FILE):
            try:
                with open(DATA_FILE, "r") as f:
                    self.owner_ids.update(map(int, json.load(f)))
            except (json.JSONDecodeError, OSError, ValueError):
                print("Could not load owners.json")

    def save_owners(self):
        with open(DATA_FILE, "w") as f:
            json.dump(sorted(self.owner_ids), f)

    @commands.command()
    async def addowner(self, ctx, user: discord.User):
        if ctx.author.id != MAIN_OWNER_ID:
            return await ctx.send("🔒 Main owner only!")

        if user.bot:
            return await ctx.send("❌ Bots cannot be co-owners.")

        if user.id in self.owner_ids:
            return await ctx.send("❌ Already an owner!")

        self.owner_ids.add(user.id)
        self.save_owners()

        await ctx.send(f"👑 {user.mention} is now a co-owner!")

    @commands.command()
    async def removeowner(self, ctx, user: discord.User):
        if ctx.author.id != MAIN_OWNER_ID:
            return await ctx.send("🔒 Main owner only!")

        if user.id == MAIN_OWNER_ID:
            return await ctx.send("❌ Cannot remove main owner!")

        if user.id not in self.owner_ids:
            return await ctx.send("❌ Not a co-owner!")

        self.owner_ids.remove(user.id)
        self.save_owners()

        await ctx.send(f"✅ {user.mention} removed from co-owners.")

    @commands.command()
    async def coowners(self, ctx):
        if ctx.author.id not in self.owner_ids:
            return await ctx.send("🔒 Owners only!")

        members = "\n".join(
            f"<@{user_id}> (`{user_id}`)"
            for user_id in sorted(self.owner_ids)
        )

        embed = discord.Embed(
            title="👑 NAYOA 2.0 Owners",
            description=members,
            color=discord.Color.blurple()
        )
        await ctx.send(embed=embed)


async def setup(bot):
    await bot.add_cog(CoOwners(bot))
