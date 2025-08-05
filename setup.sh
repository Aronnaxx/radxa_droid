#!/bin/bash

# Set up error handling
set -e
echo "Starting setup for LED control script..."

# Function to log messages
log() {
    echo "[$(date '+%Y-%m-%d %H:%M:%S')] $1"
}

# Check if running as root
if [ "$EUID" -ne 0 ]; then
    log "Error: Please run as root (use sudo)"
    exit 1
fi

# Install system-level required packages
log "Installing required system packages..."
apt-get update
apt-get install -y python3 python3-pip python3-venv python3-dev libgpiod-dev

# Create virtual environment
log "Creating Python virtual environment..."
python3 -m venv .venv
source .venv/bin/activate

# Install Python dependencies
log "Installing Python dependencies..."
python3 -m pip install --upgrade pip wheel
python3 -m pip install gpiod

# Make the Python script executable
chmod +x gpio_test.py

# Create activation script
cat > activate_env.sh << 'EOF'
#!/bin/bash
source .venv/bin/activate
EOF
chmod +x activate_env.sh

# Set up GPIO permissions
log "Setting up GPIO permissions..."
if ! grep -q gpio /etc/group; then
    groupadd gpio
fi
usermod -aG gpio $USER
if [ -d "/dev" ]; then
    find /dev -name 'gpiochip*' -exec chmod g+rw {} \;
fi

# Create udev rule for persistent GPIO permissions
cat > /etc/udev/rules.d/99-gpio.rules << 'EOF'
SUBSYSTEM=="gpio", KERNEL=="gpiochip*", GROUP="gpio", MODE="0660"
EOF
udevadm control --reload-rules
udevadm trigger

log "Setup completed successfully!"
log "Important: You may need to reboot for all changes to take effect"
log "After reboot:"
log "1. Activate the virtual environment: source activate_env.sh"
log "2. Run the LED control script: python3 gpio_test.py" 