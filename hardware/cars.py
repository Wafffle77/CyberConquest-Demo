# Most of this code courtesy @Goofables
import asyncio
import dataclasses
import datetime
import random
import neopixel
from adafruit_blinka.microcontroller.generic_micropython import Pin

from .demo_object import DemoObject

MIN_SPACE_BETWEEN_CARS = 10
CAR_SPAWN_CHANCE = 0.5
MIN_CAR_LENGTH = 0
MAX_CAR_LENGTH = 3
COLLISION_TIME = 30

class Obstacle:
    def blocked(self) -> bool:
        ...

@dataclasses.dataclass
class Car:
    """A single car. It starts with a white light, has `length` lights of `color` and ends with a red light."""

    color: tuple = (0, 0, 0)
    position: float = 0
    velocity: float = 0
    accel: float = 0
    length: int = 0
    cid: int = 0
    dead: bool = False
    dead_time: int = 0

    def set_next_obstacle(self, next_obstacle: int):
        """
        Change car's acceleration based on where it is from the next obstacle.
        @param next_obstacle: the closest obstacle
        """
        # set car to break if we are close to the next intersection
        if 0 < next_obstacle - self.position < 2:
            self.accel = -0.5 * 3 / (next_obstacle - self.position)
        else:
            # Car is not near next intersection
            if self.velocity < 0.5:
                # Car is slow, so accelerate quickly
                self.accel = random.random() * 0.1
            else:
                # Car is fast so accelerate quickly
                self.accel = 0.03

            # Slow car acceleration based on length of car
            self.accel *= 0.9**self.length

    def move_and_draw(self, pixels: neopixel.NeoPixel):
        """
        Changes the pixels of the body to move the car along the track.
        @param collide: has the car collided
        """
        if self.dead:
            self.dead_time += 1
        else:
            self.position += self.velocity
        # Update car velocity
        self.velocity = min(max(self.velocity + self.accel, 0), 1)

        pos = int(self.position)
        # Get the pixel colors for the car (white, color * length, red)
        body = [(255, 255, 255)] + [self.color] * int(self.length) + [(255, 0, 0)]
        for pixel in body:
            # Only set car pixel if it is within the pixels. Prevent out of bounds error
            if 0 <= pos < len(pixels):
                pixels[pos] = pixel if not self.dead else (255, 0, 0)
            pos -= 1
        return pos

    def kill(self):
        if not self.dead:
            self.length += 0.4
            self.position += 0.2
        self.dead = True


class Cars(DemoObject):
    """
    Controls the car system.
    Spawns random sized cars at random intervals to drive on the road.
    Interfaces with traffic lights to properly slow and stop the cars
    """

    async def _loop_handler(self) -> None:
        while True:
            for pos,o in self.obstacles.items():
                if any(i.blocked() for i in o):
                    self.add_stop_position(pos)
                else:
                    self.remove_stop_position(pos)
            # print("Car tick")

            self.tick()
            self.create_new_car_if_needed()
            await asyncio.sleep(0.05)

    def __init__(self, strip_pin: Pin, pixel_count: int, obstacles: dict[int,list[Obstacle]]):
        """
        Setup the car controller
        @param pixel_count: Number of pixels in the neopixel strip
        """
        self.pixels = neopixel.NeoPixel(
            strip_pin,
            n=pixel_count,
            bpp=3,  # Bits per pixel. Always 3 with neopixel strip
            pixel_order=neopixel.GRB,  # GRB color scheme
            auto_write=False,  # Do not auto sync writes. Use .show() # needed for performance
            brightness=0.1,
        )
        self.cars: list[Car] = []
        self.stop_positions: set[int] = set()
        self.total_spawned = 0
        self.obstacles = obstacles
        super().__init__()

    def add_stop_position(self, pos: int):
        self.stop_positions.add(pos)

    def remove_stop_position(self, pos: int):
        if pos in self.stop_positions:
            self.stop_positions.remove(pos)

    def create_new_car_if_needed(self):
        """Checks if a new car is needed then spawns it"""
        if (
            len(self.cars) == 0
            or self.cars[-1].position > MIN_SPACE_BETWEEN_CARS
            and random.random() < CAR_SPAWN_CHANCE
        ):
            self.spawn_new_car()

    def tick(self):
        """Tick the car simulation"""
        # Clear strip
        self.pixels.fill(0)
        # Next border that a car could run into
        next_obstacle = self.pixels.n * 2
        to_del = []
        for car in self.cars:
            for stop_pos in self.stop_positions:
                # If the car is after the intersection then ignore it
                if car.position >= stop_pos:
                    continue

                # Set the light as the next border if it is closer than the previous one
                if car.position < stop_pos < next_obstacle:
                    next_obstacle = stop_pos

            # change car's acceleration based on the next obstacle
            car.set_next_obstacle(next_obstacle)

            # Move the car
            # Update next border to be this car so the next car knows that is farthest forward point it can be
            pos = car.move_and_draw(self.pixels)
            next_obstacle = pos

            # Set car to be deleted if the end of it is off the strip of pixels
            if pos > self.pixels.n:
                to_del.append(car)

            if car.dead_time > COLLISION_TIME:
                to_del.append(car)

        # Delete all cars pending deletion
        for c in to_del:
            self.cars.remove(c)

        # Write the changes to the matrix
        try:
            self.pixels.show()
        except Exception as e:
            print(f"Error writing to cars: {e}")

    def spawn_new_car(self, pos: int = 0) -> None:
        """
        Spawn a new random colored car at the given position
        @param pos: Position to start the car. Normally 0. *Not checked for collisions*
        """
        self.cars.append(
            Car(
                color=(random.randint(0, 255), random.randint(0, 255), random.randint(0, 255)),
                velocity=0.1,
                accel=0.01,
                length=random.randint(MIN_CAR_LENGTH, MAX_CAR_LENGTH),
                position=pos,
                cid=self.total_spawned,
            )
        )
        self.total_spawned += 1
        # if self.total_spawned % 10 == 0:
            # print(f"[{datetime.datetime.now()}] Cars spawned: {self.total_spawned}")

    def set_brightness(self, brightness: int):
        """Set brightness of the whole strip"""
        self.pixels.brightness = brightness / 100

