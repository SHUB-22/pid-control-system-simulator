class PIDController:
    """
    PID Controller with anti-windup.
    Think of this as the 'brain' that controls your process.
    Kp = Proportional gain  (reacts to current error)
    Ki = Integral gain      (reacts to accumulated past error)
    Kd = Derivative gain    (reacts to how fast error is changing)
    """

    def __init__(self, Kp, Ki, Kd, setpoint, output_limits=(0, 100)):
        self.Kp = Kp
        self.Ki = Ki
        self.Kd = Kd
        self.setpoint = setpoint          # The target value you want (e.g. 100°C)

        self.output_min = output_limits[0]  # Minimum controller output (e.g. 0%)
        self.output_max = output_limits[1]  # Maximum controller output (e.g. 100%)

        self._integral = 0.0              # Stores accumulated error over time
        self._prev_error = 0.0            # Stores last error (needed for derivative)

    def compute(self, current_value, dt):
        """
        Call this every time step to get the controller output.
        current_value = current temperature (or speed, pressure, etc.)
        dt            = time step in seconds (e.g. 0.1 means every 0.1 seconds)
        """

        # Step 1: Calculate error (how far are we from the target?)
        error = self.setpoint - current_value

        # Step 2: Proportional term (bigger error = bigger reaction)
        P = self.Kp * error

        # Step 3: Integral term (accumulate error over time)
        self._integral += error * dt

        # Anti-windup: stop integral from growing too large
        # (prevents the controller from going crazy when error is large for long)
        self._integral = max(min(self._integral, self.output_max / self.Ki if self.Ki != 0 else self._integral), 
                             self.output_min / self.Ki if self.Ki != 0 else self._integral)

        I = self.Ki * self._integral

        # Step 4: Derivative term (how fast is the error changing?)
        derivative = (error - self._prev_error) / dt if dt > 0 else 0
        D = self.Kd * derivative

        # Step 5: Save current error for next time step
        self._prev_error = error

        # Step 6: Add all three terms together
        output = P + I + D

        # Step 7: Clamp output between min and max (e.g. heater can't be more than 100%)
        output = max(self.output_min, min(self.output_max, output))

        return output, P, I, D   # Return output + individual terms for plotting

    def reset(self):
        """Reset the controller (use when setpoint changes drastically)"""
        self._integral = 0.0
        self._prev_error = 0.0

    def update_setpoint(self, new_setpoint):
        """Change the target value"""
        self.setpoint = new_setpoint