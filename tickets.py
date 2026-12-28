import discord
from discord.ext import commands


class TicketSystem(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="create")
    async def create_ticket(self, ctx):
        guild = ctx.guild

        category = discord.utils.get(guild.categories, name="Tickets")
        if category is None:
            category = await guild.create_category("Tickets")

        existing = discord.utils.get(
            guild.text_channels,
            name=f"ticket-{ctx.author.id}"
        )
        if existing:
            return await ctx.send(f"You already have a ticket: {existing.mention}")

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(view_channel=False),
            ctx.author: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                read_message_history=True
            ),
            guild.me: discord.PermissionOverwrite(
                view_channel=True,
                send_messages=True,
                manage_channels=True
            )
        }

        channel = await guild.create_text_channel(
            f"ticket-{ctx.author.id}",
            category=category,
            overwrites=overwrites
        )

        await channel.send(
            f"{ctx.author.mention} Your ticket is open. Staff will assist you."
        )
        await ctx.send(f"Ticket created: {channel.mention}")

    @commands.command(name="claim")
    @commands.has_permissions(manage_channels=True)
    async def claim_ticket(self, ctx):
        if not ctx.channel.name.startswith("ticket-"):
            return await ctx.send("Use this command inside a ticket.")

        await ctx.send(f"🎫 Ticket claimed by {ctx.author.mention}")

    @commands.command(name="close")
    @commands.has_permissions(manage_channels=True)
    async def close_ticket(self, ctx):
        if not ctx.channel.name.startswith("ticket-"):
            return await ctx.send("Use this command inside a ticket.")

        await ctx.channel.set_permissions(
            ctx.guild.default_role,
            view_channel=False
        )

        await ctx.channel.send("🔒 Ticket closed.")
        await ctx.channel.edit(name=f"closed-{ctx.channel.id}")


async def setup(bot):
    await bot.add_cog(TicketSystem(bot))
