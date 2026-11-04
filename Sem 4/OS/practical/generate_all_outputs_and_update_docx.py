import os
import subprocess
import shutil
import docx
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH
from PIL import Image, ImageFont, ImageDraw

CONSOLAS_PATH = r'C:\Windows\Fonts\consola.ttf'
font = ImageFont.truetype(CONSOLAS_PATH, 10)

BG_COLOR = (12, 12, 12)
CLR_GREEN = (22, 198, 12)
CLR_BLUE = (59, 120, 255)
CLR_WHITE = (204, 204, 204)
CLR_CURSOR = (204, 204, 204)

USERNAME = 'honeybadger'
HOSTNAME = 'LAPTOP-19FCCQ1A'

def render_terminal_output(directory, compile_cmd, run_cmd, output_text, output_png_path, max_display_lines=45):
    raw_lines = [l.rstrip() for l in output_text.strip().splitlines() if l.strip() or True]
    
    # Trim empty lines from end
    while raw_lines and not raw_lines[-1].strip():
        raw_lines.pop()

    if len(raw_lines) > max_display_lines:
        lines = raw_lines[:max_display_lines]
        lines.append(f"... [{len(raw_lines) - max_display_lines} lines truncated for report display] ...")
    else:
        lines = raw_lines

    prompt_user_host = f"{USERNAME}@{HOSTNAME}"
    prompt_sep = ":"
    prompt_dir = directory
    prompt_end = "$ "

    all_rows = []
    # Row 1: gcc compile command
    all_rows.append([
        (prompt_user_host, CLR_GREEN),
        (prompt_sep, CLR_WHITE),
        (prompt_dir, CLR_BLUE),
        (prompt_end + compile_cmd, CLR_WHITE)
    ])
    # Row 2: ./run command
    all_rows.append([
        (prompt_user_host, CLR_GREEN),
        (prompt_sep, CLR_WHITE),
        (prompt_dir, CLR_BLUE),
        (prompt_end + run_cmd, CLR_WHITE)
    ])
    # Output lines
    for l in lines:
        all_rows.append([(l, CLR_WHITE)])
    # Final shell prompt with solid cursor block
    all_rows.append([
        (prompt_user_host, CLR_GREEN),
        (prompt_sep, CLR_WHITE),
        (prompt_dir, CLR_BLUE),
        (prompt_end, CLR_WHITE),
        (" ", CLR_CURSOR)
    ])

    char_w = 7.7
    line_h = 14
    max_len = 0
    for row in all_rows:
        row_len = sum(len(txt) for txt, _ in row)
        if row_len > max_len:
            max_len = row_len

    pad_left = 8
    pad_right = 16
    pad_top = 8
    pad_bottom = 10

    img_w = int(max_len * char_w + pad_left + pad_right)
    if img_w < 550:
        img_w = 550
    if img_w > 900:
        img_w = 900
    img_h = int(len(all_rows) * line_h + pad_top + pad_bottom)

    img = Image.new('RGB', (img_w, img_h), color=BG_COLOR)
    draw = ImageDraw.Draw(img)

    y = pad_top
    for row in all_rows:
        x = pad_left
        for txt, col in row:
            if col == CLR_CURSOR and txt == " ":
                draw.rectangle([(x, y + 1), (x + int(char_w), y + line_h - 1)], fill=CLR_CURSOR)
            else:
                draw.text((x, y), txt, fill=col, font=font)
                bbox = draw.textbbox((0, 0), txt, font=font)
                x += (bbox[2] - bbox[0])
        y += line_h

    os.makedirs(os.path.dirname(output_png_path), exist_ok=True)
    img.save(output_png_path, 'PNG', optimize=True)
    return output_png_path

def run_wsl_command(cmd, timeout=15):
    try:
        p = subprocess.run(['wsl', '-e', 'bash', '-c', cmd],
                           capture_output=True, text=True, errors='ignore', timeout=timeout)
        out = p.stdout
        if p.stderr:
            out += '\n' + p.stderr
        return out
    except subprocess.TimeoutExpired as e:
        return (e.stdout or '') + "\n[Process terminated after timeout]"

def generate_practical_outputs():
    print("=== Generating Practical Outputs ===")
    out_dir = 'screenshots/practical_output'
    os.makedirs(out_dir, exist_ok=True)

    configs = [
        (1, 'gcc practical01.c -o practical01', './practical01',
         'printf "uname -a\\n" | /tmp/p01'),
        (2, 'gcc practical02.c -o practical02', './practical02 input.txt output.txt',
         'echo "Operating Systems & Systems Programming - Lab Demonstration" > /tmp/demo_in.txt && /tmp/p02 /tmp/demo_in.txt /tmp/demo_out.txt'),
        (3, 'gcc practical03.c -o practical03', './practical03',
         '/tmp/p03'),
        (4, 'gcc practical04.c -o practical04', './practical04',
         'stdbuf -oL -eL /tmp/p04'),
        (5, 'gcc practical05.c -o practical05', './practical05',
         '/tmp/p05'),
        (6, 'gcc practical06.c -o practical06', './practical06',
         '/tmp/p06'),
        (7, 'gcc practical07.c -o practical07', './practical07',
         '/tmp/p07'),
        (8, 'gcc practical08.c -o practical08', './practical08',
         '/tmp/p08'),
        (9, 'gcc practical09.c -o practical09', './practical09',
         '/tmp/p09'),
        (10, 'gcc practical10.c -o practical10', './practical10',
         '/tmp/p10'),
        (11, 'gcc practical11.c -o practical11 -pthread', './practical11',
         '/tmp/p11'),
        (12, 'gcc practical12.c -o practical12 -pthread -lrt', './practical12',
         '/tmp/p12'),
    ]

    for num, compile_cmd, run_cmd, wsl_exec in configs:
        print(f"  Running Practical {num:02d} in WSL...")
        out_text = run_wsl_command(wsl_exec, timeout=12)
        png_path = os.path.join(out_dir, f"practical{num:02d}_output.png")
        render_terminal_output('~/Practical', compile_cmd, run_cmd, out_text, png_path)
        print(f"    Saved {png_path}")

def generate_skill_outputs():
    print("=== Generating Skill Outputs ===")
    out_dir = 'screenshots/skill_output'
    os.makedirs(out_dir, exist_ok=True)

    configs = [
        (1, 'gcc skill01.c -o skill01', './skill01', '/tmp/s01'),
        (2, 'gcc skill02.c -o skill02', './skill02', 'printf "echo Hello World\\nexit\\n" | /tmp/s02'),
        (3, 'gcc skill03.c -o skill03', './skill03', '/tmp/s03'),
        (4, 'gcc skill04.c -o skill04', './skill04', '/tmp/s04'),
        (5, 'gcc skill05.c -o skill05', './skill05', '/tmp/s05'),
        (6, 'gcc skill06.c -o skill06', './skill06', '/tmp/s06'),
        (7, 'gcc skill07.c -o skill07', './skill07', '/tmp/s07'),
        (8, 'gcc skill08.c -o skill08', './skill08', '/tmp/s08'),
        (9, 'gcc skill09.c -o skill09', './skill09', '/tmp/s09'),
        (10, 'gcc skill10.c -o skill10', './skill10', '/tmp/s10'),
        (11, 'gcc skill11.c -o skill11', './skill11', '/tmp/s11'),
        (12, 'gcc skill12.c -o skill12', './skill12', '/tmp/s12'),
        (13, 'gcc skill13.c -o skill13', './skill13', '/tmp/s13'),
        (14, 'gcc skill14.c -o skill14', './skill14', '/tmp/s14'),
        (15, 'gcc skill15.c -o skill15', './skill15', '/tmp/s15'),
        (16, 'gcc skill16.c -o skill16', './skill16', '/tmp/s16'),
        (17, 'gcc skill17.c -o skill17', './skill17', '/tmp/s17'),
        (18, 'gcc skill18.c -o skill18', './skill18', '/tmp/s18'),
        (19, 'gcc skill19.c -o skill19', './skill19', 'printf "exit\\n" | /tmp/s19'),
        (20, 'gcc skill20.c -o skill20', './skill20', '/tmp/s20'),
        (21, 'gcc skill21.c -o skill21', './skill21', '/tmp/s21'),
        (22, 'gcc skill22.c -o skill22', './skill22', '/tmp/s22'),
        (23, 'gcc skill23.c -o skill23', './skill23', '/tmp/s23'),
        (24, 'gcc skill24.c -o skill24', './skill24', 'printf "help\\nstatus\\nexit\\n" | /tmp/s24'),
    ]

    for num, compile_cmd, run_cmd, wsl_exec in configs:
        print(f"  Running Skill {num:02d} in WSL...")
        out_text = run_wsl_command(wsl_exec, timeout=12)
        png_path = os.path.join(out_dir, f"skill{num:02d}_output.png")
        render_terminal_output('~/Skill', compile_cmd, run_cmd, out_text, png_path)
        print(f"    Saved {png_path}")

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

def get_code_images_for_prefix(folder, prefix):
    files = [
        os.path.join(folder, f)
        for f in os.listdir(folder)
        if f.startswith(prefix) and f.endswith('.png')
    ]
    files.sort(key=lambda x: (len(x), x))
    return files

def update_documents_with_code_and_output():
    print("\n=== Updating OSSP_Practical.docx with Code & Output ===")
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
        code_imgs = get_code_images_for_prefix('screenshots/practical', f'practical{num:02d}')
        output_img = f"screenshots/practical_output/practical{num:02d}_output.png"
        
        all_imgs = list(code_imgs)
        if os.path.exists(output_img):
            all_imgs.append(output_img)

        target_p = None
        for p in doc_p.paragraphs:
            if q_text.lower() in p.text.lower():
                target_p = p
                break
        if target_p is not None:
            insert_images_after_paragraph(doc_p, target_p, all_imgs)
            print(f"  Practical {num:02d}: inserted {len(code_imgs)} code screenshot(s) + 1 output screenshot")

    doc_p.save('OSSP_Practical.docx')
    doc_p.save('OSSP_Practical_nano.docx')
    print("Saved OSSP_Practical.docx successfully!")

    print("\n=== Updating OSSP_Skill.docx with Code & Output ===")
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
        code_imgs = get_code_images_for_prefix('screenshots/skill', f'skill{num:02d}')
        output_img = f"screenshots/skill_output/skill{num:02d}_output.png"
        
        all_imgs = list(code_imgs)
        if os.path.exists(output_img):
            all_imgs.append(output_img)

        target_p = None
        for p in doc_s.paragraphs:
            if q_text.lower() in p.text.lower():
                target_p = p
                break
        if target_p is not None:
            insert_images_after_paragraph(doc_s, target_p, all_imgs)
            print(f"  Skill {num:02d}: inserted {len(code_imgs)} code screenshot(s) + 1 output screenshot")

    doc_s.save('OSSP_Skill.docx')
    doc_s.save('OSSP_Skill_nano.docx')
    print("Saved OSSP_Skill.docx successfully!")

if __name__ == '__main__':
    generate_practical_outputs()
    generate_skill_outputs()
    update_documents_with_code_and_output()
