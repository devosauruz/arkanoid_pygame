import pygame
import settings as cfg
from screens.game_screen import run as game_screen


def main():
    pygame.init()
    screen = pygame.display.set_mode((cfg.WIDTH, cfg.HEIGHT))
    pygame.display.set_caption("Arkanoid")
    clock = pygame.time.Clock()

    title_font = pygame.font.Font(None, 70)
    game_font = pygame.font.Font(None, 40)

    current_level = 1
    max_level = 3
    game_state = 'title_screen'

    running = True
    while running:
        screen.fill(cfg.BLACK)

        if game_state == 'title_screen':
            title_surf = title_font.render("ARKANOID", True, cfg.WHITE)
            title_rect = title_surf.get_rect(center=(cfg.WIDTH // 2, cfg.HEIGHT // 2 - 50))
            screen.blit(title_surf, title_rect)

            start_surf = game_font.render("Press SPACE to Start", True, cfg.WHITE)
            start_rect = start_surf.get_rect(center=(cfg.WIDTH // 2, cfg.HEIGHT // 2 + 20))
            screen.blit(start_surf, start_rect)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    current_level = 1
                    game_state = 'playing'

        elif game_state == 'playing':
            result = game_screen(screen, clock, current_level)
            if result == 'next_level':
                current_level += 1
                if current_level > max_level:
                    game_state = 'you_win'
                else:
                    game_state = 'playing'
            elif result == 'game_over':
                game_state = 'game_over'
            elif result == 'quit':
                running = False

        elif game_state in ('game_over', 'you_win'):
            msg = "GAME OVER" if game_state == 'game_over' else "YOU WIN!"
            msg_surf = title_font.render(msg, True, cfg.WHITE)
            msg_rect = msg_surf.get_rect(center=(cfg.WIDTH // 2, cfg.HEIGHT // 2 - 20))
            screen.blit(msg_surf, msg_rect)

            restart_surf = game_font.render("Press SPACE for Title Screen", True, cfg.WHITE)
            restart_rect = restart_surf.get_rect(center=(cfg.WIDTH // 2, cfg.HEIGHT // 2 + 30))
            screen.blit(restart_surf, restart_rect)

            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                if event.type == pygame.KEYDOWN and event.key == pygame.K_SPACE:
                    game_state = 'title_screen'

        pygame.display.flip()
        clock.tick(cfg.FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
