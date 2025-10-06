
# -*- coding: utf-8 -*-
import os
from aiohttp import web
import logging
from unittest.mock import MagicMock, patch
import asyncio
import random
from cbpi.api import *

logger = logging.getLogger(__name__)

import serial

class controller():
    def __init__(self, port):
        self.ser = serial.Serial(port,
            baudrate=9600,
            parity=serial.PARITY_NONE,
            stopbits=serial.STOPBITS_ONE,
            bytesize=serial.EIGHTBITS,
            timeout=5)

    def get_data(self):
        raw_data = self.ser.readline().decode().strip()
        data = raw_data.split(',')
        ret = {}
        if len(data)==2:
            ret['temp'] = float(data[0])
            if data[1] == '1':
                ret['relay'] = True
            else:
                ret['relay'] = False
        else:
            ret['temp'] = None
            ret['relay'] = None
        return ret

    def set_relay(self, status: bool):
        if status:
            byte_string = bytes('ON\r', 'utf-8')
        else:
            byte_string = bytes('OFF\r', 'utf-8')
        self.ser.write(byte_string)

@parameters([])
class OneWireSensor(CBPiSensor):
    
    def __init__(self, cbpi, id, props):
        super(OneWireSensor, self).__init__(cbpi, id, props)
        self.ser = controller('/dev/ttyACM0')
        self.value = self.ser.get_data()['temp']

    @action(key="Test", parameters=[])
    async def action1(self, **kwargs):
        print("ACTION!", kwargs)

    async def run(self):

        while self.running is True:
            self.value = self.ser.get_data()['temp']
            self.push_update(self.value)
            await asyncio.sleep(1)
    
    def get_state(self):
        return dict(value=self.value)

@parameters([])
class RelaySensor(CBPiSensor):
    
    def __init__(self, cbpi, id, props):
        super(RelaySensor, self).__init__(cbpi, id, props)
        self.ser = controller('/dev/ttyACM0')
        self.value = self.ser.get_data()['relay']

    @action(key="Test", parameters=[])
    async def action1(self, **kwargs):
        print("ACTION!", kwargs)

    async def run(self):

        while self.running is True:
            self.value = self.ser.get_data()['relay']
            self.push_update(self.value)
            await asyncio.sleep(1)
    
    def get_state(self):
        return dict(value=self.value)

@parameters([])
class RelayActor(CBPiActor):

    @action("action", parameters={})
    async def action(self, **kwargs):
        print("Action Triggered", kwargs)
        pass
    
    def on_start(self):
        self.state = True
        pass

    async def on(self, power=0):        
        logger.info("RELAYACTOR %s ON" % self.id)        
        self.ser = controller('/dev/ttyACM0')
        self.ser.set_relay(True)
        self.state = True

    async def off(self):
        logger.info("RELAYACTOR %s OFF " % self.id)        
        self.ser = controller('/dev/ttyACM0')
        self.ser.set_relay(False)
        self.state = False

    def get_state(self):
        return self.state
    
    async def run(self):
        pass


def setup(cbpi):
    cbpi.plugin.register("OneWireSensor", OneWireSensor)
    cbpi.plugin.register("RelaySensor", RelaySensor)
    cbpi.plugin.register("RelayActor", RelayActor)
    pass
