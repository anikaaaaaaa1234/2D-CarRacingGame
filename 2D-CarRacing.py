import random
import sys
from math import floor

from OpenGL.GL import *
from OpenGL.GLU import *
from OpenGL.GLUT import *

# ---------- Window & World Settings ----------
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600

road_margin = 100           # left & right margin of road
lane_count = 3
lane_line_width = 8
lane_line_length = 60
lane_line_gap = 40

# ---------- Car Settings ----------
car_width = 50
car_height = 90
car_speed_x = 12            # how fast car shifts left/right
car_speed_min = 5           # minimum speed to prevent going too low
car_y = 80                  # fixed vertical position

# ---------- Obstacle Settings ----------
obstacle_width = 50
obstacle_height = 90
obstacle_speed_start = 7    # initial speed
obstacle_speed_increment = 0.002  # difficulty increase per frame
spawn_interval_ms = 900     # how often to spawn obstacles

# ---------- Game State ----------
car_x = 0
obstacles = []              # list of dicts: {"x":..., "y":..., "speed":...}
lane_line_offset = 0
game_over = False
score = 0.0
obstacle_speed_current = obstacle_speed_start


def init():
    """OpenGL initial setup."""
    glClearColor(0.0, 0.0, 0.0, 1.0)  # background
    glMatrixMode(GL_PROJECTION)
    glLoadIdentity()
    gluOrtho2D(0, WINDOW_WIDTH, 0, WINDOW_HEIGHT)  # 2D coordinate system
    glMatrixMode(GL_MODELVIEW)
    glLoadIdentity()


# ---------- Drawing Helpers ----------

def draw_rect(x, y, w, h):
    """Draw a filled rectangle with bottom-left at (x, y)."""
    glBegin(GL_QUADS)
    glVertex2f(x, y)
    glVertex2f(x + w, y)
    glVertex2f(x + w, y + h)
    glVertex2f(x, y + h)
    glEnd()


def draw_text(x, y, text, font=GLUT_BITMAP_HELVETICA_18):
    """Draw bitmap text at given position."""
    glRasterPos2f(x, y)
    for ch in text:
        glutBitmapCharacter(font, ord(ch))


def draw_road():
    """Draw the main road background and lane lines."""
    # Road background (dark gray)
    glColor3f(0.2, 0.2, 0.2)
    draw_rect(road_margin, 0, WINDOW_WIDTH - 2 * road_margin, WINDOW_HEIGHT)

    # Side grass
    glColor3f(0.0, 0.4, 0.0)
    draw_rect(0, 0, road_margin, WINDOW_HEIGHT)
    draw_rect(WINDOW_WIDTH - road_margin, 0, road_margin, WINDOW_HEIGHT)

    # Lane divider lines (white dashed)
    lane_width = (WINDOW_WIDTH - 2 * road_margin) / lane_count
    glColor3f(1.0, 1.0, 1.0)

    for lane in range(1, lane_count):
        x_center = road_margin + lane * lane_width
        # draw segments along y
        y = -lane_line_offset
        while y < WINDOW_HEIGHT:
            draw_rect(x_center - lane_line_width / 2,
                      y,
                      lane_line_width,
                      lane_line_length)
            y += lane_line_length + lane_line_gap


def draw_car():
    """Draw player's car."""
    glColor3f(0.1, 0.6, 1.0)  # blue-ish
    draw_rect(car_x, car_y, car_width, car_height)

    # small "windshield" rectangle
    glColor3f(0.8, 0.9, 1.0)
    draw_rect(car_x + 10, car_y + car_height - 25, car_width - 20, 20)


def draw_obstacles():
    """Draw all obstacle cars."""
    glColor3f(1.0, 0.2, 0.2)  # red
    for obs in obstacles:
        draw_rect(obs["x"], obs["y"], obstacle_width, obstacle_height)


def draw_hud():
    """Score & instructions."""
    glColor3f(1.0, 1.0, 1.0)
    draw_text(10, WINDOW_HEIGHT - 30, f"Score: {int(score)}")
    draw_text(10, WINDOW_HEIGHT - 50, f"Speed: {car_speed_x}")

    if game_over:
        msg = "GAME OVER"
        sub = "Press 'R' to Restart"
        draw_text(WINDOW_WIDTH / 2 - 60, WINDOW_HEIGHT / 2 + 20, msg)
        draw_text(WINDOW_WIDTH / 2 - 90, WINDOW_HEIGHT / 2 - 10, sub)


def display():
    glClear(GL_COLOR_BUFFER_BIT)
    glLoadIdentity()

    draw_road()
    draw_car()
    draw_obstacles()
    draw_hud()

    glutSwapBuffers()


# ---------- Game Logic ----------

def reset_game():
    global obstacles, game_over, score, obstacle_speed_current, lane_line_offset, car_x, car_speed_x

    obstacles = []
    game_over = False
    score = 0.0
    obstacle_speed_current = obstacle_speed_start
    lane_line_offset = 0
    car_speed_x = 12  # Reset to initial speed

    # Start car in center lane
    lane_width = (WINDOW_WIDTH - 2 * road_margin) / lane_count
    center_lane_x = road_margin + lane_width * 0.5 - car_width / 2
    car_x = center_lane_x


def spawn_obstacle(value=None):
    """Create a new obstacle at a random lane."""
    global obstacles
    if not game_over:
        lane_width = (WINDOW_WIDTH - 2 * road_margin) / lane_count
        lane_index = random.randint(0, lane_count - 1)
        x = road_margin + lane_index * lane_width + (lane_width - obstacle_width) / 2
        y = WINDOW_HEIGHT + 10  # spawn just above the window

        obstacles.append({
            "x": x,
            "y": y,
            "speed": obstacle_speed_current
        })

    # schedule next spawn
    glutTimerFunc(spawn_interval_ms, spawn_obstacle, 0)


def aabb_collision(ax, ay, aw, ah, bx, by, bw, bh):
    """Axis-aligned bounding box collision check."""
    return not (ax + aw < bx or
                ax > bx + bw or
                ay + ah < by or
                ay > by + bh)


def update(value):
    """Timer update: move obstacles, update lines, check collisions, update score."""
    global obstacles, lane_line_offset, score, game_over, obstacle_speed_current

    if not game_over:
        # Scroll lane lines
        lane_line_offset += 10
        total_segment = lane_line_length + lane_line_gap
        if lane_line_offset >= total_segment:
            lane_line_offset -= total_segment

        # Move obstacles downward
        for obs in obstacles:
            obs["y"] -= obs["speed"]

        # Remove obstacles that went off screen
        obstacles = [obs for obs in obstacles if obs["y"] + obstacle_height > 0]

        # Collision detection
        for obs in obstacles:
            if aabb_collision(car_x, car_y, car_width, car_height,
                              obs["x"], obs["y"], obstacle_width, obstacle_height):
                game_over = True
                break

        # Increase score & difficulty over time
        if not game_over:
            score += 0.5
            obstacle_speed_current += obstacle_speed_increment

    glutPostRedisplay()
    glutTimerFunc(16, update, 0)  # ~60 FPS


# ---------- Input Handlers ----------

def special_keys(key, x, y):
    """Arrow key input for moving the car."""
    global car_x

    if game_over:
        return

    if key == GLUT_KEY_LEFT:
        car_x -= car_speed_x
    elif key == GLUT_KEY_RIGHT:
        car_x += car_speed_x

    # Keep car inside road
    road_left = road_margin
    road_right = WINDOW_WIDTH - road_margin - car_width

    if car_x < road_left:
        car_x = road_left
    if car_x > road_right:
        car_x = road_right

    glutPostRedisplay()


def keyboard(key, x, y):
    """Standard key input."""
    global game_over, car_speed_x

    if key == b'\x1b':  # ESC
        sys.exit(0)
    elif key in (b'r', b'R'):
        if game_over:
            reset_game()
    elif key == b'a' or key == b'A':  # Increase speed
        car_speed_x += 2
    elif key == b'd' or key == b'D':  # Decrease speed
        car_speed_x -= 2
        if car_speed_x < car_speed_min:
            car_speed_x = car_speed_min


# ---------- Main ----------

def main():
    glutInit(sys.argv)
    glutInitDisplayMode(GLUT_DOUBLE | GLUT_RGB)
    glutInitWindowSize(WINDOW_WIDTH, WINDOW_HEIGHT)
    glutInitWindowPosition(100, 100)
    glutCreateWindow(b"2D Racing Game")

    init()
    reset_game()

    glutDisplayFunc(display)
    glutSpecialFunc(special_keys)
    glutKeyboardFunc(keyboard)

    # game loop timers
    glutTimerFunc(0, update, 0)
    glutTimerFunc(spawn_interval_ms, spawn_obstacle, 0)

    glutMainLoop()


if __name__ == "__main__":
    main()
