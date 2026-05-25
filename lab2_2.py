import sys
import json
from evdev import InputDevice, ecodes


device = sys.argv[1]
events = []

dev = InputDevice(device)

print(f"Слушаем {device}...")
for event in dev.read_loop():
    
    if event.type == ecodes.EV_KEY:

        key_name = ecodes.KEY[event.code]        
        events.append({"type": "EV_KEY", "code": key_name, "state": event.value})
        print(json.dumps(events, indent=2))
    elif event.type == ecodes.EV_REL:
        events.append({"Type": "EV_REL", "value": event.value})
        print(json.dumps(events, indent=2))
