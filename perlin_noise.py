import math
import random
from vector import Vector


def get_gradient_vector() -> Vector:
    angle = random.uniform(0, 2 * math.pi)
    return Vector(x=math.cos(angle), y=math.sin(angle))


def generate_vectors(width: int, height: int) -> list[Vector]:
    return [get_gradient_vector() for _ in range(width * height)]


def fade(t: float) -> float:
    return 6 * (t ** 5) - 15 * (t ** 4) + 10 * (t ** 3)


def lerp(a: float, b: float, t: float) -> float:
    return a + t * (b - a)


def fetch_gradient(row: int, col: int, grid: list[Vector], width: int, height: int) -> Vector:
    idx = (row % height) * width + (col % width)
    return grid[idx]


def fetch_grid_gradients(
    point: Vector, grid: list[Vector], width: int, height: int
) -> tuple[list[Vector], list[Vector]]:
    col0 = math.floor(point.x)
    row0 = math.floor(point.y)
    col1 = col0 + 1
    row1 = row0 + 1

    corners = [
        Vector(col0, row0),
        Vector(col1, row0),
        Vector(col0, row1),
        Vector(col1, row1),
    ]

    gradients = [
        fetch_gradient(row0, col0, grid, width, height),
        fetch_gradient(row0, col1, grid, width, height),
        fetch_gradient(row1, col0, grid, width, height),
        fetch_gradient(row1, col1, grid, width, height),
    ]

    return corners, gradients


def evaluate_noise(point: Vector, grid: list[Vector], width: int, height: int) -> float:
    corners, gradients = fetch_grid_gradients(point, grid, width, height)

    dots = [
        grad.dot(point - corner)
        for grad, corner in zip(gradients, corners)
    ]

    u = fade(point.x - corners[0].x)
    v = fade(point.y - corners[0].y)

    top = lerp(dots[0], dots[1], u)
    bottom = lerp(dots[2], dots[3], u)

    return lerp(top, bottom, v)