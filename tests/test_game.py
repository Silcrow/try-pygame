import asyncio
import os
import unittest

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame  # noqa: E402
import main as game_main  # noqa: E402
from game_objects import Hazard, Pellet, Player, Wall  # noqa: E402
from settings import HEIGHT, STATUS_BAR_HEIGHT, WIDTH  # noqa: E402


class TestGameObjects(unittest.TestCase):
    def test_player_initial_state_and_reset(self):
        player = Player()
        self.assertEqual((player.x, player.y), (WIDTH // 2, HEIGHT // 2))
        self.assertEqual(player.health, 100)
        self.assertEqual(player.player_score, 0)

        player.x, player.y = 50, 60
        player.health = 25
        player.player_score = 7
        player.reset()
        self.assertEqual((player.x, player.y), (WIDTH // 2, HEIGHT // 2))
        self.assertEqual(player.health, 100)
        self.assertEqual(player.player_score, 0)

    def test_player_screen_bounds_clamping(self):
        player = Player()
        player.x, player.y = 0, 0
        player.move(-20, -20, [])
        self.assertEqual((player.x, player.y), (player.radius, player.radius))

        player.x, player.y = WIDTH, HEIGHT
        player.move(20, 20, [])
        self.assertEqual((player.x, player.y), (WIDTH - player.radius, HEIGHT - player.radius))

    def test_wall_collision_all_four_directions(self):
        wall = Wall(100, 100, 50, 50)
        player = Player()

        # Moving right into wall's left edge
        player.x, player.y = 89, 125
        player.move(3, 0, [wall])
        self.assertEqual(player.x, wall.rect.left - player.radius)

        # Moving left into wall's right edge
        player.x, player.y = 161, 125
        player.move(-3, 0, [wall])
        self.assertEqual(player.x, wall.rect.right + player.radius)

        # Moving down into wall's top edge
        player.x, player.y = 125, 89
        player.move(0, 3, [wall])
        self.assertEqual(player.y, wall.rect.top - player.radius)

        # Moving up into wall's bottom edge
        player.x, player.y = 125, 161
        player.move(0, -3, [wall])
        self.assertEqual(player.y, wall.rect.bottom + player.radius)

    def test_hazard_damage_debounce_and_zero_clamp(self):
        hazard = Hazard(200, 200, 30, 60)
        player = Player()
        player.x, player.y = 200, 200

        hazard.check_hazard_effect(player)
        self.assertEqual(player.health, 40)

        # Staying inside hazard should not deal repeated damage
        hazard.check_hazard_effect(player)
        self.assertEqual(player.health, 40)

        # Leaving and re-entering triggers damage again and clamps at 0
        player.x, player.y = 500, 500
        hazard.check_hazard_effect(player)
        player.x, player.y = 200, 200
        hazard.check_hazard_effect(player)
        self.assertEqual(player.health, 0)

    def test_pellet_spawn_avoids_walls_hazards_and_hud(self):
        walls = [Wall(300, 200, 100, 20), Wall(500, 400, 100, 20)]
        hazards = [Hazard(300, 300, 30, 5)]
        pellet = Pellet(0, 0, 10)

        for _ in range(200):
            pellet.spawn(walls, hazards)
            self.assertGreaterEqual(pellet.rect.top, STATUS_BAR_HEIGHT)
            self.assertFalse(pellet.check_collision(walls, hazards))


class TestMainLoop(unittest.TestCase):
    def test_compute_step_toward_deadzone(self):
        self.assertEqual(game_main.compute_step_toward(100, 102, 3), 2)
        self.assertEqual(game_main.compute_step_toward(100, 98, 3), -2)
        self.assertEqual(game_main.compute_step_toward(100, 200, 3), 3)
        self.assertEqual(game_main.compute_step_toward(100, 50, 3), -3)

    def test_async_main_handles_empty_events_touch_mouse_and_quit(self):
        frame_events = [
            [],  # Previously raised NameError: name 'event' is not defined
            [pygame.event.Event(pygame.FINGERDOWN, finger_id=1, x=0.8, y=0.5)],
            [pygame.event.Event(pygame.FINGERMOTION, finger_id=1, x=0.9, y=0.5)],
            [pygame.event.Event(pygame.FINGERUP, finger_id=1, x=0.9, y=0.5)],
            [pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(100, 100), touch=True)],
            [pygame.event.Event(pygame.MOUSEBUTTONDOWN, button=1, pos=(120, 120), touch=False)],
            [pygame.event.Event(pygame.MOUSEMOTION, pos=(150, 150), touch=False)],
            [pygame.event.Event(pygame.MOUSEBUTTONUP, button=1, pos=(150, 150), touch=False)],
            [pygame.event.Event(pygame.QUIT)],
        ]
        idx = 0
        orig_get = pygame.event.get

        def fake_get():
            nonlocal idx
            if idx < len(frame_events):
                events = frame_events[idx]
                idx += 1
                return events
            return [pygame.event.Event(pygame.QUIT)]

        pygame.event.get = fake_get
        try:
            with self.assertRaises(SystemExit) as ctx:
                asyncio.run(game_main.main())
            self.assertEqual(ctx.exception.code, 0)
        finally:
            pygame.event.get = orig_get

        self.assertEqual(idx, len(frame_events))


if __name__ == "__main__":
    unittest.main()
