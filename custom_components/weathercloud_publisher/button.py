from homeassistant.components.button import ButtonEntity
from homeassistant.exceptions import HomeAssistantError
from homeassistant.util.dt import utcnow
from . import DOMAIN

async def async_setup_entry(hass,entry,async_add_entities):
    async_add_entities([Send(entry)])

class Send(ButtonEntity):
    _attr_has_entity_name = True
    _attr_translation_key = "send"
    _attr_icon = "mdi:cloud-upload-outline"

    def __init__(self,entry):
        self.pub = entry.runtime_data
        self._attr_device_info = self.pub.device
        self._attr_unique_id = entry.entry_id+"_send"

    async def async_press(self):
        if self.pub.lock.locked() or self.pub.stats["next_send"] > utcnow().timestamp():
            raise HomeAssistantError(translation_domain=DOMAIN,translation_key="limit")
        await self.pub.send()
