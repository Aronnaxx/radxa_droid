# Dual RGB LED Control System for Radxa ZERO 3

This project implements a GPIO-based control system for two RGB LED sets on the Radxa ZERO 3 board. It demonstrates how to properly interface with the GPIO system using the modern Linux GPIO character device interface (gpiod).

## System Architecture

```mermaid
graph TD
    A[Python Application] --> B[gpiod Library]
    B --> C[Linux GPIO Character Device]
    C --> D[Hardware GPIO Controller]
    D --> E1[RGB LED Set 1]
    D --> E2[RGB LED Set 2]
    
    subgraph "Software Layer"
        A
        B
    end
    
    subgraph "Kernel Layer"
        C
    end
    
    subgraph "Hardware Layer"
        D
        E1
        E2
    end
```

## GPIO Pin Configuration

### LED Set 1
| Color  | GPIO      | Pin Number | Chip | Line |
|--------|-----------|------------|------|------|
| Red    | GPIO3_A7  | 36        | 3    | 7    |
| Green  | GPIO3_A6  | 38        | 3    | 6    |
| Blue   | GPIO3_A5  | 40        | 3    | 5    |

### LED Set 2
| Color  | GPIO      | Pin Number | Chip | Line |
|--------|-----------|------------|------|------|
| Red    | GPIO4_C3  | 19        | 4    | 19   |
| Green  | GPIO4_C5  | 21        | 4    | 21   |
| Blue   | GPIO4_C6  | 24        | 4    | 22   |

## Code Structure

```mermaid
classDiagram
    class DualLEDController {
        -dict chips
        -dict lines
        +setup()
        +set_led(color: str, state: bool)
        +set_all_leds(led_set: int, state: bool)
        +cleanup()
    }
    
    class LED_PINS {
        +dict pin_configurations
    }
    
    DualLEDController ..> LED_PINS
```

## How It Works

1. **GPIO Initialization**
   - The system uses the `gpiod` library to interface with the Linux GPIO character device
   - Each LED pin is configured as an output using `LineSettings`
   - The system maintains separate chip handles for GPIO3 and GPIO4

2. **LED Control**
   - Individual LEDs can be controlled using `set_led()`
   - All LEDs in a set can be controlled using `set_all_leds()`
   - The system automatically handles chip and line management

3. **Resource Management**
   - GPIO resources are properly managed and released on program exit
   - The cleanup process ensures all LEDs are turned off
   - Chip handles are properly closed

## Usage

1. **Running the Program**
   ```bash
   python3 dual_rgb_leds.py
   ```

2. **Default Sequence**
   - Cycles through colors in LED Set 1
   - Cycles through colors in LED Set 2
   - Blinks both sets together
   - Press Ctrl+C to exit

## GPIO Access Notes

- The system requires proper permissions to access GPIO devices
- GPIO access is handled through `/dev/gpiochipN` devices
- All GPIO pins operate at 3.3V logic level
- Maximum voltage rating for GPIOs: 3.63V

## Safety Considerations

1. **Voltage Levels**
   - All GPIOs operate at 3.3V
   - Never exceed 3.63V on any GPIO pin
   - Use appropriate current-limiting resistors for LEDs

2. **Current Limitations**
   - Each GPIO pin has current limitations
   - Use appropriate resistors for LED current limiting
   - Avoid drawing excessive current from GPIO pins

## Dependencies

- Python 3.x
- `gpiod` library
- Linux kernel with GPIO character device support

## Error Handling

The system includes robust error handling for:
- GPIO initialization failures
- Invalid LED selections
- Resource cleanup on program termination

# Radxa GPIO Testing Tools

This repository contains tools for testing and managing GPIOs on Radxa boards.

## GPIO Test Script

The `test_gpios.py` script provides a comprehensive way to test all available GPIOs on your Radxa board. It automatically detects available GPIO chips, tests unused pins, and provides detailed logging of the process.

### Features

- Automatic detection of all GPIO chips
- Safe testing that skips already-used pins
- Detailed logging to both console and file
- Proper error handling and cleanup
- Support for named pins (e.g., PIN_40, PIN_21, etc.)
- Clear output showing which pins are being tested

### Architecture

```mermaid
graph TD
    A[Start Script] --> B[Initialize GPIOTester]
    B --> C[Detect GPIO Chips]
    C --> D[For Each Chip]
    D --> E[Get Line Info]
    E --> F{Line Usable?}
    F -->|Yes| G[Test GPIO]
    F -->|No| H[Skip & Log]
    G --> I[Toggle Pin]
    I --> J[Log Results]
    H --> K[Continue to Next]
    J --> K
    K --> L{More Lines?}
    L -->|Yes| E
    L -->|No| M[Summary]
    M --> N[End]
```

### Requirements

- Python 3.6+
- `gpiod` Python package
- Root access (for GPIO operations)

### Installation

1. Install required packages:
```bash
pip install gpiod
```

2. Make the script executable:
```bash
chmod +x test_gpios.py
```

### Usage

Run the script with sudo privileges:

```bash
sudo ./test_gpios.py
```

The script will:
1. Detect all available GPIO chips
2. Test each unused GPIO line
3. Generate a log file (`gpio_test.log`)
4. Display a summary of tested and skipped pins

### Output

The script provides detailed output in both the terminal and a log file:
- Real-time status of each GPIO test
- Which pins are being skipped and why
- Error messages if any issues occur
- Summary of total pins tested and skipped

### GPIO Chip Layout

Based on the detected configuration:

| Chip | Description | Lines | Notable Pins |
|------|-------------|--------|--------------|
| gpiochip0 | gpio0 | 32 | board-led, bt_default_wake_host |
| gpiochip1 | gpio1 | 32 | PIN_3, PIN_5, PIN_37 |
| gpiochip2 | gpio2 | 32 | bt_default_rts |
| gpiochip3 | gpio3 | 32 | PIN_11, PIN_13, PIN_40 |
| gpiochip4 | gpio4 | 32 | PIN_27, PIN_28, PIN_21 |
| gpiochip5 | rk817-gpio | 3 | System GPIOs |

### Safety Notes

- The script automatically skips pins that are in use by the system
- All pins are returned to their initial state after testing
- The script can be safely interrupted with Ctrl+C
- Detailed logs help track any issues that might occur

### Troubleshooting

If you encounter issues:

1. Check the `gpio_test.log` file for detailed error messages
2. Ensure you're running with sudo privileges
3. Verify that the gpiod package is properly installed
4. Check if any other processes are using the GPIOs

### Contributing

Feel free to submit issues and enhancement requests! 