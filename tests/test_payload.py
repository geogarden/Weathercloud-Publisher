from datetime import datetime,timezone,timedelta
from types import SimpleNamespace
import unittest,sys
sys.path.insert(0,"custom_components/weathercloud_publisher")
from payload import collect,measurements

class TestWeather(unittest.TestCase):
    now=datetime.now(timezone.utc)
    def test_reference(self):
        self.assertEqual(measurements(6.4,83,None,self.now),dict(temp=64,hum=83,dew=37))
    def test_bad(self):
        for v in [('unknown',80,None),(10,101,None),(10,60,(self.now-timedelta(minutes=16)).isoformat())]:
            self.assertRaises(ValueError,measurements,*v,self.now)
    def test_extra(self):
        data={'temperature':(-4,'°C'),'humidity':(0,'%'),'tempin':(22,'°C'),'humin':(40,'%'),'bar':(1013,'hPa'),'wspd':(3.2,'m/s'),'wdir':(150,'°'),'rain':(2.4,'mm')}
        def get(k):
            return SimpleNamespace(state=str(data[k][0]),attributes={'unit_of_measurement':data[k][1]})
        cfg={k:k for k in data}
        self.assertEqual(collect(cfg,get,self.now),(dict(temp=-40,hum=0,tempin=220,humin=40,bar=10130,wspd=32,wdir=150,rain=24),[]))
        data["wspd"]=(42,"km/h")
        self.assertEqual(collect(cfg,get,self.now)[1],["wspd"])
