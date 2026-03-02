from django.db import models

class Student(models.Model):
    CENTRE_CHOICES = [
        ('EDUHUB KARAKKUTTY', 'Eduhub Karakkutty'),
        ('EDUHUB MUKKAM', 'Eduhub Mukkam'),
    ]
    MEDIUM_CHOICES = [
        ('malayalam', 'Malayalam'),
        ('english', 'English'),
    ]

    register_number = models.CharField(max_length=50, unique=True)
    name = models.CharField(max_length=255)
    centre_of_examination = models.CharField(max_length=50, choices=CENTRE_CHOICES, default='EDUHUB KARAKKUTTY')
    medium = models.CharField(max_length=20, choices=MEDIUM_CHOICES)
    dob = models.DateField(verbose_name="Date of Birth")
    guardian_name = models.CharField(max_length=255)

    def __str__(self):
        return f"{self.name} ({self.register_number})"

from django.core.validators import MinValueValidator, MaxValueValidator

class Result(models.Model):
    student = models.OneToOneField(Student, on_delete=models.CASCADE, related_name='result')
    
    # Subject scores
    # 40-point subjects
    first_language_paper_1 = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(40)], verbose_name="First Language Paper I")
    first_language_paper_2 = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(40)], verbose_name="First Language Paper II")
    hindi_gk = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(40)], verbose_name="Hindi/General Knowledge")
    physics = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(40)])
    chemistry = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(40)])
    biology = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(40)])
    information_technology = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(40)])
    
    # 80-point subjects
    english = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(80)])
    social_science = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(80)])
    mathematics = models.PositiveIntegerField(default=0, validators=[MinValueValidator(0), MaxValueValidator(80)])
    
    # Calculated fields
    first_language_paper_1_grade = models.CharField(max_length=5, blank=True)
    first_language_paper_2_grade = models.CharField(max_length=5, blank=True)
    english_grade = models.CharField(max_length=5, blank=True)
    hindi_gk_grade = models.CharField(max_length=5, blank=True)
    social_science_grade = models.CharField(max_length=5, blank=True)
    physics_grade = models.CharField(max_length=5, blank=True)
    chemistry_grade = models.CharField(max_length=5, blank=True)
    biology_grade = models.CharField(max_length=5, blank=True)
    mathematics_grade = models.CharField(max_length=5, blank=True)
    information_technology_grade = models.CharField(max_length=5, blank=True)
    
    overall_result = models.CharField(max_length=5, blank=True, verbose_name="Result")

    @staticmethod
    def get_grade(score, is_80_point=False):
        if score == 0:
            return 'AB'
        if is_80_point:
            if 72 <= score <= 80: return 'A+'
            if 64 <= score <= 71: return 'A'
            if 56 <= score <= 63: return 'B+'
            if 48 <= score <= 55: return 'B'
            if 40 <= score <= 47: return 'C+'
            if 32 <= score <= 39: return 'C'
            if 24 <= score <= 31: return 'D+'
            if 16 <= score <= 23: return 'D'
            return 'E'
        else:
            if 36 <= score <= 40: return 'A+'
            if 32 <= score <= 35: return 'A'
            if 28 <= score <= 31: return 'B+'
            if 24 <= score <= 27: return 'B'
            if 20 <= score <= 23: return 'C+'
            if 16 <= score <= 19: return 'C'
            if 12 <= score <= 15: return 'D+'
            if 8 <= score <= 11: return 'D'
            return 'E'

    def save(self, *args, **kwargs):
        # Calculate grades
        self.first_language_paper_1_grade = self.get_grade(self.first_language_paper_1)
        self.first_language_paper_2_grade = self.get_grade(self.first_language_paper_2)
        self.english_grade = self.get_grade(self.english, is_80_point=True)
        self.hindi_gk_grade = self.get_grade(self.hindi_gk)
        self.social_science_grade = self.get_grade(self.social_science, is_80_point=True)
        self.physics_grade = self.get_grade(self.physics)
        self.chemistry_grade = self.get_grade(self.chemistry)
        self.biology_grade = self.get_grade(self.biology)
        self.mathematics_grade = self.get_grade(self.mathematics, is_80_point=True)
        self.information_technology_grade = self.get_grade(self.information_technology)
        
        # Check if all grades are D+ or above
        grades = [
            self.first_language_paper_1_grade, self.first_language_paper_2_grade,
            self.english_grade, self.hindi_gk_grade, self.social_science_grade,
            self.physics_grade, self.chemistry_grade, self.biology_grade,
            self.mathematics_grade, self.information_technology_grade
        ]
        
        passing_grades = {'A+', 'A', 'B+', 'B', 'C+', 'C', 'D+'}
        if all(g in passing_grades for g in grades):
            self.overall_result = 'EHS'
        else:
            self.overall_result = 'NHS'
            
        super().save(*args, **kwargs)

    def __str__(self):
        return f"Result of {self.student.name}"
