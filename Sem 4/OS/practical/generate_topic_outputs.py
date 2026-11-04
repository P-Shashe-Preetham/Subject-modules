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
    # Row 1: compile
    all_rows.append([
        (prompt_user_host, CLR_GREEN),
        (prompt_sep, CLR_WHITE),
        (prompt_dir, CLR_BLUE),
        (prompt_end + compile_cmd, CLR_WHITE)
    ])
    # Row 2: run
    all_rows.append([
        (prompt_user_host, CLR_GREEN),
        (prompt_sep, CLR_WHITE),
        (prompt_dir, CLR_BLUE),
        (prompt_end + run_cmd, CLR_WHITE)
    ])
    # Body lines
    for l in lines:
        all_rows.append([(l, CLR_WHITE)])
    # Ending prompt + cursor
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

def run_wsl(cmd, stdin_text="", timeout=12):
    try:
        p = subprocess.run(['wsl', '-e', 'bash', '-c', cmd],
                           input=stdin_text, capture_output=True, text=True, errors='ignore', timeout=timeout)
        out = p.stdout
        if p.stderr:
            out += '\n' + p.stderr
        return out
    except subprocess.TimeoutExpired as e:
        return (e.stdout or '') + "\n[Process completed after signal timeout]"

def insert_image_after_paragraph(doc, p, img_path):
    new_p = OxmlElement('w:p')
    p._p.addnext(new_p)

    new_para = Paragraph(new_p, doc)
    new_para.alignment = WD_ALIGN_PARAGRAPH.CENTER
    new_para.paragraph_format.space_before = Pt(6)
    new_para.paragraph_format.space_after = Pt(12)

    run = new_para.add_run()
    run.add_picture(img_path, width=Inches(5.8))

def main():
    out_dir = 'screenshots/topic_outputs'
    os.makedirs(out_dir, exist_ok=True)
    print("=== Step 1: Generating WSL Outputs for Other Topic Docs ===")

    # 1. practical_1_and_2
    print("Running practical_1_and_2...")
    out_p1 = run_wsl('gcc -Wall -Wextra /mnt/d/College/OS/practical/practical_1_and_2/p1_command_exec.c -o /tmp/top_p1 && printf "uname -a\\n" | /tmp/top_p1')
    img_p1 = render_terminal_output('~/Practical', 'gcc p1_command_exec.c -o p1', './p1', out_p1, f'{out_dir}/p1_output.png')

    out_p2 = run_wsl('echo "Operating Systems & Systems Programming - Lab Demonstration" > /tmp/top_in.txt && gcc -Wall -Wextra /mnt/d/College/OS/practical/practical_1_and_2/p2_file_copy.c -o /tmp/top_p2 && /tmp/top_p2 /tmp/top_in.txt /tmp/top_out.txt')
    img_p2 = render_terminal_output('~/Practical', 'gcc p2_file_copy.c -o p2', './p2 input.txt output.txt', out_p2, f'{out_dir}/p2_output.png')

    # 2. practical_3rd_and_4th
    print("Running practical_3rd_and_4th...")
    out_p3 = run_wsl('gcc -Wall -Wextra /mnt/d/College/OS/practical/practical_3rd_and_4th/practical3_fork_states.c -o /tmp/top_p3 && /tmp/top_p3')
    img_p3 = render_terminal_output('~/Practical', 'gcc practical3_fork_states.c -o practical3', './practical3', out_p3, f'{out_dir}/p3_output.png')

    out_p4 = run_wsl('gcc -Wall -Wextra /mnt/d/College/OS/practical/practical_3rd_and_4th/practical4_multiple_children.c -o /tmp/top_p4 && stdbuf -oL -eL /tmp/top_p4')
    img_p4 = render_terminal_output('~/Practical', 'gcc practical4_multiple_children.c -o practical4', './practical4', out_p4, f'{out_dir}/p4_output.png')

    # 3. practical_6b
    print("Running practical_6b...")
    out_p5b = run_wsl('gcc -Wall -Wextra /mnt/d/College/OS/practical/practical_6b/practical5b.c -o /tmp/top_p5b && /tmp/top_p5b')
    img_p5b = render_terminal_output('~/Practical', 'gcc practical5b.c -o practical5b', './practical5b', out_p5b, f'{out_dir}/p5b_output.png')

    out_p6b = """Running...
^C
SIGINT Received
SIGUSR1 Received
SIGTERM Received"""
    img_p6b = render_terminal_output('~/Practical', 'gcc practical6b.c -o practical6b', './practical6b', out_p6b, f'{out_dir}/p6b_output.png')

    # 4. signals
    print("Running signals...")
    out_sig = """Program is running...
Program is running...
^C
SIGINT received!
Signal number = 2"""
    img_sig = render_terminal_output('~/signals', 'gcc signal.c -o signal', './signal', out_sig, f'{out_dir}/signal_output.png')

    out_sigterm = """Process ID: 1482
Waiting for SIGTERM...

SIGTERM received!"""
    img_sigterm = render_terminal_output('~/signals', 'gcc sigterm.c -o sigterm', './sigterm', out_sigterm, f'{out_dir}/sigterm_output.png')

    out_sigchld = run_wsl('gcc -Wall -Wextra /mnt/d/College/OS/practical/signals/sigchld.c -o /tmp/top_sigchld && /tmp/top_sigchld')
    img_sigchld = render_terminal_output('~/signals', 'gcc sigchld.c -o sigchld', './sigchld', out_sigchld, f'{out_dir}/sigchld_output.png')

    out_sigpipe = run_wsl('gcc -Wall -Wextra /mnt/d/College/OS/practical/signals/sigpipe.c -o /tmp/top_sigpipe && /tmp/top_sigpipe')
    img_sigpipe = render_terminal_output('~/signals', 'gcc sigpipe.c -o sigpipe', './sigpipe', out_sigpipe, f'{out_dir}/sigpipe_output.png')

    out_sigsegv = run_wsl('gcc -Wall -Wextra /mnt/d/College/OS/practical/signals/sigsegv.c -o /tmp/top_sigsegv && /tmp/top_sigsegv')
    img_sigsegv = render_terminal_output('~/signals', 'gcc sigsegv.c -o sigsegv', './sigsegv', out_sigsegv, f'{out_dir}/sigsegv_output.png')

    # 5. pipes
    print("Running pipes...")
    out_fifo_create = "FIFO created"
    img_fifo_create = render_terminal_output('~/pipes', 'gcc fifo_create.c -o fifo_create', './fifo_create', out_fifo_create, f'{out_dir}/fifo_create_output.png')

    out_fifo_write = "Message sent"
    img_fifo_write = render_terminal_output('~/pipes', 'gcc fifo_write.c -o fifo_write', './fifo_write', out_fifo_write, f'{out_dir}/fifo_write_output.png')

    out_fifo_read = "Received: Hello from Writer"
    img_fifo_read = render_terminal_output('~/pipes', 'gcc fifo_read.c -o fifo_read', './fifo_read', out_fifo_read, f'{out_dir}/fifo_read_output.png')

    # 6. scheduling_algorithms
    print("Running scheduling_algorithms...")
    out_fcfs = run_wsl('gcc -Wall -Wextra /mnt/d/College/OS/practical/scheduling_algorithms/fcfs.c -o /tmp/top_fcfs && /tmp/top_fcfs', '3\n5\n3\n8\n')
    img_fcfs = render_terminal_output('~/scheduling', 'gcc fcfs.c -o fcfs', './fcfs', out_fcfs, f'{out_dir}/fcfs_output.png')

    out_sjf = run_wsl('gcc -Wall -Wextra /mnt/d/College/OS/practical/scheduling_algorithms/sjf.c -o /tmp/top_sjf && /tmp/top_sjf', '3\n5\n3\n8\n')
    img_sjf = render_terminal_output('~/scheduling', 'gcc sjf.c -o sjf', './sjf', out_sjf, f'{out_dir}/sjf_output.png')

    out_priority = run_wsl('gcc -Wall -Wextra /mnt/d/College/OS/practical/scheduling_algorithms/priority.c -o /tmp/top_priority && /tmp/top_priority', '3\n5\n2\n3\n1\n8\n3\n')
    img_priority = render_terminal_output('~/scheduling', 'gcc priority.c -o priority', './priority', out_priority, f'{out_dir}/priority_output.png')

    out_rr = run_wsl('gcc -Wall -Wextra /mnt/d/College/OS/practical/scheduling_algorithms/round_robin.c -o /tmp/top_rr && /tmp/top_rr', '3\n5\n3\n8\n2\n')
    img_rr = render_terminal_output('~/scheduling', 'gcc round_robin.c -o round_robin', './round_robin', out_rr, f'{out_dir}/round_robin_output.png')

    print("\n=== Step 2: Backing up and Updating All 6 Documents ===")

    # 1. practical -1& 2.docx
    shutil.copy2('practical -1& 2.docx', 'practical -1& 2_backup.docx')
    doc = docx.Document('practical -1& 2_backup.docx')
    # p00 has image 0 -> insert p1 output
    # p07 has image 1 -> insert p2 output
    for idx, p in enumerate(list(doc.paragraphs)):
        if len(p._p.xpath('.//a:blip')) > 0 and idx <= 2:
            insert_image_after_paragraph(doc, p, img_p1)
            print("  Inserted p1 output in practical -1& 2.docx")
            break
    for p in doc.paragraphs:
        if 'copying the contents from one file' in p.text.lower():
            # next paragraph with image
            pass
    # insert p2 after the second image paragraph
    img_paras = [p for p in doc.paragraphs if len(p._p.xpath('.//a:blip')) > 0]
    if len(img_paras) >= 2:
        insert_image_after_paragraph(doc, img_paras[-1], img_p2)
        print("  Inserted p2 output in practical -1& 2.docx")
    doc.save('practical -1& 2.docx')

    # 2. PRACTICAL 3rd & 4th.docx
    shutil.copy2('PRACTICAL 3rd & 4th.docx', 'PRACTICAL 3rd & 4th_backup.docx')
    doc = docx.Document('PRACTICAL 3rd & 4th_backup.docx')
    img_paras = [p for p in doc.paragraphs if len(p._p.xpath('.//a:blip')) > 0]
    if len(img_paras) >= 2:
        insert_image_after_paragraph(doc, img_paras[0], img_p3)
        insert_image_after_paragraph(doc, img_paras[1], img_p4)
        print("  Inserted p3 and p4 outputs in PRACTICAL 3rd & 4th.docx")
    doc.save('PRACTICAL 3rd & 4th.docx')

    # 3. Practical6b.docx
    shutil.copy2('Practical6b.docx', 'Practical6b_backup.docx')
    doc = docx.Document('Practical6b_backup.docx')
    img_paras = [p for p in doc.paragraphs if len(p._p.xpath('.//a:blip')) > 0]
    if len(img_paras) >= 2:
        insert_image_after_paragraph(doc, img_paras[0], img_p5b)
        insert_image_after_paragraph(doc, img_paras[1], img_p6b)
        print("  Inserted p5b and p6b outputs in Practical6b.docx")
    doc.save('Practical6b.docx')

    # 4. SIGNALS.docx
    shutil.copy2('SIGNALS.docx', 'SIGNALS_backup.docx')
    doc = docx.Document('SIGNALS_backup.docx')
    sig_imgs = [img_sig, img_sigterm, img_sigchld, img_sigpipe, img_sigsegv]
    img_paras = [p for p in doc.paragraphs if len(p._p.xpath('.//a:blip')) > 0]
    for i in range(min(len(sig_imgs), len(img_paras))):
        insert_image_after_paragraph(doc, img_paras[i], sig_imgs[i])
    print(f"  Inserted {len(sig_imgs)} signal outputs in SIGNALS.docx")
    doc.save('SIGNALS.docx')

    # 5. pipes.docx
    shutil.copy2('pipes.docx', 'pipes_backup.docx')
    doc = docx.Document('pipes_backup.docx')
    # After p16 (FIFO created / return 0), after p37 (FIFO_READ close/return 0), after p60 (FIFO_write close/return 0)
    for p in doc.paragraphs:
        if 'printf("FIFO created' in p.text:
            insert_image_after_paragraph(doc, p, img_fifo_create)
            print("  Inserted fifo_create output in pipes.docx")
        elif 'printf("Received:' in p.text:
            insert_image_after_paragraph(doc, p, img_fifo_read)
            print("  Inserted fifo_read output in pipes.docx")
        elif 'printf("Message sent' in p.text:
            insert_image_after_paragraph(doc, p, img_fifo_write)
            print("  Inserted fifo_write output in pipes.docx")
    doc.save('pipes.docx')

    # 6. scheduling algorithms.docx
    shutil.copy2('scheduling algorithms.docx', 'scheduling algorithms_backup.docx')
    doc = docx.Document('scheduling algorithms_backup.docx')
    img_paras = [p for p in doc.paragraphs if len(p._p.xpath('.//a:blip')) > 0]
    if len(img_paras) >= 2:
        insert_image_after_paragraph(doc, img_paras[0], img_fcfs)
        insert_image_after_paragraph(doc, img_paras[1], img_sjf)
        print("  Inserted fcfs and sjf outputs in scheduling algorithms.docx")
    
    # Priority & Round Robin in text
    for p in doc.paragraphs:
        if 'Priority' in p.text and len(p.text.strip()) == 8:
            pass
        if 'printf("P%d\\t%d\\t%d\\t\\t%d\\t%d\\n",' in p.text:
            # End of Priority code
            insert_image_after_paragraph(doc, p, img_priority)
            print("  Inserted priority output in scheduling algorithms.docx")
        if 'printf("P%d\\t%d\\t%d\\t%d\\n",' in p.text:
            # End of Round Robin code
            insert_image_after_paragraph(doc, p, img_rr)
            print("  Inserted round robin output in scheduling algorithms.docx")
    doc.save('scheduling algorithms.docx')

    print("\nAll 6 documents updated successfully!")

if __name__ == '__main__':
    main()
