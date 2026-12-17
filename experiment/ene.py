import json


# Global signal speed — propagation through the "chemical space" is uniform.
# Distance traversed per simulated second.
SIGNAL_SPEED = 0.4


class Signal:
    """An impulse travelling along an Axon.

    `amplitude` is the strength delivered on arrival (multiplied by the axon's weight).
    Speed is global (`SIGNAL_SPEED`) — every impulse travels at the same rate
    until the medium model becomes non-uniform. Speed is cached on the signal
    itself so the visualizer can render movement without re-reading globals.
    """
    def __init__(self, amplitude, speed=SIGNAL_SPEED):
        self.amplitude = amplitude
        self.speed = speed
        self.distance_travelled = 0


class Axon:
    def __init__(self, input_cell, output_cell, distance=1, weight=1.0):
        self.distance = distance
        self.weight = weight
        self.input_cell = input_cell
        self.output_cell = output_cell
        input_cell.output_axons.append(self)
        output_cell.input_axons.append(self)
        self.signals = []

    def make_signal(self, amplitude):
        self.signals.append(Signal(amplitude))

    def update(self, elapsed_time):
        for signal in self.signals:
            signal.distance_travelled += signal.speed * elapsed_time
            if signal.distance_travelled >= self.distance:
                self.output_cell.receive(signal.amplitude * self.weight)
        self.signals = [s for s in self.signals if s.distance_travelled < self.distance]

    def to_dict(self):
        return {
            "input_cell_id": hex(id(self.input_cell)),
            "output_cell_id": hex(id(self.output_cell)),
            "distance": self.distance,
            "weight": self.weight,
        }


class Cell:
    """A neuron with linear leaky integration.

    State:
      value       — accumulated input charge.
      decay       — LINEAR leak per second (subtracted directly, not exponential).
                    Matches the "вычитаем -1 в секунду" intuition.
      resistance  — fire threshold; once value reaches it the cell spikes.
      multiplier  — amplitude of the spike it emits. All-or-nothing: each spike
                    is the same size regardless of accumulated value (biology
                    encodes intensity via spike *frequency*, not amplitude).
    """
    def __init__(self, resistance=1, multiplier=1, decay=0.5, name=""):
        self.output_axons = []
        self.input_axons  = []
        self.resistance   = resistance
        self.multiplier   = multiplier
        self.decay        = decay
        self.name         = name
        self.value        = 0
        self.fired_count  = 0   # monotonic spike counter — observers diff it to detect fires

    def receive(self, amplitude):
        self.value += amplitude

    def update(self, elapsed_time):
        # linear leak toward zero (clamped)
        if self.value > 0 and self.decay > 0:
            self.value = max(0.0, self.value - self.decay * elapsed_time)
        # all-or-nothing spike. Strict `>`: the cell fires when the accumulated
        # input *overcomes* its resistance. `value - resistance > 0` ⇔ "energy
        # left over after pushing through" — matches the perceptron `wx-b > 0`
        # convention used in target.md, so `resistance` in JSON files equals
        # the `bias` of the corresponding perceptron formula.
        if self.value > self.resistance:
            for axon in self.output_axons:
                axon.make_signal(self.multiplier)
            self.value = 0
            self.fired_count += 1

    def to_dict(self):
        return {
            "resistance": self.resistance,
            "multiplier": self.multiplier,
            "decay":      self.decay,
            "name":       self.name,
        }


class SensorCell:
    """Input port with a sampling rate.

    write(v)   — sets the input level. The sensor doesn't fire here.
    update(dt) — accumulates dt; every 1/read_rate seconds, if the level is positive,
                 emits ONE impulse of amplitude=level on every outgoing axon.
                 Hold the key → continuous polling stream. Release → silence.

    read_rate is in Hz. The first impulse fires at first tick where the accumulator
    has reached the interval, so press-and-release gives at least one spike per axon
    if the key was held longer than 1/read_rate.
    """
    def __init__(self, read_rate=1.0, name=""):
        self.output_axons = []
        self.value = 0
        self.read_rate = read_rate
        self.name = name
        self._sample_acc = 0.0

    def write(self, value):
        """Set the input level. The first impulse fires on the next sensor.update
        boundary once 1/read_rate seconds of held input have elapsed. We do NOT
        emit immediately on write — emitting between tick boundaries would give
        signal_0 an extra tick of axon advance before signal_1 is born, so the
        signal_0 ↔ signal_1 visual gap would be shorter than the rest. Letting
        sensor.update do all emissions keeps the stream uniformly spaced.
        """
        self.value = value
        self._sample_acc = 0.0

    def update(self, elapsed_time):
        if self.value <= 0 or self.read_rate <= 0:
            return
        self._sample_acc += elapsed_time
        interval = 1.0 / self.read_rate
        while self._sample_acc >= interval:
            self._sample_acc -= interval
            for axon in self.output_axons:
                axon.make_signal(self.value)

    def to_dict(self):
        return {"read_rate": self.read_rate, "name": self.name}


class MotorCell:
    def __init__(self, name=""):
        self.input_axons = []
        self.value = 0
        self.name = name

    def read(self):
        return self.value

    def receive(self, value):
        self.value += value

    def update(self, elapsed_time):
        pass

    def to_dict(self):
        return {"name": self.name}


class SpikingNN:
    def __init__(self, sensor_count, motor_count):
        self.sensorcells = []
        for _ in range(sensor_count):
            self.sensorcells.append(SensorCell())

        self.motorcells = []
        for _ in range(motor_count):
            self.motorcells.append(MotorCell())

        self.cells = []
        self.axons = []

    def add_cell(self, resistance=1, multiplier=1, decay=0.5, name=""):
        cell = Cell(resistance, multiplier, decay, name)
        self.cells.append(cell)
        return cell

    def add_sensor(self, read_rate=1.0, name=""):
        s = SensorCell(read_rate, name)
        self.sensorcells.append(s)
        return s

    def add_motor(self, name=""):
        m = MotorCell(name)
        self.motorcells.append(m)
        return m

    def remove_axon(self, axon):
        if axon in self.axons:
            self.axons.remove(axon)
        if hasattr(axon.input_cell, 'output_axons') and axon in axon.input_cell.output_axons:
            axon.input_cell.output_axons.remove(axon)
        if hasattr(axon.output_cell, 'input_axons') and axon in axon.output_cell.input_axons:
            axon.output_cell.input_axons.remove(axon)

    def remove_cell(self, cell):
        for ax in list(self.axons):
            if ax.input_cell is cell or ax.output_cell is cell:
                self.remove_axon(ax)
        if cell in self.cells:        self.cells.remove(cell)
        elif cell in self.sensorcells: self.sensorcells.remove(cell)
        elif cell in self.motorcells:  self.motorcells.remove(cell)

    def connect(self, input_cell, output_cell, distance=1, weight=1.0):
        axon = Axon(input_cell, output_cell, distance, weight)
        self.axons.append(axon)
        return axon

    def write(self, values):
        assert len(self.sensorcells) == len(values)
        for cell, v in zip(self.sensorcells, values):
            cell.write(v)

    def read(self):
        return [cell.read() for cell in self.motorcells]

    def update(self, elapsed_time):
        for cell in self.sensorcells:
            cell.update(elapsed_time)
        for cell in self.cells:
            cell.update(elapsed_time)
        for axon in self.axons:
            axon.update(elapsed_time)

    def reset_motors(self):
        for cell in self.motorcells:
            cell.value = 0

    # FIXME: добавить полный reset() — сброс всех клеток, моторов и сигналов в аксонах
    #   нужен для прогона таблицы истинности (несколько тестов подряд на одной сети)

    def to_dict(self):
        return {
            "sensorcells": [c.to_dict() for c in self.sensorcells],
            "motorcells": [c.to_dict() for c in self.motorcells],
            "cells": [c.to_dict() for c in self.cells],
            "axons": [a.to_dict() for a in self.axons],
        }

    def dumps(self):
        return json.dumps(self.to_dict(), indent=2)


# --- test ---
if __name__ == "__main__":
    nn = SpikingNN(1, 1)
    nn.connect(nn.sensorcells[0], nn.motorcells[0], distance=2)

    print("=== simple: sensor -> motor (distance=2) ===")
    for i in range(8):
        nn.reset_motors()
        nn.write([i % 2 + 1])
        nn.update(1)
        print(f"  in={i%2+1}  out={nn.read()}")

    print()
    print("=== feedback loop (like loop.png) ===")
    nn2 = SpikingNN(1, 1)
    c1 = nn2.add_cell(resistance=2, multiplier=1)
    nn2.connect(nn2.sensorcells[0], c1, distance=1)
    nn2.connect(c1, c1, distance=1)  # feedback loop
    nn2.connect(c1, nn2.motorcells[0], distance=1)

    for i in range(10):
        nn2.reset_motors()
        nn2.write([1])
        nn2.update(1)
        print(f"  step={i}  out={nn2.read()}")


"""
параметры клетки:
  сопротивление (resistance) - порог активации
  множитель сигнала (multiplier)

параметры аксона:
  длина канала (distance)

параметры сигнала:
  сила сигнала (value) = скорость движения
  пройденное расстояние (distance_travelled)

todo:
  время хранения сигнала в клетке
  ощущения / напряжение / удовлетворение
"""
