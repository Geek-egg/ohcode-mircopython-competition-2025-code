import time

try:
    ticks_ms = time.ticks_ms
    ticks_diff = time.ticks_diff
except AttributeError:
    ticks_ms = lambda: int(time.time() * 1000)
    ticks_diff = lambda a, b: a - b

from lib.ob_WeLineFollower import ob_WeLineFollower
from lib.ob_We130DCMotor import ob_We130DCMotor


class PIDController:
    def __init__(self, kp=0.8, ki=0.0, kd=0.12, integral_limit=1000):
        self.kp = kp
        self.ki = ki
        self.kd = kd
        self.integral = 0
        self.last_error = 0
        self.last_time = ticks_ms()
        self.integral_limit = integral_limit

    def update(self, error):
        now = ticks_ms()
        dt = max((ticks_diff(now, self.last_time) / 1000.0), 0.001)
        self.last_time = now

        self.integral = max(min(self.integral + error * dt, self.integral_limit), -self.integral_limit)
        derivative = (error - self.last_error) / dt
        self.last_error = error

        return self.kp * error + self.ki * self.integral + self.kd * derivative


class TuoJieLineFollowerRobot:
    def __init__(self, line_port, left_motor_port, right_motor_port):
        self.sensor = ob_WeLineFollower(line_port)
        self.left_motor = ob_We130DCMotor(left_motor_port)
        self.right_motor = ob_We130DCMotor(right_motor_port)
        self.pid = PIDController(kp=0.8, ki=0.0, kd=0.12)
        self.thresholds = {'L1': 150, 'L2': 150, 'R1': 150, 'R2': 150}
        self.last_error = 0

    def _read_raw_values(self):
        if self.sensor.updateData() == 0:
            return None
        return {
            'L1': self.sensor.S1,
            'L2': self.sensor.S2,
            'R1': self.sensor.S3,
            'R2': self.sensor.S4,
        }

    def read_gray_values(self):
        values = self._read_raw_values()
        if values is None:
            return {'L1': 0, 'L2': 0, 'R1': 0, 'R2': 0}
        return values

    def sensor_state(self, values):
        return {
            'L1': values['L1'] > self.thresholds['L1'],
            'L2': values['L2'] > self.thresholds['L2'],
            'R1': values['R1'] > self.thresholds['R1'],
            'R2': values['R2'] > self.thresholds['R2'],
        }

    def calibrate_sensors(self):
        print('CALIBRATE WHITE...')
        white_samples = {'L1': [], 'L2': [], 'R1': [], 'R2': []}
        black_samples = {'L1': [], 'L2': [], 'R1': [], 'R2': []}

        for _ in range(30):
            values = self.read_gray_values()
            for key in white_samples:
                white_samples[key].append(values[key])
            time.sleep_ms(50)

        print('CALIBRATE BLACK...')
        for _ in range(30):
            values = self.read_gray_values()
            for key in black_samples:
                black_samples[key].append(values[key])
            time.sleep_ms(50)

        for key in self.thresholds:
            white_avg = sum(white_samples[key]) / len(white_samples[key])
            black_avg = sum(black_samples[key]) / len(black_samples[key])
            self.thresholds[key] = int((white_avg + black_avg) / 2)

        print('CALIBRATE DONE', self.thresholds)

    def _normalize_speed(self, speed):
        speed = max(-1023, min(1023, speed))
        mapped = int(speed * 255 / 1023)
        return max(-255, min(255, mapped))

    def set_motor_speed(self, left_speed, right_speed):
        self.left_motor.run(self._normalize_speed(left_speed))
        self.right_motor.run(self._normalize_speed(right_speed))

    def stop_motors(self):
        self.left_motor.run(0)
        self.right_motor.run(0)
        print('MOTORS STOPPED')

    def pid_line_follow(self):
        values = self.read_gray_values()
        states = self.sensor_state(values)

        weights = {'L2': -3, 'L1': -1, 'R1': 1, 'R2': 3}
        error = 0
        weight_sum = 0
        for key, weight in weights.items():
            error += weight * (1 if states[key] else 0)
            weight_sum += abs(weight)

        if weight_sum == 0:
            error = self.last_error

        self.last_error = error
        correction = self.pid.update(error)

        base_speed = 200
        left_speed = int(base_speed - correction)
        right_speed = int(base_speed + correction)
        self.set_motor_speed(left_speed, right_speed)

        status = '-' if any(states.values()) else '!'
        print('SENSORS', values, 'STATES', states, 'ERROR', error, 'STATUS', status)

    def run(self, calibrate=True):
        if calibrate:
            self.calibrate_sensors()

        try:
            while True:
                self.pid_line_follow()
                time.sleep_ms(20)
        except KeyboardInterrupt:
            self.stop_motors()
            print('EXIT')
