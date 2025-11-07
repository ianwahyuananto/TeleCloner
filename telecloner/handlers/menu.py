"""
Menu handlers for TeleCloner
Handles all menu-related callbacks and displays
"""

import logging
from typing import Optional

from telethon import Button
from telethon.events import CallbackQuery

from .base import BaseHandler
from ..config import OWNER_ID, BOT_USERNAME, check_ffmpeg
from ..database import get_setting

logger = logging.getLogger(__name__)

class MenuHandler(BaseHandler):
    """Handler for menu-related operations"""
    
    async def handle_start(self, event) -> None:
        """Handle /start command"""
        if not await self.is_owner(event):
            await self.send_unauthorized_message(event)
            return
        
        await event.respond(
            "🤖 **Advanced Telegram Media Saver Bot**\n\n"
            "✨ Enhanced dengan visual progress yang kaya!\n\n"
            "Selamat datang! Pilih menu di bawah:",
            buttons=self.get_main_menu()
        )
    
    async def handle_main_menu(self, event: CallbackQuery.Event) -> None:
        """Handle main menu callback"""
        await self.edit_message(
            event,
            "🤖 **Main Menu**\n\nPilih opsi:",
            buttons=self.get_main_menu()
        )
    
    async def handle_download_menu(self, event: CallbackQuery.Event) -> None:
        """Handle download menu callback"""
        await self.edit_message(
            event,
            "🔥 **Download by Link**\n\n"
            "**Single Link:**\n"
            "`https://t.me/channel/123`\n\n"
            "**Multiple Links (batch):**\n"
            "```\nhttps://t.me/channel/123\n"
            "https://t.me/channel/456\n"
            "https://t.me/c/789/10```\n\n"
            "📥 Download: Userbot (unrestricted)\n"
            "📤 Upload: Auto-detect size\n"
            "📊 Progress: Speed, ETA, visual bar",
            buttons=[[Button.inline("🔙 Back", b"menu_main")]]
        )
    
    async def handle_bulk_menu(self, event: CallbackQuery.Event) -> None:
        """Handle bulk download menu callback"""
        await self.edit_message(
            event,
            "📦 **Bulk Download**\n\n"
            "Download banyak pesan sekaligus dari channel/group!\n\n"
            "**Format 1 - Range:**\n"
            "`/bulk <chat_id> <start_id> <end_id>`\n"
            "Contoh: `/bulk -1001234567890 100 200`\n\n"
            "**Format 2 - Latest:**\n"
            "`/bulk <chat_id> <limit>`\n"
            "Contoh: `/bulk -1001234567890 50`\n\n"
            "**Format 3 - Username:**\n"
            "`/bulk @channelname 50`\n\n"
            "📊 Fitur:\n"
            "• Visual progress bar\n"
            "• Speed & ETA tracking\n"
            "• Detail per file (size, duration)\n"
            "• Summary statistics\n"
            "• Auto skip non-media",
            buttons=[[Button.inline("🔙 Back", b"menu_main")]]
        )
    
    async def handle_clone_menu(self, event: CallbackQuery.Event) -> None:
        """Handle clone menu callback"""
        await self.edit_message(
            event,
            "📋 **Clone Group**\n\n"
            "Clone semua media dari source ke destination!\n\n"
            "**Command:**\n"
            "`/clone <source_chat_id> <destination_chat_id>`\n\n"
            "**Contoh:**\n"
            "`/clone -1001234567890 -1009876543210`\n"
            "`/clone @sourcechannel @destchannel`\n\n"
            "📊 **Enhanced Visual Progress:**\n"
            "• Real-time progress bar\n"
            "• Current file info (name, size, type)\n"
            "• Speed tracking (download & upload)\n"
            "• ETA calculation\n"
            "• Success/Failed counter\n"
            "• Total data transferred\n"
            "• Time elapsed\n"
            "• Video info (duration, resolution)",
            buttons=[[Button.inline("🔙 Back", b"menu_main")]]
        )
    
    async def handle_settings_menu(self, event: CallbackQuery.Event) -> None:
        """Handle settings menu callback"""
        await self.edit_message(
            event,
            "⚙️ **Settings**\n\n"
            "Konfigurasi bot:",
            buttons=self.get_settings_menu()
        )
    
    async def handle_status_menu(self, event: CallbackQuery.Event) -> None:
        """Handle status menu callback"""
        from ..bot_new import get_bot
        bot = get_bot()
        
        if not bot:
            await self.edit_message(
                event,
                "📊 **Status Bot**\n\n"
                "❌ Bot not initialized",
                buttons=[[Button.inline("🔙 Back", b"menu_main")]]
            )
            return
        
        userbot_status = "🟢 Online" if bot.userbot.is_connected() else "🔴 Offline"
        bot_status = "🟢 Online" if bot.bot.is_connected() else "🔴 Offline"
        ffmpeg_status = "🟢 Installed" if check_ffmpeg() else "🔴 Not Installed"
        
        await self.edit_message(
            event,
            f"📊 **Status Bot**\n\n"
            f"**Connection:**\n"
            f"• Userbot: {userbot_status}\n"
            f"• Bot: {bot_status}\n"
            f"• FFmpeg: {ffmpeg_status}\n"
            f"• Owner ID: `{OWNER_ID}`\n\n"
            f"**Settings:**\n"
            f"• Use Userbot Upload: {'✅' if get_setting('use_userbot_upload') else '❌'}\n"
            f"• Compress Videos: {'✅' if get_setting('compress_video') else '❌'}\n"
            f"• Fast Compression: {'✅' if get_setting('fast_compression') else '❌'}\n"
            f"• Quality: {get_setting('compression_quality', 'medium').upper()}\n"
            f"• Min Size: {get_setting('min_size_for_compression', 10)}MB",
            buttons=[[Button.inline("🔙 Back", b"menu_main")]]
        )
    
    async def handle_help_menu(self, event: CallbackQuery.Event) -> None:
        """Handle help menu callback"""
        await self.edit_message(
            event,
            "ℹ️ **Help**\n\n"
            "**Commands:**\n"
            "• `/start` - Main menu\n"
            "• `/clone <source> <dest>` - Clone group\n"
            "• `/bulk <chat> <limit>` - Bulk download\n"
            "• Send link(s) - Auto download\n\n"
            "**Enhanced Features:**\n"
            "📊 Rich Visual Progress:\n"
            "  • Progress bar with percentage\n"
            "  • Speed tracking (KB/s, MB/s)\n"
            "  • ETA calculation\n"
            "  • File size & type info\n"
            "  • Video duration & resolution\n"
            "  • Success/Failed statistics\n\n"
            "📦 Bulk Download:\n"
            "  • Download by range or limit\n"
            "  • Skip non-media automatically\n"
            "  • Detailed per-file info\n"
            "  • Summary report\n\n"
            "🎬 Compression:\n"
            "  • FAST MODE: 2-5x faster\n"
            "  • Quality presets\n"
            "  • Auto-skip small files\n\n"
            "📋 Clone:\n"
            "  • Full visual progress\n"
            "  • Per-file details\n"
            "  • Auto compression\n"
            "  • Complete statistics",
            buttons=[[Button.inline("🔙 Back", b"menu_main")]]
        )
    
    def get_main_menu(self) -> list:
        """Get main menu buttons"""
        return [
            [Button.inline("🔥 Download by Link", b"menu_download")],
            [Button.inline("📦 Bulk Download", b"menu_bulk")],
            [Button.inline("📋 Clone Group", b"menu_clone")],
            [Button.inline("⚙️ Settings", b"menu_settings")],
            [Button.inline("📊 Status", b"menu_status")],
            [Button.inline("ℹ️ Help", b"menu_help")]
        ]
    
    def get_settings_menu(self) -> list:
        """Get settings menu buttons"""
        use_userbot = "✅" if get_setting('use_userbot_upload') else "❌"
        auto_delete = "✅" if get_setting('auto_delete_after_upload') else "❌"
        compress = "✅" if get_setting('compress_video') else "❌"
        fast_mode = "✅" if get_setting('fast_compression') else "❌"
        quality = get_setting('compression_quality', 'medium').upper()
        min_size = get_setting('min_size_for_compression', 10)
        
        return [
            [Button.inline(f"{use_userbot} Use Userbot for Upload", b"toggle_userbot")],
            [Button.inline(f"{auto_delete} Auto Delete Files", b"toggle_delete")],
            [Button.inline(f"{compress} Compress Videos", b"toggle_compress")],
            [Button.inline(f"{fast_mode} Fast Compression", b"toggle_fast_compress")],
            [Button.inline(f"Quality: {quality}", b"toggle_quality")],
            [Button.inline(f"Min Size: {min_size}MB", b"toggle_min_size")],
            [Button.inline("🔙 Back", b"menu_main")]
        ]