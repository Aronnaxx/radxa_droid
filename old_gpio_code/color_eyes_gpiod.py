#!/usr/bin/env python3

import gpiod
import time
from typing import Dict, List, Tuple
import logging
import itertools

'''
Orientation is "facing" the front of the robot
   ______________________________
  /  _______       ________      \
 /   | LEFT |      | RIGHT |      \
/__________________________________\

'''

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# GPIO Configuration for both RGB LEDs
LED_PINS = {
    # First RGB LED (Left Eye)
    'leftRed': {'chip': 3, 'line': 7},    # GPIO3_A7 (Pin 36)
    'leftGreen': {'chip': 3, 'line': 6},  # GPIO3_A6 (Pin 38)
    'leftBlue': {'chip': 3, 'line': 5},   # GPIO3_A5 (Pin 40)
    
    # Second RGB LED (Right Eye)
    'rightRed': {'chip': 4, 'line': 19},   # GPIO4_C3 (Pin 19)
    'rightGreen': {'chip': 4, 'line': 21}, # GPIO4_C5 (Pin 21)
    'rightBlue': {'chip': 4, 'line': 18}   # GPIO4_C2 (Pin 23)
}

class DualLEDController:
    def __init__(self):
        self.chips = {}
        self.lines = {}
        
    def setup(self):
        """Initialize GPIO lines for both LED sets"""
        logger.info("Initializing GPIO lines for both LED sets")
        for color, pin_config in LED_PINS.items():
            chip_num = pin_config['chip']
            line_num = pin_config['line']
            
            # Create chip if not exists
            if chip_num not in self.chips:
                logger.debug(f"Creating chip for GPIO{chip_num}")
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
        logger.info("GPIO initialization complete")

    def set_led(self, color: str, state: bool):
        """Set the state of a specific LED"""
        if color in self.lines:
            value = gpiod.line.Value.ACTIVE if state else gpiod.line.Value.INACTIVE
            self.lines[color]['lines'].set_value(
                self.lines[color]['line_num'], 
                value
            )
            logger.debug(f"Set {color} to {'on' if state else 'off'}")

    def set_color_combination(self, left_colors: List[str], right_colors: List[str]):
        """Set a specific color combination for both eyes"""
        # Reset all LEDs first
        for color in self.lines:
            self.set_led(color, False)
        
        # Set the specified colors for left eye
        for color in left_colors:
            self.set_led(f"left{color.capitalize()}", True)
        
        # Set the specified colors for right eye
        for color in right_colors:
            self.set_led(f"right{color.capitalize()}", True)

    def get_color_combinations(self) -> List[List[str]]:
        """Generate all possible color combinations"""
        base_colors = ['red', 'green', 'blue']
        combinations = []
        
        # Generate all possible combinations (1 to 3 colors)
        for r in range(1, len(base_colors) + 1):
            for combo in itertools.combinations(base_colors, r):
                combinations.append(list(combo))
        
        return combinations

    def cleanup(self):
        """Release all GPIO resources"""
        logger.info("Cleaning up GPIO resources")
        for color in self.lines:
            if 'lines' in self.lines[color]:
                self.set_led(color, False)
        
        for chip in self.chips.values():
            chip.close()
        logger.info("Cleanup complete")

def main():
    led_controller = DualLEDController()
    
    try:
        led_controller.setup()
        color_combinations = led_controller.get_color_combinations()
        
        # Initialize both eyes to white (all RGB on)
        logger.info("Initializing both eyes to white")
        all_colors = ['red', 'green', 'blue']
        led_controller.set_color_combination(all_colors, all_colors)
        time.sleep(2)  # Hold white for 2 seconds before starting cycle
        
        logger.info("Starting color cycle sequence")
        while True:
            # Cycle through all color combinations
            for combo in color_combinations:
                logger.info(f"Setting color combination: {combo}")
                # Apply same combination to both eyes
                led_controller.set_color_combination(combo, combo)
                time.sleep(1)
            
    except KeyboardInterrupt:
        logger.info("Program interrupted by user")
    finally:
        led_controller.cleanup()

if __name__ == "__main__":
    main() 