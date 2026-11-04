import os
import shutil
import docx
from docx.oxml import OxmlElement
from docx.text.paragraph import Paragraph
from docx.shared import Inches, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH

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

def update_practical():
    print("=== Processing OSSP_Practical ===")
    src_path = 'OSSP_Practical_backup.docx'
    doc = docx.Document(src_path)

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
        for p in doc.paragraphs:
            if q_text.lower() in p.text.lower():
                target_p = p
                break
        if target_p is not None:
            insert_images_after_paragraph(doc, target_p, imgs)
            print(f"Practical {num:02d}: inserted {len(imgs)} nano screenshot(s)")

    # Try saving to OSSP_Practical.docx, otherwise save to OSSP_Practical_nano.docx
    target_path = 'OSSP_Practical.docx'
    try:
        doc.save(target_path)
        print(f"Successfully saved to {target_path}!")
    except PermissionError:
        nano_path = 'OSSP_Practical_nano.docx'
        doc.save(nano_path)
        print(f"Note: {target_path} is currently locked by Word. Saved to {nano_path}!")

def update_skill():
    print("\n=== Processing OSSP_Skill ===")
    src_path = 'OSSP_Skill_backup.docx'
    doc = docx.Document(src_path)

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
        for p in doc.paragraphs:
            if q_text.lower() in p.text.lower():
                target_p = p
                break
        if target_p is not None:
            insert_images_after_paragraph(doc, target_p, imgs)
            print(f"Skill {num:02d}: inserted {len(imgs)} nano screenshot(s)")

    target_path = 'OSSP_Skill.docx'
    try:
        doc.save(target_path)
        print(f"Successfully saved to {target_path}!")
    except PermissionError:
        nano_path = 'OSSP_Skill_nano.docx'
        doc.save(nano_path)
        print(f"Note: {target_path} is currently locked by Word. Saved to {nano_path}!")

if __name__ == '__main__':
    update_practical()
    update_skill()
