import math
import pygame
import perlin_noise as per
from vector import Vector

WIDTH = int(640 * 1.5)
HEIGHT = int(640 * 1.5)
GRID_SIZE = 70 * 1.5
BLOCKS = 8


def draw_vector(
    screen: pygame.Surface,
    color: str | tuple[int, int, int],
    start: tuple[float, float],
    end: tuple[float, float],
    thickness: int = 2,
    arrow_size: int = 10,
) -> None:
    pygame.draw.line(screen, color, start, end, thickness)

    angle = math.atan2(end[1] - start[1], end[0] - start[0])

    left = (
        end[0] - arrow_size * math.cos(angle - math.pi / 6),
        end[1] - arrow_size * math.sin(angle - math.pi / 6),
    )

    right = (
        end[0] - arrow_size * math.cos(angle + math.pi / 6),
        end[1] - arrow_size * math.sin(angle + math.pi / 6),
    )

    pygame.draw.polygon(screen, color, [end, left, right])


def display_grid(screen: pygame.Surface, vectors: list[Vector]) -> None:
    margin_x = (WIDTH - BLOCKS * GRID_SIZE) / 2
    margin_y = (HEIGHT - BLOCKS * GRID_SIZE) / 2
    grid_dim = BLOCKS + 1

    for row in range(grid_dim):
        y = margin_y + row * GRID_SIZE
        pygame.draw.line(
            screen, (200, 200, 200), (margin_x, y), (margin_x + BLOCKS * GRID_SIZE, y), 1
        )

    for col in range(grid_dim):
        x = margin_x + col * GRID_SIZE
        pygame.draw.line(
            screen, (200, 200, 200), (x, margin_y), (x, margin_y + BLOCKS * GRID_SIZE), 1
        )

    scale = 30
    font = pygame.font.SysFont(None, 18)

    for row in range(grid_dim):
        for col in range(grid_dim):
            x = margin_x + col * GRID_SIZE
            y = margin_y + row * GRID_SIZE

            vec = per.fetch_gradient(row, col, vectors, grid_dim, grid_dim)
            end = (x + vec.x * scale, y + vec.y * scale)

            draw_vector(screen, "red", (x, y), end)
            pygame.draw.circle(screen, "purple", (int(x), int(y)), 5)

            label = font.render(f"({col}, {row})", True, (50, 50, 50))
            screen.blit(label, (x + 7, y + 7))


def create_noise_surface(vectors: list[Vector]) -> pygame.Surface:
    grid_px = int(BLOCKS * GRID_SIZE)
    grid_dim = BLOCKS + 1
    surface = pygame.Surface((grid_px, grid_px))
    px_array = pygame.PixelArray(surface)

    for py in range(grid_px):
        for px in range(grid_px):
            point = Vector(px / GRID_SIZE, py / GRID_SIZE)
            val = per.evaluate_noise(point, vectors, grid_dim, grid_dim)

            brightness = int((val + 0.7) / 1.4 * 255)
            brightness = max(0, min(255, brightness))

            px_array[px, py] = (brightness, brightness, brightness)

    del px_array
    return surface


def main() -> None:
    pygame.init()
    screen = pygame.display.set_mode((WIDTH, HEIGHT))
    clock = pygame.time.Clock()
    running = True

    grid_dim = BLOCKS + 1
    vectors = per.generate_vectors(grid_dim, grid_dim)
    noise_surface = create_noise_surface(vectors)

    margin_x = (WIDTH - BLOCKS * GRID_SIZE) / 2
    margin_y = (HEIGHT - BLOCKS * GRID_SIZE) / 2

    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

        screen.fill((255, 255, 255))
        screen.blit(noise_surface, (margin_x, margin_y))
        display_grid(screen, vectors)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()


if __name__ == "__main__":
    main()