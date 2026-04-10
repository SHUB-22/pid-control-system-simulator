import random
from pid_controller import PIDController
from furnace import Furnace

def run_simulation(Kp, Ki, Kd, setpoint, duration=200, dt=0.1, noise_level=0.0):
    """
    Runs the full PID + Furnace simulation.

    Kp, Ki, Kd   = PID gains
    setpoint     = Target temperature in °C
    duration     = How many seconds to simulate
    dt           = Time step in seconds
    noise_level  = Amount of sensor noise to add (0 = no noise, 2 = realistic noise)
    """

    pid     = PIDController(Kp, Ki, Kd, setpoint, output_limits=(0, 100))
    furnace = Furnace(initial_temp=25.0, ambient_temp=25.0,
                      max_temp=300.0, time_constant=20.0, dead_time=2.0)

    time_list     = []
    temp_list     = []
    setpoint_list = []
    output_list   = []
    error_list    = []
    P_list        = []
    I_list        = []
    D_list        = []

    steps = int(duration / dt)

    for step in range(steps):
        t = round(step * dt, 2)

        # Add random noise to temperature reading (simulates real sensor)
        noise        = random.uniform(-noise_level, noise_level)
        current_temp = furnace.temp + noise

        heater_power, P, I, D = pid.compute(current_temp, dt)
        new_temp = furnace.update(heater_power, dt)
        error    = setpoint - new_temp

        time_list.append(t)
        temp_list.append(round(new_temp + noise, 2))
        setpoint_list.append(setpoint)
        output_list.append(round(heater_power, 2))
        error_list.append(round(error, 2))
        P_list.append(round(P, 2))
        I_list.append(round(I, 2))
        D_list.append(round(D, 2))

    return {
        "time"     : time_list,
        "temp"     : temp_list,
        "setpoint" : setpoint_list,
        "output"   : output_list,
        "error"    : error_list,
        "P"        : P_list,
        "I"        : I_list,
        "D"        : D_list,
    }


if __name__ == "__main__":
    results = run_simulation(Kp=2.0, Ki=0.1, Kd=1.0, setpoint=150, noise_level=1.0)
    print("Simulation complete!")
    print(f"Final temperature : {results['temp'][-1]} °C")
    print(f"Target (setpoint) : {results['setpoint'][-1]} °C")
    print(f"Final error       : {results['error'][-1]} °C")