#!/usr/bin/env python3

import gpiod
import time
from typing import Dict

# GPIO Configuration for both RGB LEDs
LED_PINS = {
    # First RGB LED
    'red1': {'chip': 3, 'line': 7},    # GPIO3_A7 (Pin 36)
    'green1': {'chip': 3, 'line': 6},  # GPIO3_A6 (Pin 38)
    'blue1': {'chip': 3, 'line': 5},   # GPIO3_A5 (Pin 40)
    
    # Second RGB LED
    'red2': {'chip': 4, 'line': 19},   # GPIO4_C3 (Pin 19)
    'green2': {'chip': 4, 'line': 21}, # GPIO4_C5 (Pin 21)
    'blue2': {'chip': 4, 'line': 18}   # GPIO4_C2 (Pin 23)
}

class DualLEDController:
    def __init__(self):
        self.chips = {}
        self.lines = {}
        
    def setup(self):
        """Initialize GPIO lines for both LED sets"""
        for color, pin_config in LED_PINS.items():
            chip_num = pin_config['chip']
            line_num = pin_config['line']
            
            # Create chip if not exists
            if chip_num not in self.chips:
                self.chips[chip_num] = gpiod.Chip(f"/dev/gpiochip{chip_num}")
            
            # Configure line settings
            settings = gpiod.line_settings.LineSettings(
                direction=gpiod.line.Direction.OUTPUT
            )
            
            # Request lines with config
            config = {line_num: settings}
            self.lines[color] = {
                'chip': self.chips[chip_num],
                'lines': self.chips[chip_num].request_lines(config=config),
                'line_num': line_num
            }

    def set_led(self, color: str, state: bool):
        """Set the state of a specific LED"""
        if color in self.lines:
            value = gpiod.line.Value.ACTIVE if state else gpiod.line.Value.INACTIVE
            self.lines[color]['lines'].set_value(
                self.lines[color]['line_num'], 
                value
            )

    def set_all_leds(self, led_set: int, state: bool):
        """Set all LEDs in a set (1 or 2) to the same state"""
        colors = [f"{c}{led_set}" for c in ['red', 'green', 'blue']]
        for color in colors:
            self.set_led(color, state)

    def cleanup(self):
        """Release all GPIO resources"""
        for color in self.lines:
            if 'lines' in self.lines[color]:
                self.set_led(color, False)
        
        for chip in self.chips.values():
            chip.close()

def main():
    led_controller = DualLEDController()
    
    try:
        led_controller.setup()
        
        while True:
            # LED Set 1 sequence
            for color in ['red1', 'green1', 'blue1']:
                led_controller.set_led(color, True)
                time.sleep(1)
                led_controller.set_led(color, False)
            
            # LED Set 2 sequence
            for color in ['red2', 'green2', 'blue2']:
                led_controller.set_led(color, True)
                time.sleep(1)
                led_controller.set_led(color, False)
            
            # Both sets together
            led_controller.set_all_leds(1, True)
            led_controller.set_all_leds(2, True)
            time.sleep(1)
            led_controller.set_all_leds(1, False)
            led_controller.set_all_leds(2, False)
            time.sleep(1)
            
    except KeyboardInterrupt:
        print("Program interrupted by user")
    finally:
        led_controller.cleanup()

if __name__ == "__main__":
    main() 