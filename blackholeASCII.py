#!/usr/bin/env python3
import curses
import math
import time

def draw_slider(stdscr, y, label, value, min_val, max_val, width=20):
    stdscr.addstr(y, 2, f"{label:<12}")
    pos = int((value - min_val) / (max_val - min_val) * width)
    bar = "[" + "#" * pos + "-" * (width - pos) + "]"
    stdscr.addstr(y, 16, f"{bar} {value:.3f}")

def draw_blackhole(stdscr, x, y, radius, color):
    """Draws a filled circular 3x3-ish black hole with ASCII density."""
    chars = ['@', 'O', 'o']
    for dy in range(-radius, radius + 1):
        for dx in range(-radius, radius + 1):
            dist = math.sqrt(dx**2 + dy**2)
            if dist <= radius:
                ch = chars[min(int(dist / radius * (len(chars)-1)), len(chars)-1)]
                try:
                    stdscr.addch(y + dy, x + dx, ch, curses.color_pair(color))
                except curses.error:
                    pass

def main(stdscr):
    curses.curs_set(0)
    stdscr.nodelay(True)
    curses.start_color()
    curses.init_pair(1, curses.COLOR_YELLOW, curses.COLOR_BLACK)
    curses.init_pair(2, curses.COLOR_CYAN, curses.COLOR_BLACK)
    curses.init_pair(3, curses.COLOR_WHITE, curses.COLOR_BLACK)
    curses.init_pair(4, curses.COLOR_BLACK, curses.COLOR_BLACK)

    t = 0
    frame_delay = 0.0002

    orbit_radius = 13
    wave_freq = 0.26
    wave_speed = 2.25

    min_orbit, max_orbit = 5, 40
    min_freq, max_freq = 0.05, 1.5
    min_speed, max_speed = 0.5, 5.0

    while True:
        stdscr.erase()
        max_y, max_x = stdscr.getmaxyx()
        center_y, center_x = max_y // 2, max_x // 2

        # orbital positions
        x1 = center_x + int(orbit_radius * math.cos(t))
        y1 = center_y + int(orbit_radius * math.sin(t))
        x2 = center_x + int(orbit_radius * math.cos(t + math.pi))
        y2 = center_y + int(orbit_radius * math.sin(t + math.pi))

        # gravitational lensing parameters
        G_strength = 1.8  # curvature intensity
        lens_radius = 6   # how far curvature extends

        # draw field
        for y in range(max_y - 5):
            for x in range(max_x):
                x_scale = max_x / max_y
                dx1, dx2 = (x - x1) / x_scale, (x - x2) / x_scale
                dy1, dy2 = (y - y1) / x_scale, (y - y2) / x_scale
                r1 = math.hypot(dx1, dy1)
                r2 = math.hypot(dx2, dy2)

                # gravitational lensing distortion (spacetime curvature)
                def lens_distortion(r, lens_r, G):
                    if r < lens_r:
                        # warp the distance non-linearly
                        return r / (1 + G * (1 - r / lens_r)**2)
                    return r

                r1_lensed = lens_distortion(r1, lens_radius, G_strength)
                r2_lensed = lens_distortion(r2, lens_radius, G_strength)

                theta1 = math.atan2(dy1, dx1)
                theta2 = math.atan2(dy2, dx2)

                wave1 = math.sin(wave_freq * r1_lensed - wave_speed * t + theta1)
                wave2 = math.sin(wave_freq * r2_lensed - wave_speed * t + theta2)
                field = wave1 + wave2
                amp = abs(field) * 0.5
                if amp > 1: amp = 1

                if amp < 0.04:
                    char, color = '.', 2
                elif amp < 0.1:
                    char, color = '-', 1
                elif amp < 0.3:
                    char, color = '=', 3
                elif amp < 0.5:
                    char, color = '#', 4
                else:
                    continue

                try:
                    stdscr.addch(y, x, char, curses.color_pair(color))
                except curses.error:
                    pass

        # draw black holes (3x3 each)
        draw_blackhole(stdscr, x1, y1, 2, 3)
        draw_blackhole(stdscr, x2, y2, 2, 3)
        stdscr.addch(center_y, center_x, '.', curses.color_pair(2))

        # GUI panel
        gui_y = max_y - 4
        stdscr.addstr(gui_y - 1, 2,
            "Controls: ←/→ wave_speed | ↑/↓ wave_freq | [/] orbit_radius | q to quit",
            curses.color_pair(3))
        draw_slider(stdscr, gui_y, "Wave Speed", wave_speed, min_speed, max_speed)
        draw_slider(stdscr, gui_y + 1, "Wave Freq", wave_freq, min_freq, max_freq)
        draw_slider(stdscr, gui_y + 2, "Orbit Radius", orbit_radius, min_orbit, max_orbit)

        stdscr.refresh()
        time.sleep(frame_delay)
        t += 0.02

        # keyboard control
        key = stdscr.getch()
        if key == ord('q'):
            break
        elif key == curses.KEY_UP:
            wave_freq = min(wave_freq + 0.02, max_freq)
        elif key == curses.KEY_DOWN:
            wave_freq = max(wave_freq - 0.02, min_freq)
        elif key == curses.KEY_RIGHT:
            wave_speed = min(wave_speed + 0.05, max_speed)
        elif key == curses.KEY_LEFT:
            wave_speed = max(wave_speed - 0.05, min_speed)
        elif key == ord('['):
            orbit_radius = max(orbit_radius - 1, min_orbit)
        elif key == ord(']'):
            orbit_radius = min(orbit_radius + 1, max_orbit)

curses.wrapper(main)
