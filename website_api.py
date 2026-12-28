
import os
import discord
from discord.ext import commands
from aiohttp import web
from datetime import datetime, timezone

WEBSITE_ORIGIN = "https://nayoa-20-by-bunniy.b12sites.com"


@web.middleware
async def cors(request, handler):
    if request.method == "OPTIONS":
        response = web.Response(status=204)
    else:
        response = await handler(request)

    if request.headers.get("Origin") == WEBSITE_ORIGIN:
        response.headers["Access-Control-Allow-Origin"] = WEBSITE_ORIGIN
        response.headers["Access-Control-Allow-Methods"] = "GET, OPTIONS"
        response.headers["Vary"] = "Origin"

    return response


class WebsiteAPI(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.runner = None

    async def cog_load(self):
        app = web.Application(middlewares=[cors])

        app.router.add_get("/", self.health)
        app.router.add_get("/api/dashboard", self.dashboard)
        app.router.add_options("/api/dashboard", self.options)

        self.runner = web.AppRunner(app)
        await self.runner.setup()

        port = int(os.environ.get("SERVER_PORT", "8000"))
        site = web.TCPSite(self.runner, "0.0.0.0", port)
        await site.start()

        print(f"WEBSITE API STARTED ON PORT {port}")

    async def cog_unload(self):
        if self.runner:
            await self.runner.cleanup()

    async def health(self, request):
        return web.json_response({
            "service": "NAYOA API",
            "status": "running"
        })

    async def options(self, request):
        return web.Response(status=204)

    async def dashboard(self, request):
        guilds = self.bot.guilds

        return web.json_response({
            "status": "online" if self.bot.is_ready() else "connecting",
            "bot_name": str(self.bot.user) if self.bot.user else "NAYOA",
            "guilds": len(guilds),
            "members": sum(g.member_count or 0 for g in guilds),
            "latency_ms": round(self.bot.latency * 1000, 2),
            "updated_at": datetime.now(timezone.utc).isoformat()
        })


async def setup(bot):
    await bot.add_cog(WebsiteAPI(bot))
