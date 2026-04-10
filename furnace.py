class Furnace:
    """
    This simulates a real furnace (or any heating system).
    
    Imagine a furnace with a heater inside.
    - You give it power (0% to 100%)
    - It slowly heats up towards a temperature
    - It also loses heat to the surrounding environment
    
    This is called a First Order System in control engineering.
    """

    def __init__(self, 
                 initial_temp=25.0,    # Starting temperature (room temp in °C)
                 ambient_temp=25.0,    # Outside/room temperature (°C)
                 max_temp=300.0,       # Max temp the heater can reach at 100% power
                 time_constant=20.0,   # How fast the furnace heats up (seconds)
                 dead_time=2.0):       # Delay before furnace starts reacting (seconds)
        
        self.temp = initial_temp       # Current temperature of the furnace
        self.ambient_temp = ambient_temp
        self.max_temp = max_temp
        self.time_constant = time_constant  # Higher = slower furnace
        self.dead_time = dead_time          # Real furnaces don't react instantly

        # Dead time buffer: stores recent heater commands
        # The furnace only 'sees' commands from a few seconds ago
        buffer_size = max(1, int(dead_time * 10))  # 10 steps per second
        self.input_buffer = [0.0] * buffer_size

    def update(self, heater_power, dt):
        """
        Update the furnace temperature for one time step.
        
        heater_power = controller output (0 to 100%)
        dt           = time step in seconds (e.g. 0.1)
        
        Returns the new furnace temperature.
        """

        # Step 1: Apply dead time
        # Push new command into buffer, read old delayed command
        delayed_power = self.input_buffer.pop(0)    # Get the old command
        self.input_buffer.append(heater_power)       # Add new command at the end

        # Step 2: Calculate what temperature the heater is 'pushing' towards
        # At 100% power → max_temp, at 0% power → ambient_temp
        target_temp = self.ambient_temp + (delayed_power / 100.0) * (self.max_temp - self.ambient_temp)

        # Step 3: Furnace temperature moves slowly towards target_temp
        # This is the first-order differential equation:
        # dT/dt = (target - current) / time_constant
        dT = (target_temp - self.temp) / self.time_constant

        # Step 4: Update temperature
        self.temp += dT * dt

        return round(self.temp, 2)

    def reset(self, initial_temp=25.0):
        """Reset furnace back to starting conditions"""
        self.temp = initial_temp
        buffer_size = len(self.input_buffer)
        self.input_buffer = [0.0] * buffer_size