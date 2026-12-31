import asyncio
from datetime import timedelta
from aiohttp import ClientError
from homeassistant.helpers.aiohttp_client import async_get_clientsession
from homeassistant.helpers.event import async_track_time_interval
from homeassistant.helpers.storage import Store
from homeassistant.helpers.dispatcher import async_dispatcher_send
from homeassistant.util.dt import utcnow
from .payload import collect

DOMAIN = "weathercloud_publisher"
PLATFORMS = ["sensor","button"]

def storage(hass, entry):
    return Store(hass,1,f"{DOMAIN}.{entry.entry_id}")

async def async_setup_entry(hass, entry):
    pub = Publisher(hass,entry)
    pub.stats.update(await pub.store.async_load() or {})
    pub.status = pub.stats.get("status", "waiting")
    entry.runtime_data = pub
    await hass.config_entries.async_forward_entry_setups(entry,PLATFORMS)
    entry.async_on_unload(async_track_time_interval(hass,pub.send,timedelta(seconds=15)))
    entry.async_create_background_task(hass,pub.send(),"Weathercloud upload")
    return True

async def async_unload_entry(hass, entry):
    async with entry.runtime_data.lock:
        ok = await hass.config_entries.async_unload_platforms(entry,PLATFORMS)
        entry.runtime_data.closed = ok
        return ok

async def async_remove_entry(hass,entry):
    await storage(hass,entry).async_remove()

class Publisher:
    def __init__(self,hass,entry):
        self.hass = hass
        self.cfg = entry.data
        self.signal = f"{DOMAIN}_{entry.entry_id}"
        self.store = storage(hass,entry)
        self.lock = asyncio.Lock()
        self.closed = False
        self.stats = dict(success=0, failed=0, last_success=None, next_send=0)
        self.status = "waiting"
        self.skipped = []
        self.device = dict(identifiers={(DOMAIN,entry.entry_id)},name="Weathercloud Publisher")
        if self.cfg.get("station_url"):
            self.device["configuration_url"] = self.cfg["station_url"]

    async def send(self,now=None):
        async with self.lock:
            if self.closed or utcnow().timestamp() < self.stats["next_send"]:
                return
            try:
                values,self.skipped = collect(self.cfg,self.hass.states.get,utcnow())
            except (ValueError,TypeError,OverflowError):
                self.status = "invalid"
            else:
                self.stats["next_send"] = utcnow().timestamp()+605
                await self.store.async_save(self.stats)
                code = await self.request(values)
                self.status = {200:"sent",400:"bad",401:"auth",429:"limit",500:"server",
                               -1:"connection"}.get(code,"unknown_response")
                self.stats["status"] = self.status
                self.stats["success" if code==200 else "failed"] += 1
                if code == 200:
                    self.stats["last_success"] = utcnow().isoformat()
                    self.stats["payload"] = values
                await self.store.async_save(self.stats)
            async_dispatcher_send(self.hass,self.signal)

    async def request(self,values):
        try:
            async with async_get_clientsession(self.hass).get(
                "https://api.weathercloud.net/v01/set",
                params=dict(wid=self.cfg["wid"],key=self.cfg["key"],**values),
                timeout=15,allow_redirects=False) as response:
                body = (await response.read()).strip()
                if response.status != 200:
                    return response.status
                return int(body) if len(body)==3 and body.isdigit() else 0
        except (TimeoutError,ClientError,OSError):
            return -1
