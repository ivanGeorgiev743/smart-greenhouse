from gpiozero import LED
from lcd_library import LCD
from adafruit_ads1x15.analog_in import AnalogIn
from adafruit_ads1x15.ads1115 import ADS1115
from threading import Timer
import adafruit_dht
import adafruit_character_lcd.character_lcd as characterlcd
import adafruit_ads1x15.ads1115 as ADS
import busio
import board
import digitalio
import time

# I2C connection.
i2c = busio.I2C(board.SCL, board.SDA)

# Creating ADS1115.
ads = ADS.ADS1115(i2c, address=0x48)

# Setting the gain.
ads.gain = 1

# Low read speed.
ads.data_rate = 8

# Reading from channel A0.
chan = AnalogIn(ads, 0)

# Creating fan variable to control the fan and setting it to GPIO 27.
fan = digitalio.DigitalInOut(board.D27)

# Setting fan variable as output.
fan.direction = digitalio.Direction.OUTPUT

# Creating relay variable for the relay module and setting it to GPIO17.
relay = digitalio.DigitalInOut(board.D17)

# Setting relay variable as output.
relay.direction = digitalio.Direction.OUTPUT

# Setting dht11_sensor to GPIO22.
dht11_sensor = adafruit_dht.DHT11(board.D22)

# Setting the LCD1602 display for the I2C protocol at address 0x3f, backlight status True.
lcd = LCD(2, 0x3f, True)

# Setting temp_symbol variable to store the degrees symbol for the temperature.
temp_symbol = chr(223)

dry_value = 18360

wet_value = 8420

while True:
    # Calculating the moisture in percentage.
    current = chan.value
    moisture_percent = (dry_value - current) / (dry_value - wet_value) * 100
    moisture_percetn = max(0, min(100, moisture_percent))

    # Retry for I2C.
    try:
        current = chan.value
    except OSError:
        print('I2C glitch')
        time.sleep(0.2)
        continue

    # Creating temp_data variable to store the temperature.
    temp_data = dht11_sensor.temperature

    # Printing on the LCD1602 the temperature.
    lcd.message(f"Temp: {temp_data}{temp_symbol}C", 1)

    # Printing on the LCD1602 the soil moisture.
    lcd.message(f"Moisture: {moisture_percent:.1f}%", 2)

    # Retry for DHT11.
    temp_data = None
    for _ in range(5):
        try:
            temp_data = dht11_sensor.temperature
            break
        except RuntimeError:
            time.sleep(1)
    if temp_data is None:
        continue

    # Setting if statement so when the temperature is 23 degrees or higher the fan turns on.
    if temp_data >= 23:
        # Setting fan variable to True so the fan can start.
        fan.value = True
    # Else statement when the temperature is below 23 degrees the fan turns off.
    else:
        # Setting fan variable to False so the fan can stop.
        fan.value = False

    # Turning on the relay module and starting the water pump when the moisture is below 40%.
    if moisture_percent < 40:
        fan.value = False
        relay.value = True
        time.sleep(3)
        relay.value = False
        time.sleep(3)

    # Turning off the relay module and stopping the water pump when the moisture is above 40%.
    else:
    	relay.value = False

relay.deinit()
fan.deinit()
