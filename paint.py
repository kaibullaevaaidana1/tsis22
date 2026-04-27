import pygame
import datetime
from tools import draw_shape, flood_fill

pygame.init()
pygame.font.init()

WIDTH, HEIGHT = 1200, 700
PANEL_W = 210
CANVAS_X = PANEL_W
FPS = 60

COLORS = {
    'black':   (0,   0,   0),
    'white':   (255, 255, 255),
    'red':     (255, 0,   0),
    'green':   (0,   200, 0),
    'blue':    (0,   0,   255),
    'cyan':    (0,   255, 255),
    'magenta': (255, 0,   255),
    'gray':    (128, 128, 128),
    'dgray':   (64,  64,  64),
    'brown':   (139, 69,  19),
    'navy':    (0,   0,   128),
    'pink':    (255, 182, 193),
    'yellow':  (255, 255, 0),
    'orange':  (255, 165, 0),
    'purple':  (128, 0,   128),
}

COLOR_ORDER = [
    'black', 'white', 'red', 'green', 'blue', 'yellow', 'orange', 'purple',
    'cyan', 'magenta', 'gray', 'dgray', 'brown', 'navy', 'pink',
]

TOOLS = [
    ('Pencil',      'pencil'),
    ('Line',        'line'),
    ('Rectangle',   'rect'),
    ('Circle',      'circle'),
    ('Square',      'square'),
    ('R.Triangle',  'right_tri'),
    ('Eq.Triangle', 'eq_tri'),
    ('Rhombus',     'rhombus'),
    ('Eraser',      'eraser'),
    ('Fill',        'fill'),
    ('Text',        'text'),
]

SIZES = [2, 5, 10]

BG_PANEL   = (45,  45,  45)
BG_BTN     = (60,  60,  60)
BG_SEL     = (220, 180, 40)
TEXT_COLOR = (230, 230, 230)
BORDER_COL = (90,  90,  90)

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Paint – TSIS 2")

canvas = pygame.Surface((WIDTH - CANVAS_X, HEIGHT))
canvas.fill((255, 255, 255))

font_btn  = pygame.font.SysFont('Arial', 15, bold=True)
font_lbl  = pygame.font.SysFont('Arial', 13)
font_text = pygame.font.SysFont('Arial', 22)


def draw_button(surf, rect, label, selected=False, color=None):
    bg = BG_SEL if selected else BG_BTN
    if color:
        pygame.draw.rect(surf, color, rect)
        pygame.draw.rect(surf, (200, 200, 200) if selected else BORDER_COL, rect, 2 if selected else 1)
    else:
        pygame.draw.rect(surf, bg, rect, border_radius=6)
        pygame.draw.rect(surf, BORDER_COL, rect, 1, border_radius=6)
        txt = font_btn.render(label, True, (0, 0, 0) if selected else TEXT_COLOR)
        surf.blit(txt, txt.get_rect(center=rect.center))


def build_layout():
    layout = {}
    y = 10
    # Tool buttons — 2 columns
    btn_w = 88
    btn_h = 32
    gap = 6
    x0 = 10
    for i, (label, tool) in enumerate(TOOLS):
        col = i % 2
        row = i // 2
        rect = pygame.Rect(x0 + col * (btn_w + gap), y + row * (btn_h + gap), btn_w, btn_h)
        layout[tool] = ('tool', rect, label)

    rows_used = (len(TOOLS) + 1) // 2
    y += rows_used * (btn_h + gap) + 10

    # Separator
    layout['sep1'] = ('sep', y)
    y += 12

    # Color palette — 3 cols
    c_size = 22
    c_gap  = 4
    cx0    = 12
    for i, cname in enumerate(COLOR_ORDER):
        col = i % 3
        row = i // 3
        rect = pygame.Rect(cx0 + col * (c_size + c_gap), y + row * (c_size + c_gap), c_size, c_size)
        layout[f'color_{cname}'] = ('color', rect, cname)

    color_rows = (len(COLOR_ORDER) + 2) // 3
    y += color_rows * (c_size + c_gap) + 10

    # Separator
    layout['sep2'] = ('sep', y)
    y += 12

    # Brush size buttons
    for i, sz in enumerate(SIZES):
        rect = pygame.Rect(10 + i * 64, y, 58, 30)
        layout[f'size_{sz}'] = ('size', rect, sz)

    return layout


def draw_panel(surf, layout, current_tool, current_color, current_size, current_color_rgb):
    pygame.draw.rect(surf, BG_PANEL, (0, 0, PANEL_W, HEIGHT))
    pygame.draw.line(surf, BORDER_COL, (PANEL_W - 1, 0), (PANEL_W - 1, HEIGHT), 2)

    for key, val in layout.items():
        if val[0] == 'tool':
            _, rect, label = val
            selected = (key == current_tool)
            draw_button(surf, rect, label, selected)

        elif val[0] == 'color':
            _, rect, cname = val
            color_rgb = COLORS[cname]
            pygame.draw.rect(surf, color_rgb, rect)
            if cname == current_color:
                pygame.draw.rect(surf, (255, 255, 255), rect, 3)
            else:
                pygame.draw.rect(surf, BORDER_COL, rect, 1)

        elif val[0] == 'size':
            _, rect, sz = val
            selected = (sz == current_size)
            draw_button(surf, rect, f'{sz}px', selected)

        elif val[0] == 'sep':
            y = val[1]
            pygame.draw.line(surf, BORDER_COL, (8, y), (PANEL_W - 8, y), 1)

    # Current color preview
    lbl = font_lbl.render('Color:', True, TEXT_COLOR)
    surf.blit(lbl, (10, HEIGHT - 50))
    pygame.draw.rect(surf, current_color_rgb, (70, HEIGHT - 54, 32, 26))
    pygame.draw.rect(surf, (200, 200, 200), (70, HEIGHT - 54, 32, 26), 1)

    # Brush size label
    lbl2 = font_lbl.render('Brush Size', True, TEXT_COLOR)


def main():
    clock = pygame.time.Clock()
    layout = build_layout()

    current_tool      = 'pencil'
    current_color     = 'black'
    current_color_rgb = COLORS[current_color]
    current_size      = 5

    drawing   = False
    last_pos  = None
    start_pos = None

    typing_mode = False
    text_input  = ""
    text_pos    = (0, 0)

    running = True
    while running:
        # Draw panel
        draw_panel(screen, layout, current_tool, current_color, current_size, current_color_rgb)

        # Draw canvas area
        screen.blit(canvas, (CANVAS_X, 0))
        pygame.draw.line(screen, (100, 100, 100), (CANVAS_X, 0), (CANVAS_X, HEIGHT), 2)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # ---- KEYBOARD ----
            if event.type == pygame.KEYDOWN:
                if typing_mode:
                    if event.key == pygame.K_RETURN:
                        txt_surf = font_text.render(text_input, True, current_color_rgb)
                        canvas.blit(txt_surf, (text_pos[0] - CANVAS_X, text_pos[1]))
                        typing_mode = False
                        text_input = ""
                    elif event.key == pygame.K_ESCAPE:
                        typing_mode = False
                        text_input = ""
                    elif event.key == pygame.K_BACKSPACE:
                        text_input = text_input[:-1]
                    else:
                        text_input += event.unicode
                    continue

                if event.key == pygame.K_s and (pygame.key.get_mods() & pygame.KMOD_CTRL):
                    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
                    fname = f"canvas_{ts}.png"
                    pygame.image.save(canvas, fname)
                    print(f"Saved: {fname}")

                size_keys = {pygame.K_1: 2, pygame.K_2: 5, pygame.K_3: 10}
                if event.key in size_keys:
                    current_size = size_keys[event.key]

                tool_keys = {
                    pygame.K_p: 'pencil', pygame.K_l: 'line',
                    pygame.K_r: 'rect',   pygame.K_c: 'circle',
                    pygame.K_q: 'square', pygame.K_t: 'text',
                    pygame.K_f: 'fill',   pygame.K_e: 'eraser',
                    pygame.K_7: 'right_tri', pygame.K_8: 'eq_tri',
                    pygame.K_9: 'rhombus',
                }
                if event.key in tool_keys:
                    current_tool = tool_keys[event.key]

            # ---- MOUSE DOWN ----
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                mx, my = event.pos

                # Click in panel?
                if mx < CANVAS_X:
                    for key, val in layout.items():
                        if val[0] == 'tool' and val[1].collidepoint(mx, my):
                            current_tool = key
                        elif val[0] == 'color' and val[1].collidepoint(mx, my):
                            current_color = val[2]
                            current_color_rgb = COLORS[current_color]
                        elif val[0] == 'size' and val[1].collidepoint(mx, my):
                            current_size = val[2]
                    continue

                # Click on canvas
                canvas_pos = (mx - CANVAS_X, my)
                if current_tool == 'text':
                    typing_mode = True
                    text_pos = event.pos
                    text_input = ""
                elif current_tool == 'fill':
                    flood_fill(canvas, canvas_pos, current_color_rgb)
                else:
                    drawing  = True
                    start_pos = canvas_pos
                    last_pos  = canvas_pos

            # ---- MOUSE UP ----
            if event.type == pygame.MOUSEBUTTONUP and event.button == 1 and drawing:
                drawing = False
                canvas_pos = (event.pos[0] - CANVAS_X, event.pos[1])
                if current_tool == 'line':
                    pygame.draw.line(canvas, current_color_rgb, start_pos, canvas_pos, current_size)
                elif current_tool in ['rect', 'circle', 'square', 'right_tri', 'eq_tri', 'rhombus']:
                    draw_shape(canvas, current_color_rgb, start_pos, canvas_pos, current_tool, current_size)

            # ---- MOUSE MOTION ----
            if event.type == pygame.MOUSEMOTION and drawing:
                canvas_pos = (event.pos[0] - CANVAS_X, event.pos[1])
                if current_tool == 'pencil':
                    pygame.draw.line(canvas, current_color_rgb, last_pos, canvas_pos, current_size)
                    last_pos = canvas_pos
                elif current_tool == 'eraser':
                    pygame.draw.line(canvas, (255, 255, 255), last_pos, canvas_pos, current_size)
                    last_pos = canvas_pos

        # Live preview for shapes/line
        if drawing and current_tool not in ['pencil', 'eraser', 'fill', 'text']:
            mx, my = pygame.mouse.get_pos()
            canvas_mouse = (mx - CANVAS_X, my)
            preview = pygame.Surface((WIDTH - CANVAS_X, HEIGHT), pygame.SRCALPHA)
            preview.blit(canvas, (0, 0))
            if current_tool == 'line':
                pygame.draw.line(preview, current_color_rgb, start_pos, canvas_mouse, current_size)
            else:
                draw_shape(preview, current_color_rgb, start_pos, canvas_mouse, current_tool, current_size)
            screen.blit(preview, (CANVAS_X, 0))

        # Text live preview
        if typing_mode:
            txt_surf = font_text.render(text_input + "|", True, current_color_rgb)
            screen.blit(txt_surf, text_pos)
            pygame.draw.rect(screen, (255, 0, 0),
                (text_pos[0]-4, text_pos[1]-4, txt_surf.get_width()+8, txt_surf.get_height()+8), 1)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
