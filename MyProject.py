import csv
import os
try:
    import pandas as pd
except ImportError:
    print("Pandas library not found.")
    pd = None

# Student Performance and Anomaly Detector.....

# --- Data Structures (Classes) ---

class Subject:
    """
    Represents a single subject, handling both theory and practical mark calculations.
    UPDATED with the latest LPU marking scheme and direct component mark summation.
    """
    def __init__(self, code, name, credits, is_practical=False):
        self.code = code
        self.name = name
        self.credits = int(credits)
        self.is_practical = is_practical
        self.marks = {
            'attendance': 0,
            'ca': 0,
            'mid_term': 0,
            'end_term': 0
        }
        self.total_marks = 0
        self.grade_point = 0
        self.suspicious_status = "Clear" # New attribute for subject-level status

    def set_marks(self, attendance, ca, mid_term, end_term):
        """Sets marks for a theory subject by summing the components."""
        if self.is_practical:
            print(f"Warning: Setting mid-term marks for practical subject {self.code}. Ignoring.")
            self.set_practical_marks(attendance, ca, end_term)
        else:
            self.marks = {
                'attendance': float(attendance),
                'ca': float(ca),
                'mid_term': float(mid_term),
                'end_term': float(end_term)
            }
            # UPDATED: Direct summation of weighted components. Att(5)+CA(25)+MTE(30)+ETE(40)=100
            self.total_marks = self.marks['attendance'] + self.marks['ca'] + self.marks['mid_term'] + self.marks['end_term']
            self._calculate_grade_point()
            self.analyze_subject_performance() # Analyze after setting marks

    def set_practical_marks(self, attendance, ca, end_term):
        """Sets marks for a practical subject by summing the components."""
        if not self.is_practical:
            print(f"Warning: Setting practical marks for theory subject {self.code}. Please check.")
        self.marks = {
            'attendance': float(attendance),
            'ca': float(ca),
            'mid_term': None, # Explicitly no mid-term
            'end_term': float(end_term)
        }
        # Direct summation of weighted components. Att(5)+CA(45)+ETP(50)=100
        self.total_marks = self.marks['attendance'] + self.marks['ca'] + self.marks['end_term']
        self._calculate_grade_point()
        self.analyze_subject_performance() # Analyze after setting marks

    def analyze_subject_performance(self):
        """
        Analyzes marks to flag suspicious patterns or failure.
        - Suspicious: CA & MTE scores are < 50% AND ETE score is > 75%
        - Highly Suspicious: 'Suspicious' criteria + Attendance score is < 60%
        - Failed: Replaces 'Clear' status if the grade is 'F'.
        """
        # Set a default status
        status = "Clear"

        # Suspicion analysis only for theory subjects
        if not self.is_practical:
            # Calculate percentage scores for each component to check conditions
            ca_percent = (self.marks['ca'] / 25) * 100
            mte_percent = (self.marks['mid_term'] / 30) * 100
            ete_percent = (self.marks['end_term'] / 40) * 100
            attendance_percent = (self.marks['attendance'] / 5) * 100

            is_suspicious = (ca_percent < 50 and
                             mte_percent < 50 and
                             ete_percent > 75)

            if is_suspicious:
                if attendance_percent < 60:
                    status = "Highly Suspicious"
                else:
                    status = "Suspicious"

        # If the status is still 'Clear' (i.e., not suspicious), check if the student has failed.
        if status == "Clear" and self.get_grade() == 'F':
            status = "Failed"

        self.suspicious_status = status

    def _calculate_grade_point(self):
        """
        Calculates grade point based on LPU's 10-point scale.
        UPDATED with the 40% passing criteria.
        """
        if self.total_marks < 40:
            self.grade_point = 0 # Fail / Re-appear
        elif self.total_marks >= 90:
            self.grade_point = 10
        elif self.total_marks >= 80:
            self.grade_point = 9
        elif self.total_marks >= 70:
            self.grade_point = 8
        elif self.total_marks >= 60:
            self.grade_point = 7
        elif self.total_marks >= 50:
            self.grade_point = 6
        elif self.total_marks >= 45:
            self.grade_point = 5
        elif self.total_marks >= 40:
            self.grade_point = 4
        else: # This else is a fallback, but the < 40 check handles it.
            self.grade_point = 0

    def get_grade(self):
        """Returns the letter grade corresponding to the grade point."""
        grades = {10: 'O', 9: 'A+', 8: 'A', 7: 'B+', 6: 'B', 5: 'C', 4: 'D', 0: 'F'}
        return grades.get(self.grade_point, 'I') # 'I' for Incomplete/Invalid

    def __str__(self):
        type_str = "Practical" if self.is_practical else "Theory"
        mte_str = "N/A" if self.is_practical else f"{self.marks['mid_term']:.1f}"
        return (f"  {self.code:<10} | {self.name:<25} | {type_str:<10} | "
                f"{self.marks['attendance']:<5.1f} | {self.marks['ca']:<5.1f} | {mte_str:<6} | "
                f"{self.marks['end_term']:<6.1f} | {self.total_marks:<7.2f} | {self.get_grade():<5} | {self.grade_point:<2} | {self.suspicious_status:<18}")

class Student:
    """
    Represents a student, containing their details and a list of subjects.
    """
    def __init__(self, reg_no, name):
        self.reg_no = reg_no
        self.name = name
        self.subjects = [] # Using a list to store subject objects

    def add_subject(self, subject):
        # Check for duplicates before adding
        for s in self.subjects:
            if s.code == subject.code:
                print(f"Error: Subject {subject.code} already exists for student {self.reg_no}.")
                return
        self.subjects.append(subject)

    def delete_subject(self, subject_code):
        subject_to_delete = None
        for subject in self.subjects:
            if subject.code == subject_code:
                subject_to_delete = subject
                break
        if subject_to_delete:
            self.subjects.remove(subject_to_delete)
            print(f"Subject {subject_code} deleted for student {self.reg_no}.")
        else:
            print(f"Error: Subject {subject_code} not found for student {self.reg_no}.")

    def calculate_gpa(self):
        total_credit_points = 0
        total_credits = 0
        for subject in self.subjects:
            total_credit_points += subject.grade_point * subject.credits
            total_credits += subject.credits
        
        if total_credits == 0:
            return 0.0
        return total_credit_points / total_credits

    def display_details(self):
        print("\n" + "="*141)
        print(f"Student Name: {self.name}\t\tRegistration No: {self.reg_no}")
        print("="*141)
        print(f"{'Sub Code':<10} | {'Subject Name':<25} | {'Type':<10} | "
              f"{'Att.':<5} | {'CA':<5} | {'MTE':<6} | {'ETE':<6} | {'Total %':<7} | {'Grade':<5} | {'GP':<2} | {'Status':<18}")
        print("-"*141)
        if not self.subjects:
            print("  No subjects added for this student.")
        else:
            for subject in self.subjects:
                print(subject)
        print("-"*141)
        print(f"Total GPA: {self.calculate_gpa():.2f}")
        print("="*141 + "\n")


class GradeAnalyzer:
    """
    Main class to manage the collection of students and perform operations.
    Uses a dictionary for efficient student lookup by registration number.
    """
    def __init__(self):
        self.students = {} # Dictionary: key=reg_no, value=Student object

    def add_student(self, reg_no, name):
        if reg_no in self.students:
            print(f"Error: Student with registration number {reg_no} already exists.")
        else:
            self.students[reg_no] = Student(reg_no, name)
            print(f"Student {name} ({reg_no}) added successfully.")

    def delete_student(self, reg_no):
        if reg_no in self.students:
            del self.students[reg_no]
            print(f"Student {reg_no} deleted successfully.")
        else:
            print(f"Error: Student with registration number {reg_no} not found.")

    def find_student(self, reg_no):
        return self.students.get(reg_no, None)

    def load_from_csv(self, filepath):
        """Loads student and subject data from a CSV file."""
        try:
            with open(filepath, mode='r', newline='') as file:
                reader = csv.DictReader(file)
                for row in reader:
                    self._process_data_row(row)
            print(f"Successfully loaded data from {filepath}")
        except FileNotFoundError:
            print(f"Error: The file {filepath} was not found.")
        except Exception as e:
            print(f"An error occurred while reading the CSV file: {e}")

    def load_from_excel(self, filepath):
        """Loads student and subject data from an Excel file."""
        if not pd:
            print("Cannot load from Excel. Pandas library is not available.")
            return
        try:
            df = pd.read_excel(filepath)
            # Convert dataframe to a list of dictionaries to process
            for row in df.to_dict('records'):
                self._process_data_row(row)
            print(f"Successfully loaded data from {filepath}")
        except FileNotFoundError:
            print(f"Error: The file {filepath} was not found.")
        except Exception as e:
            print(f"An error occurred while reading the Excel file: {e}")

    def _process_data_row(self, row):
        """Helper function to process a row of data from a file."""
        reg_no = str(row['reg_no'])
        student = self.find_student(reg_no)
        if not student:
            student = Student(reg_no, row['student_name'])
            self.students[reg_no] = student
        
        is_practical = str(row['is_practical']).strip().lower() in ['true', '1', 'yes', 'y']
        subject = Subject(row['subject_code'], row['subject_name'], row['credits'], is_practical)
        
        if is_practical:
            subject.set_practical_marks(row['attendance'], row['ca'], row['end_term'])
        else:
            if 'mid_term' not in row or row['mid_term'] is None or str(row['mid_term']).strip() == '':
                 print(f"Error: Mid-term marks are missing for theory subject {row['subject_code']} for student {reg_no}. Skipping subject.")
                 return
            subject.set_marks(row['attendance'], row['ca'], row['mid_term'], row['end_term'])
        
        student.add_subject(subject)

    def display_all(self):
        if not self.students:
            print("\nNo student data available.")
            return
        print("\n--- Displaying All Student Records ---")
        for student in self.students.values():
            student.display_details()
            
# --- Command-Line Interface ---

def display_menu():
    """Prints the main menu options."""
    print("\n--- LPU Student Grade Analyzer ---")
    print("1. Add Student")
    print("2. Delete Student")
    print("3. Add Subject to Student")
    print("4. Delete Subject from Student")
    print("5. View Student Details")
    print("6. View All Students' Details")
    print("7. Load Data from CSV File")
    print("8. Load Data from Excel File")
    print("9. Exit")
    print("---------------------------------")

def ask_to_continue():
    """Asks the user if they want to continue or exit."""
    while True:
        cont = input("\nPress 'C' to continue to the main menu, or 'E' to exit: ").strip().upper()
        if cont == 'C':
            return True # Continue
        elif cont == 'E':
            return False # Exit
        else:
            print("Invalid input. Please enter 'C' or 'E'.")

def main():
    analyzer = GradeAnalyzer()
    
    while True:
        display_menu()
        choice = input("Enter your choice (1-9): ")

        if choice in ['1', '2', '3', '4', '5', '6', '7', '8']:
            if choice == '1':
                reg_no = input("Enter student registration number: ")
                name = input("Enter student name: ")
                analyzer.add_student(reg_no, name)

            elif choice == '2':
                reg_no = input("Enter registration number of student to delete: ")
                analyzer.delete_student(reg_no)

            elif choice == '3':
                reg_no = input("Enter student registration number: ")
                student = analyzer.find_student(reg_no)
                if student:
                    code = input("Enter subject code: ")
                    name = input("Enter subject name: ")
                    credits = input("Enter subject credits: ")
                    is_prac = input("Is this a practical subject? (yes/no): ").lower() == 'yes'
                    
                    subject = Subject(code, name, credits, is_prac)
                    
                    att = input("Enter attendance marks (out of 5): ")

                    if is_prac:
                        ca = input("Enter CA marks (out of 45): ")
                        ete = input("Enter End Term (ETP) marks (out of 50): ")
                        subject.set_practical_marks(att, ca, ete)
                    else:
                        ca = input("Enter CA marks (out of 25): ")
                        mte = input("Enter Mid Term marks (out of 30): ")
                        ete = input("Enter End Term (ETE) marks (out of 40): ")
                        subject.set_marks(att, ca, mte, ete)
                    
                    student.add_subject(subject)
                    print("Subject added successfully.")
                else:
                    print("Student not found.")

            elif choice == '4':
                reg_no = input("Enter student registration number: ")
                student = analyzer.find_student(reg_no)
                if student:
                    subject_code = input("Enter subject code to delete: ")
                    student.delete_subject(subject_code)
                else:
                    print("Student not found.")

            elif choice == '5':
                reg_no = input("Enter registration number to view details: ")
                student = analyzer.find_student(reg_no)
                if student:
                    student.display_details()
                else:
                    print("Student not found.")

            elif choice == '6':
                analyzer.display_all()

            elif choice == '7':
                filepath = input("Enter the path to the CSV file: ")
                if os.path.exists(filepath):
                    analyzer.load_from_csv(filepath)
                else:
                    print("File path does not exist.")

            elif choice == '8':
                filepath = input("Enter the path to the Excel file: ")
                if os.path.exists(filepath):
                    analyzer.load_from_excel(filepath)
                else:
                    print("File path does not exist.")
            
            # After performing an action, ask the user if they want to continue.
            if not ask_to_continue():
                print("Exiting the program. Goodbye!")
                break
        
        elif choice == '9':
            print("Exiting the program. Goodbye!")
            break

        else:
            print("Invalid choice. Please enter a number between 1 and 9.")
            
if __name__ == "__main__":
    main()


