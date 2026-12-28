
import discord
from discord.ext import commands


class TicketSystem(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="create")
    async def create_ticket(self, ctx):
        guild = ctx.guild

        if guild is None:
            return

        category = discord.utils.get(guild.categories, name="Tickets")

        if category is None:
            category = await guild.create_category("Tickets")

        existing = discord.utils.get(
            guild.text_channels,
            name=f"ticket-{ctx.author.id}"
        )

        if existing:
            return await ctx.send(
                f"You already have a ticket: {existing.mention}"
            )

        overwrites = {
            guild.default_role: discord.PermissionOverwrite(
                view_channel=False
            ),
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

        embed = discord.Embed(
            title="🎫 Support Ticket",
            description=(
                f"Welcome {ctx.author.mention}!\n\n"
                "Please explain your issue. Staff will help you soon."
            ),
            color=discord.Color.blurple()
        )

        await channel.send(embed=embed)
        await ctx.send(f"✅ Ticket created: {channel.mention}")

    @commands.command(name="claim")
    @commands.has_permissions(manage_channels=True)
    async def claim_ticket(self, ctx):
        if not ctx.channel.name.startswith("ticket-"):
            return await ctx.send("Use this inside a ticket.")

        await ctx.send(
            f"🎫 Ticket claimed by {ctx.author.mention}"
        )

    @commands.command(name="close")
    @commands.has_permissions(manage_channels=True)
    async def close_ticket(self, ctx):
        if not ctx.channel.name.startswith("ticket-"):
            return await ctx.send("Use this inside a ticket.")

        await ctx.channel.set_permissions(
            ctx.guild.default_role,
            view_channel=False
        )

        await ctx.channel.set_permissions(
            ctx.channel.overwrites and next(
                (m for m in ctx.channel.overwrites
                 if isinstance(m, discord.Member)
                 and m.id != self.bot.user.id),
                None
            ),
            send_messages=False
        )

        await ctx.channel.edit(name=f"closed-{ctx.channel.id}")
        await ctx.send("🔒 Ticket closed.")


async def setup(bot):
    await bot.add_cog(TicketSystem(bot))

