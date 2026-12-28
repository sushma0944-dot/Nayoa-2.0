
import discord
from discord.ext import commands

OWNER_ID = 1504060916575113307


class OwnerRequest(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author.bot:
            return

        if not isinstance(message.channel, discord.DMChannel):
            return

        if message.content.strip().lower() != "$own":
            return

        await message.channel.send(
            "🥀 **NAYOA 2.0 — Owner Support Form**\n\n"
            "Please answer these questions one by one.\n"
            "Type `cancel` anytime to stop."
        )

        questions = [
            ("Username", "What is your Discord username?"),
            ("Problem", "Describe your problem in detail."),
            ("Help Needed", "What help do you need from the owner?")
        ]

        answers = {}

        for field, question in questions:
            await message.channel.send(f"**{question}**")

            try:
                reply = await self.bot.wait_for(
                    "message",
                    timeout=300,
                    check=lambda m: (
                        m.author.id == message.author.id
                        and isinstance(m.channel, discord.DMChannel)
                    )
                )
            except TimeoutError:
                await message.channel.send(
                    "⌛ Form expired. DM `$own` to start again."
                )
                return

            if reply.content.strip().lower() == "cancel":
                await message.channel.send("❌ Form cancelled.")
                return

            answers[field] = reply.content[:1000]

        owner = await self.bot.fetch_user(OWNER_ID)

        embed = discord.Embed(
            title="🥀 New Owner Support Request",
            color=discord.Color.blurple()
        )

        embed.add_field(
            name="Discord User",
            value=f"{message.author} (`{message.author.id}`)",
            inline=False
        )

        for field, answer in answers.items():
            embed.add_field(
                name=field,
                value=answer,
                inline=False
            )

        await owner.send(embed=embed)

        await message.channel.send(
            "✅ Your form has been submitted!\n"
            "The owner will review your request."
        )


async def setup(bot):
    await bot.add_cog(OwnerRequest(bot))
