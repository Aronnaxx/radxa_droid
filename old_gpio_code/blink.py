import gpiod
from time import sleep

chip_number = 3
line_number = 5

with gpiod.Chip(f"/dev/gpiochip{chip_number}") as chip:
	
	settings = gpiod.line_settings.LineSettings(
	    direction = gpiod.line.Direction.OUTPUT
	)
	
	config = {
	    line_number: settings
	}
	
	lines = chip.request_lines(config=config)
	
	try:
	    while True:
	        lines.set_value(line_number, gpiod.line.Value.ACTIVE)
	        print("Pin state HIGH")
	        sleep(1)
	        
	        lines.set_value(line_number, gpiod.line.Value.INACTIVE)
	        print("Pin state LOW")
	        sleep(1)
	except KeyboardInterrupt:
	    lines.set_value(line_number, gpiod.line.Value.INACTIVE)

print("Done.")