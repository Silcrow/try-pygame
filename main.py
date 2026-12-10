import asyncio
import os
import sys
import warnings

# Must be registered BEFORE importing pygame so the deprecation warning is actually suppressed
warnings.filterwarnings(
    "ignore",
    message="pkg_resources is deprecated as an API.",
    category=UserWarning,
)

import pygame  # noqa: E402
from game_objects import Hazard, Pellet, Player, Wall  # noqa: E402
from settings import BLACK, FONT_SIZE, FPS, HEIGHT, SCREEN_DIMENSIONS, WIDTH  # noqa: E402

IS_WEB = sys.platform == "emscripten"
IS_ANDROID = "ANDROID_ARGUMENT" in os.environ


def draw_status_bar(screen, font, player_score, player_health):
    # Render score and health
    score_surface = font.render(f"Score: {player_score}", True, "gray")
    health_surface = font.render(f"HP: {player_health}", True, "crimson")

    spacing = 24
    total_width = score_surface.get_width() + health_surface.get_width() + spacing

    # Center the status bar horizontally
    score_x = (WIDTH - total_width) // 2
    health_x = score_x + score_surface.get_width() + spacing

    screen.blit(score_surface, (score_x, 10))
    screen.blit(health_surface, (health_x, 10))


def draw_game_over(screen, font, player_score):
    title_surface = font.render("GAME OVER", True, "crimson")
    score_surface = font.render(f"Final Score: {player_score}", True, "white")
    hint_surface = font.render("Press R / Space or Tap to Restart", True, "gray")

    screen.blit(title_surface, ((WIDTH - title_surface.get_width()) // 2, HEIGHT // 2 - 60))
    screen.blit(score_surface, ((WIDTH - score_surface.get_width()) // 2, HEIGHT // 2 - 10))
    screen.blit(hint_surface, ((WIDTH - hint_surface.get_width()) // 2, HEIGHT // 2 + 40))


def compute_step_toward(current, target, max_step):
    delta = target - current
    if abs(delta) <= max_step:
        return delta
    return max_step if delta > 0 else -max_step


def reset_game(player, pellets, walls, hazards):
    player.reset()
    for hazard in hazards:
        hazard.has_damaged = False
    for pellet in pellets:
        pellet.spawn(walls, hazards)


async def main():
    pygame.init()
    display_flags = pygame.SCALED if IS_ANDROID else 0
    screen = pygame.display.set_mode(SCREEN_DIMENSIONS, display_flags)
    pygame.display.set_caption("Try Pygame")
    clock = pygame.time.Clock()
    # pygame.font.Font(None, ...) uses the bundled default font (works on Desktop, Android, and Pygbag)
    font = pygame.font.Font(None, FONT_SIZE)

    # Game objects
    walls = [Wall(300, 200, 100, 20), Wall(500, 400, 100, 20)]
    hazards = [Hazard(300, 300, 30, 5)]
    pellet_size = 10
    pellets = [Pellet(0, 0, pellet_size) for _ in range(5)]
    player = Player()
    reset_game(player, pellets, walls, hazards)

    active_finger_id = None
    touch_target = None
    mouse_held = False
    mouse_target = None
    running = True

    while running:
        game_over = player.health <= 0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif game_over:
                if (
                    event.type == pygame.KEYDOWN
                    and event.key in (pygame.K_r, pygame.K_SPACE, pygame.K_RETURN)
                ) or event.type in (pygame.FINGERDOWN, pygame.MOUSEBUTTONDOWN):
                    reset_game(player, pellets, walls, hazards)
                    active_finger_id = None
                    touch_target = None
                    mouse_held = False
                    mouse_target = None
            elif event.type == pygame.FINGERDOWN:
                active_finger_id = event.finger_id
                touch_target = (event.x * WIDTH, event.y * HEIGHT)
            elif event.type == pygame.FINGERMOTION:
                if active_finger_id is None or event.finger_id == active_finger_id:
                    active_finger_id = event.finger_id
                    touch_target = (event.x * WIDTH, event.y * HEIGHT)
            elif event.type == pygame.FINGERUP:
                if event.finger_id == active_finger_id:
                    active_finger_id = None
                    touch_target = None
            elif event.type == pygame.MOUSEBUTTONDOWN and not getattr(event, "touch", False):
                if event.button == 1:
                    mouse_held = True
                    mouse_target = event.pos
            elif event.type == pygame.MOUSEMOTION and mouse_held and not getattr(event, "touch", False):
                mouse_target = event.pos
            elif event.type == pygame.MOUSEBUTTONUP and not getattr(event, "touch", False):
                if event.button == 1:
                    mouse_held = False
                    mouse_target = None

        if not game_over:
            # 1. Player Movement (Keyboard takes priority, then Touch, then Mouse)
            keys_pressed = pygame.key.get_pressed()
            dx, dy = 0, 0
            if keys_pressed[pygame.K_UP] or keys_pressed[pygame.K_w]:
                dy -= player.y_speed
            if keys_pressed[pygame.K_DOWN] or keys_pressed[pygame.K_s]:
                dy += player.y_speed
            if keys_pressed[pygame.K_LEFT] or keys_pressed[pygame.K_a]:
                dx -= player.x_speed
            if keys_pressed[pygame.K_RIGHT] or keys_pressed[pygame.K_d]:
                dx += player.x_speed

            if dx == 0 and dy == 0:
                pointer_target = touch_target if touch_target is not None else (mouse_target if mouse_held else None)
                if pointer_target is not None:
                    dx = compute_step_toward(player.x, pointer_target[0], player.x_speed)
                    dy = compute_step_toward(player.y, pointer_target[1], player.y_speed)

            if dx != 0 or dy != 0:
                player.move(dx, dy, walls)

            # 2. Hazard & Pellet Collisions
            for hazard in hazards:
                hazard.check_hazard_effect(player)

            player_rect = player.get_rect()
            for pellet in pellets:
                if player_rect.colliderect(pellet.rect):
                    player.player_score += 1
                    pellet.spawn(walls, hazards)

        # 3. Clear the screen & Render
        screen.fill(BLACK)
        player.draw(screen)
        for wall in walls:
            wall.draw(screen)
        for pellet in pellets:
            pellet.draw(screen)
        for hazard in hazards:
            hazard.draw(screen)

        draw_status_bar(screen, font, player.player_score, player.health)
        if player.health <= 0:
            draw_game_over(screen, font, player.player_score)

        pygame.display.update()
        clock.tick(FPS)
        # Yield to the browser event loop (required by Pygbag / WebAssembly)
        await asyncio.sleep(0)

    pygame.quit()
    if not IS_WEB:
        sys.exit(0)


if __name__ == "__main__":
    asyncio.run(main())
