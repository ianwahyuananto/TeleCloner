"""
Settings handlers for TeleCloner
Handles all settings-related callbacks and configuration changes
"""

import logging
from typing import Optional

from telethon.events import CallbackQuery

from .base import BaseHandler
from ..database import update_setting, get_setting

logger = logging.getLogger(__name__)

class SettingsHandler(BaseHandler):
    """Handler for settings-related operations"""
    
    async def handle_toggle(self, event: CallbackQuery.Event) -> None:
        """Handle settings toggle callbacks"""
        if not await self.is_owner(event):
            await self.send_unauthorized_message(event)
            return
        
        data = event.data.decode()
        
        if data == b"toggle_userbot":
            await self._toggle_userbot_upload(event)
        elif data == b"toggle_delete":
            await self._toggle_auto_delete(event)
        elif data == b"toggle_compress":
            await self._toggle_compress_video(event)
        elif data == b"toggle_fast_compress":
            await self._toggle_fast_compression(event)
        elif data == b"toggle_quality":
            await self._toggle_quality(event)
        elif data == b"toggle_min_size":
            await self._toggle_min_size(event)
        else:
            self.logger.warning(f"Unknown toggle action: {data}")
    
    async def _toggle_userbot_upload(self, event: CallbackQuery.Event) -> None:
        """Toggle userbot upload setting"""
        current_value = get_setting('use_userbot_upload', False)
        new_value = not current_value
        
        if update_setting('use_userbot_upload', new_value):
            status = "✅ Enabled" if new_value else "❌ Disabled"
            await self.answer_callback(event, f"Use Userbot Upload: {status}")
            
            # Update settings menu
            from .menu import MenuHandler
            menu_handler = MenuHandler(self.bot, self.userbot)
            await event.edit(
                "⚙️ **Settings**\n\nKonfigurasi bot:",
                buttons=menu_handler.get_settings_menu()
            )
        else:
            await self.answer_callback(event, "❌ Failed to update setting", alert=True)
    
    async def _toggle_auto_delete(self, event: CallbackQuery.Event) -> None:
        """Toggle auto delete setting"""
        current_value = get_setting('auto_delete_after_upload', True)
        new_value = not current_value
        
        if update_setting('auto_delete_after_upload', new_value):
            status = "✅ Enabled" if new_value else "❌ Disabled"
            await self.answer_callback(event, f"Auto Delete Files: {status}")
            
            # Update settings menu
            from .menu import MenuHandler
            menu_handler = MenuHandler(self.bot, self.userbot)
            await event.edit(
                "⚙️ **Settings**\n\nKonfigurasi bot:",
                buttons=menu_handler.get_settings_menu()
            )
        else:
            await self.answer_callback(event, "❌ Failed to update setting", alert=True)
    
    async def _toggle_compress_video(self, event: CallbackQuery.Event) -> None:
        """Toggle video compression setting"""
        current_value = get_setting('compress_video', True)
        new_value = not current_value
        
        if update_setting('compress_video', new_value):
            status = "✅ Enabled" if new_value else "❌ Disabled"
            await self.answer_callback(event, f"Compress Videos: {status}")
            
            # Update settings menu
            from .menu import MenuHandler
            menu_handler = MenuHandler(self.bot, self.userbot)
            await event.edit(
                "⚙️ **Settings**\n\nKonfigurasi bot:",
                buttons=menu_handler.get_settings_menu()
            )
        else:
            await self.answer_callback(event, "❌ Failed to update setting", alert=True)
    
    async def _toggle_fast_compression(self, event: CallbackQuery.Event) -> None:
        """Toggle fast compression setting"""
        current_value = get_setting('fast_compression', True)
        new_value = not current_value
        
        if update_setting('fast_compression', new_value):
            status = "✅ Enabled" if new_value else "❌ Disabled"
            await self.answer_callback(event, f"Fast Compression: {status}")
            
            # Update settings menu
            from .menu import MenuHandler
            menu_handler = MenuHandler(self.bot, self.userbot)
            await event.edit(
                "⚙️ **Settings**\n\nKonfigurasi bot:",
                buttons=menu_handler.get_settings_menu()
            )
        else:
            await self.answer_callback(event, "❌ Failed to update setting", alert=True)
    
    async def _toggle_quality(self, event: CallbackQuery.Event) -> None:
        """Cycle through compression quality settings"""
        qualities = ['low', 'medium', 'high']
        current = get_setting('compression_quality', 'medium')
        
        try:
            current_idx = qualities.index(current)
            next_idx = (current_idx + 1) % len(qualities)
            new_quality = qualities[next_idx]
        except ValueError:
            new_quality = 'medium'
        
        if update_setting('compression_quality', new_quality):
            quality_names = {
                'low': 'Low (Smallest)',
                'medium': 'Medium (Balanced)',
                'high': 'High (Best)'
            }
            
            await self.answer_callback(
                event, 
                f"Quality: {quality_names.get(new_quality, 'Medium')}"
            )
            
            # Update settings menu
            from .menu import MenuHandler
            menu_handler = MenuHandler(self.bot, self.userbot)
            await event.edit(
                "⚙️ **Settings**\n\nKonfigurasi bot:",
                buttons=menu_handler.get_settings_menu()
            )
        else:
            await self.answer_callback(event, "❌ Failed to update setting", alert=True)
    
    async def _toggle_min_size(self, event: CallbackQuery.Event) -> None:
        """Cycle through minimum compression size settings"""
        sizes = [5, 10, 20, 50]
        current = get_setting('min_size_for_compression', 10)
        
        try:
            current_idx = sizes.index(current)
            next_idx = (current_idx + 1) % len(sizes)
            new_size = sizes[next_idx]
        except ValueError:
            new_size = 10
        
        if update_setting('min_size_for_compression', new_size):
            await self.answer_callback(
                event, 
                f"Min Size: {new_size}MB"
            )
            
            # Update settings menu
            from .menu import MenuHandler
            menu_handler = MenuHandler(self.bot, self.userbot)
            await event.edit(
                "⚙️ **Settings**\n\nKonfigurasi bot:",
                buttons=menu_handler.get_settings_menu()
            )
        else:
            await self.answer_callback(event, "❌ Failed to update setting", alert=True)
    
    async def reset_settings(self, event: CallbackQuery.Event) -> None:
        """Reset all settings to default values"""
        if not await self.is_owner(event):
            await self.send_unauthorized_message(event)
            return
        
        from ..database import reset_settings
        
        if reset_settings():
            await self.answer_callback(event, "✅ Settings reset to defaults")
            
            # Update settings menu
            from .menu import MenuHandler
            menu_handler = MenuHandler(self.bot, self.userbot)
            await event.edit(
                "⚙️ **Settings**\n\nKonfigurasi bot:",
                buttons=menu_handler.get_settings_menu()
            )
        else:
            await self.answer_callback(event, "❌ Failed to reset settings", alert=True)
    
    def get_current_settings(self) -> dict:
        """Get current settings as dictionary"""
        return {
            'use_userbot_upload': get_setting('use_userbot_upload', False),
            'auto_delete_after_upload': get_setting('auto_delete_after_upload', True),
            'compress_video': get_setting('compress_video', True),
            'fast_compression': get_setting('fast_compression', True),
            'compression_quality': get_setting('compression_quality', 'medium'),
            'min_size_for_compression': get_setting('min_size_for_compression', 10)
        }
    
    def format_settings_text(self) -> str:
        """Format current settings as readable text"""
        settings = self.get_current_settings()
        
        text = "**Current Settings:**\n\n"
        text += f"• Use Userbot Upload: {'✅' if settings['use_userbot_upload'] else '❌'}\n"
        text += f"• Auto Delete Files: {'✅' if settings['auto_delete_after_upload'] else '❌'}\n"
        text += f"• Compress Videos: {'✅' if settings['compress_video'] else '❌'}\n"
        text += f"• Fast Compression: {'✅' if settings['fast_compression'] else '❌'}\n"
        text += f"• Quality: {settings['compression_quality'].upper()}\n"
        text += f"• Min Size: {settings['min_size_for_compression']}MB"
        
        return text