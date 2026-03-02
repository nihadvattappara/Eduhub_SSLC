import pandas as pd
from datetime import datetime
from .models import Student, Result

def import_excel_data(file_path, sheet_name='Sheet1', default_centre='EDUHUB KARAKKUTTY', clear_data=False):
    try:
        df = pd.read_excel(file_path, sheet_name=sheet_name)
    except Exception as e:
        return False, f"Error loading Excel file: {e}"

    if clear_data:
        Student.objects.all().delete()

    def get_val(row, aliases, default=''):
        for alias in aliases:
            for col in row.index:
                if str(col).strip().upper() == alias.upper():
                    val = row[col]
                    return str(val).strip() if pd.notna(val) and str(val).strip().lower() != 'nan' else default
        return default

    count = 0
    updated_count = 0
    for index, row in df.iterrows():
        try:
            reg_no = get_val(row, ['REG NO', 'REGISTER NUMBER', 'CANDIDATE NUMBER'])
            name = get_val(row, ['NAME OF CANDIDATE', 'NAME'])
            guardian = get_val(row, ['GUARDIAN NAME', 'NAME OF GUARDIAN', 'GUARDIAN'])
            dob_raw = row.get('DATE OF BIRTH', row.get('Date of Birth', row.get('DOB')))
            medium = get_val(row, ['MEDIUM', 'MEDIUM OF EMINATION', 'MEDIUM OF EXAMINATION', 'MEDIUM'], 'english').lower()
            centre = default_centre

            if not reg_no or reg_no == 'nan' or reg_no == 'None' or not name or name == 'nan':
                continue

            if reg_no.endswith('.0'):
                reg_no = reg_no[:-2]
            
            if not any(char.isdigit() for char in reg_no):
                continue

            dob = None
            if pd.isna(dob_raw):
                continue
                
            if isinstance(dob_raw, datetime):
                dob = dob_raw.date()
            else:
                try:
                    dob = pd.to_datetime(dob_raw).date()
                except:
                    continue

            student, created = Student.objects.update_or_create(
                register_number=reg_no,
                defaults={
                    'name': name,
                    'guardian_name': guardian,
                    'dob': dob,
                    'medium': medium,
                    'centre_of_examination': centre
                }
            )
            Result.objects.get_or_create(student=student)
            
            if created:
                count += 1
            else:
                updated_count += 1
        except Exception:
            continue
    
    return True, f"Imported {count} new students, updated {updated_count}."

def import_marks_data(file_path):
    try:
        # Read excel without assuming much about sheet names
        try:
            df = pd.read_excel(file_path)
        except:
            # Try second sheet if first fails or looks empty
            xl = pd.ExcelFile(file_path)
            if len(xl.sheet_names) > 0:
                df = xl.parse(xl.sheet_names[0])
            else:
                return False, "Excel file is empty."
    except Exception as e:
        return False, f"Error loading Excel file: {e}"

    # Normalize column names: remove quotes, strip whitespace, uppercase
    df.columns = [str(c).replace("'", "").replace('"', '').strip().upper() for c in df.columns]

    mapping = {
        'FIRST LANGUGE I': 'first_language_paper_1',
        'FIRST LANGUGE II': 'first_language_paper_2',
        'ENG': 'english',
        'HINDI': 'hindi_gk',
        'SS': 'social_science',
        'PHY': 'physics',
        'CHEM': 'chemistry',
        'BIO': 'biology',
        'MATHS': 'mathematics',
        'IT': 'information_technology'
    }

    updated_count = 0
    not_found_count = 0
    
    for _, row in df.iterrows():
        try:
            # Handle 'REG NO' which might have quotes or be numeric
            reg_val = row.get('REG NO')
            if pd.isna(reg_val):
                continue
                
            reg_no = str(reg_val).strip()
            if reg_no.endswith('.0'):
                reg_no = reg_no[:-2]
            
            if not reg_no or reg_no == 'nan':
                continue

            try:
                student = Student.objects.get(register_number=reg_no)
                result, _ = Result.objects.get_or_create(student=student)
                
                for excel_col, model_field in mapping.items():
                    # excel_col is already uppercase in mapping
                    val = row.get(excel_col)
                    mark = int(float(val)) if pd.notna(val) and str(val).lower() != 'nan' else 0
                    setattr(result, model_field, mark)
                
                result.save()
                updated_count += 1
            except Student.DoesNotExist:
                not_found_count += 1
        except Exception as e:
            print(f"Error processing row: {e}")
            continue

    return True, f"Updated {updated_count} student marks. {not_found_count} students not found."
