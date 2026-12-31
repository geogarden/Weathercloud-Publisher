from datetime import datetime
from homeassistant.components.sensor import SensorEntity,SensorDeviceClass
from homeassistant.helpers.dispatcher import async_dispatcher_connect

async def async_setup_entry(hass,entry,async_add_entities):
    async_add_entities([Metric(entry,k) for k in ("status","success","failed","last_success")])

class Metric(SensorEntity):
    _attr_should_poll = False
    _attr_has_entity_name = True

    def __init__(self,entry,key):
        self.pub = entry.runtime_data
        self.key = key
        self._attr_device_info = self.pub.device
        self._attr_unique_id = entry.entry_id if key=="status" else f"{entry.entry_id}_{key}"
        self._attr_translation_key = key
        self._attr_icon = "mdi:cloud-upload" if key=="status" else "mdi:counter"
        if key=="last_success":
            self._attr_device_class = SensorDeviceClass.TIMESTAMP
            self._attr_icon = "mdi:clock-check"
        if key=="status":
            self._attr_device_class = SensorDeviceClass.ENUM
            self._attr_options = "waiting invalid sent bad auth limit server connection unknown_response".split()

    async def async_added_to_hass(self):
        self.async_on_remove(async_dispatcher_connect(self.hass,self.pub.signal,self.async_write_ha_state))

    @property
    def native_value(self):
        if self.key=="status":
            return self.pub.status
        value = self.pub.stats[self.key]
        if self.key=="last_success" and value:
            return datetime.fromisoformat(value)
        return value

    @property
    def extra_state_attributes(self):
        if self.key=="status":
            stats = self.pub.stats
            return dict(last_success=stats["last_success"],skipped=self.pub.skipped,
                        next_allowed=stats["next_send"],**stats.get("payload",{}))
        return None
