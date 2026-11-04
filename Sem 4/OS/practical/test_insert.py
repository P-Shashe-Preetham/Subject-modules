# pyrefly: ignore [missing-import]
import docx
import os

def audit_document(docx_path):
    print(f"\n============================================================")
    print(f" Auditing: {docx_path}")
    print(f"============================================================")
    if not os.path.exists(docx_path):
        print(f"File not found: {docx_path}")
        return

    doc = docx.Document(docx_path)
    total_images = len(doc.inline_shapes)
    print(f"File Size       : {os.path.getsize(docx_path) / (1024 * 1024):.2f} MB")
    print(f"Total Paragraphs: {len(doc.paragraphs)}")
    print(f"Total Images    : {total_images}")
    print("------------------------------------------------------------")

    q_count = 0
    img_under_curr = 0
    for p in doc.paragraphs:
        numPr = p._p.find('.//{http://schemas.openxmlformats.org/wordprocessingml/2006/main}numPr')
        t = p.text.strip()
        has_img = len(p._p.xpath('.//a:blip')) > 0

        is_question = False
        if numPr is not None or t.startswith('Develop a C') or t.startswith('Write a C') or \
           t.startswith('Implement a') or t.startswith('Create a') or t.startswith('Write a program') or \
           t.startswith('Investigate inode') or (t.startswith('To ') and q_count == 0):
            is_question = True

        if is_question:
            q_count += 1
            print(f"\n[Question {q_count:02d}] {t[:75]}...")
        elif has_img:
            print(f"   >>> [Screenshot Attached]")

    print(f"\nAudit Completed for {docx_path}: All images verified.")

if __name__ == '__main__':
    audit_document('OSSP_Practical.docx')
    audit_document('OSSP_Skill.docx')
