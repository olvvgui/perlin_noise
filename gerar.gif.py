import math
from PIL import Image, ImageDraw
import perlin_noise as per
from vector import Vector

WIDTH, HEIGHT = 720, 540
GRID_DIM = 12
MESH_SIZE = 75
FRAMES = 60

vectors = per.generate_vectors(GRID_DIM, GRID_DIM)


def fbm_noise(x: float, y: float, octaves: int = 4) -> float:
    total = 0.0
    frequency = 1.0
    amplitude = 1.0
    max_val = 0.0

    for _ in range(octaves):
        pt = Vector(x * frequency, y * frequency)
        total += per.evaluate_noise(pt, vectors, GRID_DIM, GRID_DIM) * amplitude
        max_val += amplitude
        amplitude *= 0.5
        frequency *= 2.0

    return total / max_val


def build_heightmap() -> list[list[float]]:
    heights = []
    half = MESH_SIZE / 2
    for row in range(MESH_SIZE):
        line = []
        for col in range(MESH_SIZE):
            nx = col * 0.065
            ny = row * 0.065
            n = fbm_noise(nx, ny, octaves=4)

            dist = math.hypot((col - half) / half, (row - half) / half)
            mask = max(0.0, 1.0 - dist * 0.85)

            altitude = max(0.0, (n + 0.45) * 190 * mask)
            line.append(altitude)
        heights.append(line)
    return heights


def altitude_color(z: float, is_contour: bool) -> tuple[int, int, int]:
    if is_contour:
        return (255, 255, 255)
    if z < 8:
        return (25, 75, 130)      # água / base
    if z < 45:
        return (46, 139, 87)      # vegetação
    if z < 95:
        return (120, 112, 102)    # rocha
    return (240, 245, 255)        # pico nevado


def project_3d(x: float, y: float, z: float, angle: float) -> tuple[float, float]:
    
    rx = x * math.cos(angle) - y * math.sin(angle)
    ry = x * math.sin(angle) + y * math.cos(angle)

    
    screen_x = WIDTH / 2 + (rx - ry) * 4.2
    screen_y = HEIGHT / 2 + (rx + ry) * 2.1 - z + 40
    return screen_x, screen_y


def render_frames(heightmap: list[list[float]]) -> list[Image.Image]:
    frames = []
    half = MESH_SIZE / 2

    for f in range(FRAMES):
        img = Image.new("RGB", (WIDTH, HEIGHT), (13, 17, 23))
        draw = ImageDraw.Draw(img)

       
        phase = (f / FRAMES) * 2 * math.pi
        growth = (1 - math.cos(phase)) / 2
        rotation = -0.35 + 0.25 * math.sin(phase)

        
        for row in range(MESH_SIZE):
            points = []
            for col in range(MESH_SIZE):
                z = heightmap[row][col] * growth
                px, py = project_3d(col - half, row - half, z, rotation)
                points.append((px, py, z))

            for col in range(MESH_SIZE - 1):
                x1, y1, z1 = points[col]
                x2, y2, z2 = points[col + 1]
                avg_z = (z1 + z2) / 2

                
                contour = (int(z1) // 25) != (int(z2) // 25) and avg_z > 8
                color = altitude_color(avg_z, contour)
                draw.line([(x1, y1), (x2, y2)], fill=color, width=2 if contour else 1)

        frames.append(img)

    return frames


if __name__ == "__main__":
    heightmap = build_heightmap()
    frames = render_frames(heightmap)
    frames[0].save(
        "topologia.gif",
        save_all=True,
        append_images=frames[1:],
        duration=50,
        loop=0,
    )
    print("GIF salvo como topologia.gif")