import os
import re
import math
import shutil
import docx
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from PIL import Image, ImageFont, ImageDraw

ORIG_IMG_PATH = r'C:\Users\HoneyBadger\.gemini\antigravity-ide\brain\5d758fc2-e6b2-43c0-bcc9-1c4ae56c897e\.user_uploaded\media_1791174902286.png'
CONSOLAS_PATH = r'C:\Windows\Fonts\consola.ttf'

orig_im = Image.open(ORIG_IMG_PATH).convert('RGB')
W, H = orig_im.size  # 1024, 550

top_bar = orig_im.crop((0, 0, W, 21))      # Window tab bar: honeybadger@LAPTOP-19FK: ~
bottom_bar = orig_im.crop((0, 519, W, H))  # Clean shortcuts bar (y=519..550)

code_font = ImageFont.truetype(CONSOLAS_PATH, 9)
nano_font = ImageFont.truetype(CONSOLAS_PATH, 9)

# Windows Terminal Campbell Color Palette + Nano Rules
BG_COLOR = (12, 12, 12)
NANO_BAR_BG = (204, 204, 204)
NANO_BAR_FG = (0, 0, 0)

CLR_CYAN = (97, 214, 214)     # Preprocessor directives (#ifndef, #define, #endif, #include)
CLR_RED = (231, 72, 86)        # UPPERCASE constants, macros, NULL, EXIT_FAILURE
CLR_GREEN = (22, 198, 12)      # Types (void, int, char, pid_t, size_t, etc.) & sizeof
CLR_YELLOW = (249, 241, 165)   # Flow control (if, else, for, while, etc.) & headers <...>
CLR_MAGENTA = (180, 0, 158)    # return, break, continue, goto
CLR_WHITE = (204, 204, 204)    # Normal code, brackets, operators, strings

def tokenize_line(line):
    n = len(line)
    if n == 0:
        return []
    colors = [CLR_WHITE] * n

    # 1. Constants & Macros (uppercase identifiers)
    for m in re.finditer(r'\b[A-Z_][A-Z0-9_]*\b', line):
        for idx in range(m.start(), m.end()):
            colors[idx] = CLR_RED

    # 2. Types & sizeof
    type_pattern = r'\b(auto|bool|char|const|double|enum|extern|float|inline|int|long|restrict|short|signed|sizeof|static|struct|typedef|union|unsigned|void|FILE|DIR|[a-z_][a-z0-9_]*_t)\b'
    for m in re.finditer(type_pattern, line):
        for idx in range(m.start(), m.end()):
            colors[idx] = CLR_GREEN

    # 3. Flow control keywords
    flow_pattern = r'\b(if|else|for|while|do|switch|case|default)\b'
    for m in re.finditer(flow_pattern, line):
        for idx in range(m.start(), m.end()):
            colors[idx] = CLR_YELLOW

    # 4. Jump keywords
    jump_pattern = r'\b(break|continue|goto|return)\b'
    for m in re.finditer(jump_pattern, line):
        for idx in range(m.start(), m.end()):
            colors[idx] = CLR_MAGENTA

    # 5. Header names in #include <...>
    for m in re.finditer(r'#[ \t]*include[ \t]*(<[^>]+>)', line):
        start, end = m.start(1), m.end(1)
        for idx in range(start, end):
            colors[idx] = CLR_YELLOW

    # 6. Full-line preprocessor directives: #if, #ifndef, #ifdef, #elif
    if re.match(r'^[ \t]*#[ \t]*(if(n?def)?|elif|warning|error|pragma)\b', line):
        for idx in range(n):
            colors[idx] = CLR_CYAN

    # 7. Directive keywords: #define, #else, #endif, #include, #undef
    m = re.match(r'^[ \t]*#[ \t]*(define|else|endif|include(_next)?|line|undef)\b', line)
    if m:
        for idx in range(m.start(), m.end()):
            colors[idx] = CLR_CYAN

    # Group characters into token tuples
    tokens = []
    curr_col = colors[0]
    curr_chars = [line[0]]
    for ch, col in zip(line[1:], colors[1:]):
        if col == curr_col:
            curr_chars.append(ch)
        else:
            tokens.append((''.join(curr_chars), curr_col))
            curr_col = col
            curr_chars = [ch]
    tokens.append((''.join(curr_chars), curr_col))
    return tokens

def render_nano_screen(lines, title_text, output_png_path):
    img = Image.new('RGB', (W, H), color=BG_COLOR)
    draw = ImageDraw.Draw(img)

    # 1. Window tab bar (y=0..20)
    img.paste(top_bar, (0, 0))

    # 2. Nano header bar (y=21..29)
    draw.rectangle([(0, 21), (W, 29)], fill=NANO_BAR_BG)
    draw.text((0, 20), "  GNU nano 8.7.1", fill=NANO_BAR_FG, font=nano_font)
    
    bbox = draw.textbbox((0, 0), title_text, font=nano_font)
    title_w = bbox[2] - bbox[0]
    draw.text(((W - title_w) // 2, 20), title_text, fill=NANO_BAR_FG, font=nano_font)

    # 3. Clean shortcuts footer (y=519..550)
    img.paste(bottom_bar, (0, 519))

    # 4. Render code lines (y=30..518, 54 max lines, step=9px)
    y = 30
    char_w = 5
    for line in lines:
        if y > 510:
            break
        tokens = tokenize_line(line.rstrip('\r\n'))
        x = 4
        for text, color in tokens:
            for ch in text:
                draw.text((x, y - 1), ch, fill=color, font=code_font)
                x += char_w
        y += 9

    img.save(output_png_path, 'PNG', optimize=True)
    return output_png_path

def generate_screenshots_for_file(c_filepath, output_dir, lines_per_screen=53):
    os.makedirs(output_dir, exist_ok=True)
    basename = os.path.basename(c_filepath)
    name_no_ext = os.path.splitext(basename)[0]

    with open(c_filepath, 'r', encoding='utf-8', errors='ignore') as f:
        lines = f.readlines()

    total_lines = len(lines)
    image_paths = []

    if total_lines <= lines_per_screen:
        out_path = os.path.join(output_dir, f"{name_no_ext}.png")
        render_nano_screen(lines, basename, out_path)
        image_paths.append(out_path)
    else:
        num_screens = math.ceil(total_lines / lines_per_screen)
        for s in range(num_screens):
            start_idx = s * lines_per_screen
            end_idx = min((s + 1) * lines_per_screen, total_lines)
            chunk = lines[start_idx:end_idx]

            title = basename
            out_path = os.path.join(output_dir, f"{name_no_ext}_part{s+1}.png")
            render_nano_screen(chunk, title, out_path)
            image_paths.append(out_path)

    return image_paths

def insert_images_after_paragraph(doc, p, image_paths):
    prev_elem = p._p
    for img_path in image_paths:
        new_p = OxmlElement('w:p')
        prev_elem.addnext(new_p)
        prev_elem = new_p

        new_para = Paragraph(new_p, doc)
        new_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        new_para.paragraph_format.space_before = Pt(6)
        new_para.paragraph_format.space_after = Pt(12)

        run = new_para.add_run()
        run.add_picture(img_path, width=Inches(6.2))

def get_images_for_prefix(folder, prefix):
    files = [
        os.path.join(folder, f)
        for f in os.listdir(folder)
        if f.startswith(prefix) and f.endswith('.png')
    ]
    files.sort(key=lambda x: (len(x), x))
    return files

def update_documents():
    print("=== Step 1: Rendering Authentic GNU Nano Screenshots ===")
    shutil.rmtree('screenshots/practical', ignore_errors=True)
    shutil.rmtree('screenshots/skill', ignore_errors=True)

    for i in range(1, 13):
        c_path = f"ossp_practical/practical{i:02d}.c"
        imgs = generate_screenshots_for_file(c_path, "screenshots/practical")
        print(f"  Practical {i:02d}: generated {len(imgs)} screenshot(s)")

    for i in range(1, 25):
        c_path = f"ossp_skill/skill{i:02d}.c"
        imgs = generate_screenshots_for_file(c_path, "screenshots/skill")
        print(f"  Skill {i:02d}: generated {len(imgs)} screenshot(s)")

    print("\n=== Step 2: Inserting Screenshots into OSSP_Practical.docx ===")
    doc_p = docx.Document('OSSP_Practical_backup.docx')
    practical_queries = [
        (1, 'Develop a C program that demonstrates how a Linux operating system executes'),
        (2, 'Develop a C program that uses the system calls open(), read()'),
        (3, 'Develop a C program using fork() that creates a parent and child process'),
        (4, 'Write a C program where a parent process creates multiple child processes'),
        (5, 'Implement a producer-consumer communication system using anonymous pipes'),
        (6, 'Create a client-server application using Named Pipes (FIFOs)'),
        (7, 'Write a program that prints the addresses of code, global, static'),
        (8, 'Develop a program using malloc(), calloc(), realloc()'),
        (9, 'Implement a file copy utility using low-level Linux file I/O'),
        (10, 'Investigate inode structures using commands such as ls -i'),
        (11, 'Develop a multithreaded counter application using POSIX threads'),
        (12, 'Implement the Producer-Consumer problem using counting semaphores')
    ]

    for num, q_text in practical_queries:
        imgs = get_images_for_prefix('screenshots/practical', f'practical{num:02d}')
        target_p = None
        for p in doc_p.paragraphs:
            if q_text.lower() in p.text.lower():
                target_p = p
                break
        if target_p is not None:
            insert_images_after_paragraph(doc_p, target_p, imgs)
            print(f"  Practical {num:02d}: inserted {len(imgs)} nano screenshot(s)")

    doc_p.save('OSSP_Practical.docx')
    doc_p.save('OSSP_Practical_nano.docx')
    print("Successfully saved OSSP_Practical.docx & OSSP_Practical_nano.docx!")

    print("\n=== Step 3: Inserting Screenshots into OSSP_Skill.docx ===")
    doc_s = docx.Document('OSSP_Skill_backup.docx')
    skill_queries = [
        (1, 'To Analyze process abstraction, execute fork()'),
        (2, 'To Create Main Loop, Display Prompt'),
        (3, 'To Apply Escape Sequences, Store Command History'),
        (4, 'To Split Input into Tokens, Identify Delimiters'),
        (5, 'To Apply Single Quotes, Preserve Literal Content'),
        (6, 'To Create Process Escape Sequences, Handle Escaped Spaces'),
        (7, 'Process Synchronization and Child Process Monitoring Using waitpid()'),
        (8, 'To Detect Variable References, Expand Values'),
        (9, 'To Change Directories, Validate Paths, Update Working Directory'),
        (10, 'To Retrieve Current Directory, Display Path, Process Exit Requests'),
        (11, 'To Store Commands, Maintain History Buffer'),
        (12, 'To Create Pipes, Redirect Streams, Execute Connected Commands'),
        (13, 'To Parse Input Redirection, Open Files, Redirect stdin'),
        (14, 'To Parse Append Operator, Open Files in Append Mode'),
        (15, 'To Parse Combined Redirection, Duplicate File Descriptors'),
        (16, 'To Detect Background Jobs, Launch Non-Blocking Processes'),
        (17, 'To Implement how to List Active Jobs, Display Status Information'),
        (18, 'To Analyze Signal Delivery, Understand Signal Masks'),
        (19, 'To Register Handlers, Configure Signal Actions'),
        (20, 'To Capture SIGTSTP, Suspend Processes'),
        (21, 'To Connect Modules, Validate Interfaces, Test End-to-End Execution'),
        (22, 'To Run Valgrind, Identify Leaks, Fix Memory Errors'),
        (23, 'To Execute Large Pipelines, Launch Multiple Jobs'),
        (24, 'To Organize Source Code, Improve Build Scripts')
    ]

    for num, q_text in skill_queries:
        imgs = get_images_for_prefix('screenshots/skill', f'skill{num:02d}')
        target_p = None
        for p in doc_s.paragraphs:
            if q_text.lower() in p.text.lower():
                target_p = p
                break
        if target_p is not None:
            insert_images_after_paragraph(doc_s, target_p, imgs)
            print(f"  Skill {num:02d}: inserted {len(imgs)} nano screenshot(s)")

    doc_s.save('OSSP_Skill.docx')
    doc_s.save('OSSP_Skill_nano.docx')
    print("Successfully saved OSSP_Skill.docx & OSSP_Skill_nano.docx!")

if __name__ == '__main__':
    update_documents()
