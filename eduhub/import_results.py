import os
import django
import pandas as pd
from datetime import datetime

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'eduhub.settings')
django.setup()

from results.models import Student, Result

from results.utils import import_excel_data, import_marks_data

def import_excel(file_path, sheet_name='Sheet1', default_centre='EDUHUB KARAKKUTTY', clear_data=False):
    success, message = import_excel_data(file_path, sheet_name, default_centre, clear_data)
    print(message)

def import_marks(file_path):
    success, message = import_marks_data(file_path)
    print(message)

if __name__ == '__main__':
    import sys
    import argparse
    
    parser = argparse.ArgumentParser(description='Import results from Excel')
    parser.add_argument('file', help='Path to Excel file')
    parser.add_argument('--sheet', default='KKY', help='Sheet name to import from (for student details)')
    parser.add_argument('--centre', default='EDUHUB KARAKKUTTY', help='Default examination centre')
    parser.add_argument('--clear', action='store_true', help='Clear database before import')
    parser.add_argument('--mode', choices=['students', 'marks'], default='students', help='Import mode: students or marks')
    
    args = parser.parse_args()
    
    if args.mode == 'marks':
        import_marks(args.file)
    else:
        import_excel(args.file, args.sheet, args.centre, args.clear)
