from urllib.parse import urlparse
import voluptuous as vol
from homeassistant import config_entries
from homeassistant.helpers.selector import selector
from . import DOMAIN
from .payload import OPTIONAL

class Flow(config_entries.ConfigFlow, domain=DOMAIN):
    VERSION = 1

    async def async_step_user(self, user_input=None):
        return await self.form(user_input, None)

    async def async_step_reconfigure(self, user_input=None):
        return await self.form(user_input, self._get_reconfigure_entry())

    async def form(self, data, entry):
        old = entry.data if entry else {}
        errors = {}
        if data is not None:
            data = dict(data)
            data["key"] = data.get("key","").strip() or old.get("key","")
            data["wid"] = data["wid"].strip()
            for field in ("wid","key"):
                if not data[field]:
                    errors[field] = "empty"
            url = data.get("station_url","").strip()
            if url:
                try:
                    parsed = urlparse(url)
                    if parsed.scheme != "https" or parsed.netloc not in ("weathercloud.net","app.weathercloud.net","www.weathercloud.net"):
                        errors["station_url"] = "invalid_url"
                except ValueError:
                    errors["station_url"] = "invalid_url"
                data["station_url"] = url
            else:
                data.pop("station_url",None)
            if not errors:
                await self.async_set_unique_id(data["wid"])
                if entry:
                    if data["wid"] != entry.unique_id:
                        self._abort_if_unique_id_configured()
                    self.hass.config_entries.async_update_entry(entry,data=data,unique_id=data["wid"])
                    self.hass.async_create_task(self.hass.config_entries.async_reload(entry.entry_id))
                    return self.async_abort(reason="reconfigure_successful")
                self._abort_if_unique_id_configured()
                return self.async_create_entry(title="Weathercloud Publisher",data=data)
        def field(name, required=False):
            marker = vol.Required if required else vol.Optional
            if name in old and name != "key":
                return marker(name, description={"suggested_value":old[name]})
            return marker(name)
        schema = {
            field("wid",True):str,
            field("key",not entry):selector({"text":{"type":"password"}}),
            field("station_url"):str,
        }
        for name in ("temperature","humidity","last_seen",*OPTIONAL):
            schema[field(name,name in ("temperature","humidity"))] = selector({"entity":{"domain":"sensor"}})
        return self.async_show_form(step_id="reconfigure" if entry else "user",
                                    errors=errors,data_schema=vol.Schema(schema))
