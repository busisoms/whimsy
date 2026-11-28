import curses
import random
import time
#

RACE_SECONDS = 300

GASLIGHTING = [
    "Are you even pressing the accelerator?",
    "My grandma codes faster than you drive.",
    "Careful, slight breeze ahead!",
    "You're almost there! (Lie)",
    "Did you forget to take the handbrake off?",
    "Skill issue maybe.",
    "The finish line is right there broski, just drive.",
]


def safe_addstr(win, y, x, text):
    """Write text, clipped to the window, so resizing never crashes the game."""
    height, width = win.getmaxyx()
    if y >= height or x >= width - 1:
        return
    try:
        win.addstr(y, x, text[: width - x - 1])
    except curses.error:
        pass


def main(stdscr):
    curses.curs_set(0)
    stdscr.timeout(50)

    distance = 0.0
    finish_line = 100.0
    speed = 0.0
    start_time = time.time()
    message = "Hold RIGHT ARROW or 'D' to accelerate"
    last_msg_time = start_time

    while True:
        elapsed = time.time() - start_time
        key = stdscr.getch()

        if key in (ord('q'), ord('Q')):
            break

        if elapsed >= RACE_SECONDS:
            stdscr.erase()
            safe_addstr(stdscr, 5, 5, "TIME'S UP! You drove 5 minutes and accomplished nothing.")
            safe_addstr(stdscr, 7, 5, "Press any key to accept defeat.")
            stdscr.refresh()
            curses.flushinp()   
            stdscr.timeout(-1)  
            stdscr.getch()
            break

        if key in (curses.KEY_RIGHT, ord('d'), ord('D')):
            speed = min(speed + 0.35, 3.0)
        else:
            speed = max(speed - 0.15, 0.0)
        distance += speed

        # The finish line always stays just out of reach: the car never passes 90%.
        finish_line = max(finish_line, distance / 0.9)

        if time.time() - last_msg_time > 3.5:
            message = random.choice(GASLIGHTING)
            last_msg_time = time.time()

        stdscr.erase()
        height, width = stdscr.getmaxyx()
        track_len = max(10, width - 8)

        # One character per cell; the pattern shifts with distance so the road scrolls.
        offset = int(distance)
        track = ['=' if (i + offset) % 2 else '-' for i in range(track_len)]
        car_pos = min(int((distance / finish_line) * track_len), track_len - 2)
        track[car_pos] = 'ō͡≡o˞'
        track[-1] = '|||'

        remaining = max(0, int(RACE_SECONDS - elapsed))
        safe_addstr(stdscr, 2, 4, f"TIME LEFT: {remaining // 60}:{remaining % 60:02d} | SPEED: {int(speed * 85)} km/h")
        safe_addstr(stdscr, 4, 4, f"Distance: {int(distance)}m / {int(finish_line)}m")
        safe_addstr(stdscr, 6, 4, "".join(track))
        safe_addstr(stdscr, 9, 4, f"Race Engineer: {message}")
        safe_addstr(stdscr, 12, 4, "[D / ->] Accelerate | [Q] Rage Quit")
        stdscr.refresh()


if __name__ == "__main__":
    curses.wrapper(main)