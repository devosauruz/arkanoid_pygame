import pygame
import settings as cfg
from game.entities import Paddle, Ball, Brick, PowerUp, Laser
from game.level import load_level


def _load_sounds():
    try:
        hit_sound = pygame.mixer.Sound(str(cfg.ASSETS_DIR / "hit.mp3"))
        bonus_sound = pygame.mixer.Sound(str(cfg.ASSETS_DIR / "bonus.mp3"))
        laser_sound = pygame.mixer.Sound(str(cfg.ASSETS_DIR / "laser.mp3"))
        return hit_sound, bonus_sound, laser_sound
    except pygame.error:
        class DummySound:
            def play(self): pass
        return DummySound(), DummySound(), DummySound()


def _start_music():
    try:
        pygame.mixer.music.load(str(cfg.ASSETS_DIR / "music.mp3"))
        pygame.mixer.music.set_volume(0.4)
        pygame.mixer.music.play(-1)
    except pygame.error:
        pass


def _bounce_off_rect(ball: Ball, rect: pygame.Rect):
    overlap_left = ball.rect.right - rect.left
    overlap_right = rect.right - ball.rect.left
    overlap_top = ball.rect.bottom - rect.top
    overlap_bottom = rect.bottom - ball.rect.top

    min_overlap = min(overlap_bottom, overlap_left, overlap_right, overlap_top)

    if min_overlap == overlap_top and ball.vy > 0:
        ball.rect.bottom = rect.top
        ball.vy *= -1
    elif min_overlap == overlap_bottom and ball.vy < 0:
        ball.rect.top = rect.bottom
        ball.vy *= -1
    elif min_overlap == overlap_left and ball.vx > 0:
        ball.rect.right = rect.left
        ball.vx *= -1
    elif min_overlap == overlap_right and ball.vx < 0:
        ball.rect.left = rect.right
        ball.vx *= -1


def _handle_ball_vs_bricks(ball: Ball, bricks: list, power_ups: list, hit_sound) -> int:
    scored = 0
    ball_rect = ball.rect
    hit_index = ball_rect.collidelist([b.rect for b in bricks])
    if hit_index == -1:
        return 0
    brick = bricks[hit_index]
    _bounce_off_rect(ball, brick.rect)
    ball.fx = float(ball.rect.x)
    ball.fy = float(ball.rect.y)
    if brick.hp == -1:
        return 0
    hit_sound.play()
    bonus_type = brick.hit()
    if brick.hp <= 0:
        bricks.remove(brick)
        scored += 10
        if bonus_type:
            power_ups.append(PowerUp(brick.rect.centerx, brick.rect.centery, bonus_type))
    return scored


def _handle_ball_vs_paddle(ball: Ball, paddle: Paddle) -> None:
    _bounce_off_rect(ball, paddle.rect)
    offset = (ball.rect.centerx - paddle.rect.centerx) / (paddle.rect.width / 2)
    max_vx = cfg.MAX_BALL_SPEED_X
    ball.vx = max(-max_vx, min(max_vx, offset * max_vx))
    ball.fx = float(ball.rect.x)
    ball.fy = float(ball.rect.y)


def apply_bonus(paddle: Paddle, ball: Ball, power_up: PowerUp, lives: int) -> int:
    """
    Applies the power-up effect.
    Returns updated lives count.
    """
    if power_up.type == 'extend':
        paddle.activate_power_up('extend')
    elif power_up.type == 'shrink':
        paddle.activate_power_up('shrink')
    elif power_up.type == 'laser':
        paddle.activate_power_up('laser')
    elif power_up.type == 'speed_up':
        ball.activate_power_up('speed_up')
    elif power_up.type == 'speed_down':
        ball.activate_power_up('speed_down')
    elif power_up.type == 'extra_life':
        lives += 1
    return lives


def run(screen: pygame.Surface, clock: pygame.time.Clock, level: int) -> str:
    """
    Runs the game screen for a given level.
    Returns: 'next_level', 'game_over', or 'quit'.
    """
    hit_sound, bonus_sound, laser_sound = _load_sounds()
    _start_music()

    paddle = Paddle()
    bricks, rows, cols = load_level(level)
    ball = Ball(cfg.WIDTH // 2, cfg.HEIGHT - 60)

    power_ups = []
    lasers = []
    score = 0
    lives = 3
    game_font = pygame.font.Font(None, 36)
    message_font = pygame.font.Font(None, 28)
    display_message = ""
    message_timer = 0

    # Background gradient
    bg_surface = pygame.Surface((cfg.WIDTH, cfg.HEIGHT))
    for y in range(cfg.HEIGHT):
        r = int(10 + (y / cfg.HEIGHT) * 20)
        g = int(5 + (y / cfg.HEIGHT) * 15)
        b = int(30 + (y / cfg.HEIGHT) * 40)
        pygame.draw.line(bg_surface, (r, g, b), (0, y), (cfg.WIDTH, y))

    running = True
    while running:
        screen.blit(bg_surface, (0, 0))

        # --- Events ---
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.mixer.music.stop()
                return 'quit'
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_f and paddle.has_laser:
                    lasers.append(Laser(paddle.rect.centerx - 15, paddle.rect.top))
                    lasers.append(Laser(paddle.rect.centerx + 15, paddle.rect.top))
                    laser_sound.play()

        # --- Update ---
        keys = pygame.key.get_pressed()
        paddle.move(keys)

        ball.update()

        # Ball vs Bricks
        scored = _handle_ball_vs_bricks(ball, bricks, power_ups, hit_sound)
        score += scored

        # Ball vs Paddle
        if ball.rect.colliderect(paddle.rect) and ball.vy > 0:
            _handle_ball_vs_paddle(ball, paddle)
            hit_sound.play()

        # Ball lost (fell below screen)
        if ball.rect.top > cfg.HEIGHT:
            lives -= 1
            if lives <= 0:
                pygame.mixer.music.stop()
                return 'game_over'
            ball.reset(cfg.WIDTH // 2, cfg.HEIGHT - 60)
            paddle.reset()

        # Power-ups update
        for power_up in power_ups[:]:
            power_up.update()
            if power_up.rect.top > cfg.HEIGHT:
                power_ups.remove(power_up)
            elif paddle.rect.colliderect(power_up.rect):
                display_message = PowerUp.PROPERTIES[power_up.type]['message']
                message_timer = 120
                lives = apply_bonus(paddle, ball, power_up, lives)
                bonus_sound.play()
                power_ups.remove(power_up)

        # Lasers update
        for laser in lasers[:]:
            laser.update()
            if laser.rect.bottom < 0:
                lasers.remove(laser)
            else:
                for brick in bricks[:]:
                    if brick.hp == -1:
                        continue
                    if laser.rect.colliderect(brick.rect):
                        if brick.hp > 0:
                            brick.hp = 0
                        bricks.remove(brick)
                        lasers.remove(laser)
                        score += 10
                        hit_sound.play()
                        break

        # Win condition: all destructible bricks gone
        destructible = [b for b in bricks if b.hp > 0]
        if not destructible:
            pygame.mixer.music.stop()
            return 'next_level'

        # --- Draw ---
        for brick in bricks:
            brick.draw(screen)
        paddle.draw(screen)
        ball.draw(screen)
        for power_up in power_ups:
            power_up.draw(screen)
        for laser in lasers:
            laser.draw(screen)

        # HUD
        score_text = game_font.render(f"Score: {score}", True, cfg.WHITE)
        screen.blit(score_text, (10, 10))
        lives_text = game_font.render(f"Lives: {lives}", True, cfg.WHITE)
        screen.blit(lives_text, (cfg.WIDTH - lives_text.get_width() - 10, 10))
        level_text = game_font.render(f"Level: {level}", True, cfg.WHITE)
        screen.blit(level_text, (cfg.WIDTH // 2 - level_text.get_width() // 2, 10))

        # Power-up message
        if message_timer > 0:
            message_timer -= 1
            msg_surf = message_font.render(display_message, True, cfg.YELLOW)
            msg_rect = msg_surf.get_rect(center=(cfg.WIDTH // 2, cfg.HEIGHT - 40))
            screen.blit(msg_surf, msg_rect)

        pygame.display.flip()
        clock.tick(cfg.FPS)

    pygame.mixer.music.stop()
    return 'quit'
