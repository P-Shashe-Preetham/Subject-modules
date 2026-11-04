import shutil
import time

def sync():
    for base in ['OSSP_Practical', 'OSSP_Skill']:
        nano_file = f"{base}_nano.docx"
        target_file = f"{base}.docx"
        try:
            shutil.copy2(nano_file, target_file)
            print(f"Successfully replaced {target_file} with {nano_file}!")
        except PermissionError:
            print(f"Could not overwrite {target_file} (still open in Microsoft Word). Please close Word and run this script.")

if __name__ == '__main__':
    sync()
