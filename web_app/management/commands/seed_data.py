"""
Management command: python manage.py seed_data
Creates demo data matching the MUT fee statement in the source HTML.
"""
from django.core.management.base import BaseCommand
from django.utils import timezone
from datetime import date
from web_app.models import (
    School, Department, Programme, Student, Unit, Grade, FeeTransaction
)


class Command(BaseCommand):
    help = 'Seed demo data matching the MUT source portal'

    def handle(self, *args, **options):
        self.stdout.write('Seeding data...')

        # ── School / Department / Programme ──
        school, _ = School.objects.get_or_create(
            name='SCHOOL OF COMPUTING AND INFORMATION TECHNOLOGY'
        )
        dept, _ = Department.objects.get_or_create(
            name='DEPARTMENT OF INFORMATION TECHNOLOGY',
            defaults={'school': school}
        )
        prog, _ = Programme.objects.get_or_create(
            name='BACHELOR OF SCIENCE IN INFORMATION TECHNOLOGY',
            defaults={'department': dept, 'duration_years': 4}
        )

        # ── Student ──
        student, created = Student.objects.get_or_create(
            reg_no='SC211/0530/2022',
            defaults={
                'first_name': 'Ongabi Ongera',
                'last_name': 'Stephen',
                'email': 'ongabi@students.mut.ac.ke',
                'phone': '0712284093',
                'admission_year': 2022,
                'year_of_study': 4,
                'semester': 2,
                'student_type': 'GSSP',
                'programme': prog,
            }
        )
        if created:
            student.set_password('123456')
            student.save()
            self.stdout.write(f'  Created student: {student.reg_no}  password: 123456')
        else:
            self.stdout.write(f'  Student already exists: {student.reg_no}')

        # ── Units ──
        unit_data = [
            ('ITC 101', 'Introduction to Computing', 1, 1),
            ('ITC 102', 'Mathematics for Computing', 1, 1),
            ('ITC 103', 'Communication Skills', 1, 1),
            ('ITC 201', 'Data Structures & Algorithms', 2, 1),
            ('ITC 202', 'Database Systems', 2, 1),
            ('ITC 203', 'Operating Systems', 2, 1),
            ('ITC 301', 'Software Engineering', 3, 1),
            ('ITC 302', 'Computer Networks', 3, 1),
            ('ITC 303', 'Web Technologies', 3, 2),
            ('ITC 401', 'Information Security', 4, 1),
            ('ITC 402', 'Mobile Application Development', 4, 1),
            ('ITC 403', 'Cloud Computing', 4, 2),
        ]
        units = {}
        for code, name, yr, sem in unit_data:
            u, _ = Unit.objects.get_or_create(
                code=code, programme=prog,
                defaults={'name': name, 'year': yr, 'semester': sem}
            )
            units[code] = u

        # ── Grades ──
        grade_data = [
            ('ITC 101', 28, 45, '2022/2023', 1),
            ('ITC 102', 25, 42, '2022/2023', 1),
            ('ITC 103', 30, 48, '2022/2023', 1),
            ('ITC 201', 27, 43, '2022/2023', 2),
            ('ITC 202', 24, 41, '2022/2023', 2),
            ('ITC 203', 26, 44, '2022/2023', 2),
            ('ITC 301', 28, 46, '2023/2024', 1),
            ('ITC 302', 25, 40, '2023/2024', 1),
            ('ITC 303', 30, 47, '2023/2024', 2),
            ('ITC 401', 27, 44, '2024/2025', 1),
            ('ITC 402', 29, 46, '2024/2025', 1),
        ]
        for code, cat, exam, yr, sem in grade_data:
            Grade.objects.get_or_create(
                student=student, unit=units[code],
                academic_year=yr, semester=sem,
                defaults={'cat_score': cat, 'exam_score': exam}
            )
        self.stdout.write(f'  Created {len(grade_data)} grade records')

        # ── Fee Transactions (exact data from source HTML) ──
        FeeTransaction.objects.filter(student=student).delete()

        txns = [
            # SEMESTER IV 2021/2022
            (date(2022, 8, 5), '159477', 'M-PESA PAYBILL', '', 'CREDIT', 15800, -15800, '2021/2022', 4),
            # SEMESTER 1 2022/2023
            (date(2022, 8, 24), '160951', 'CO-OPERATIVE FEES COLLECTION', '', 'CREDIT', 27470, -43270, '2022/2023', 1),
            (date(2022, 8, 29), 'SFI82932', 'STANDARD INVOICE', '', 'DEBIT', 31470, -11800, '2022/2023', 1),
            (date(2022, 8, 29), 'SIA23191', 'INVOICE ADJUSTMENT', 'Accommodation/Hostel Fees', 'DEBIT', 15800, 4000, '2022/2023', 1),
            (date(2022, 9, 8), '166232', 'M-PESA PAYBILL', '', 'CREDIT', 4000, 0, '2022/2023', 1),
            # SEMESTER 2 2022/2023
            (date(2023, 1, 5), 'SFI90801', 'STANDARD INVOICE', '', 'DEBIT', 28870, 28870, '2022/2023', 2),
            (date(2023, 1, 9), '181751', 'M-PESA PAYBILL', '', 'CREDIT', 28870, 0, '2022/2023', 2),
            # SEMESTER 1 2023/2024
            (date(2023, 8, 28), 'SFI95354', 'STANDARD INVOICE', '', 'DEBIT', 31870, 31870, '2023/2024', 1),
            (date(2023, 8, 29), '201688', 'EQUITY FEES COLLECTION ACCOUNT', '', 'CREDIT', 31870, 0, '2023/2024', 1),
            (date(2023, 12, 8), 'H80587', 'HELB 005239- UNDERGRADUATE LOAN- 219618', 'HELB 005239- UNDERGRADUATE LOAN- 219618', 'CREDIT', 4000, -4000, '2023/2024', 1),
            # SEMESTER 2 2023/2024
            (date(2024, 1, 2), 'SFI106447', 'STANDARD INVOICE', '', 'DEBIT', 30370, 26370, '2023/2024', 2),
            (date(2024, 1, 12), '223364', 'EQUITY FEES COLLECTION ACCOUNT', '', 'CREDIT', 11370, 15000, '2023/2024', 2),
            (date(2024, 1, 31), 'H86079', 'HELB 005376- DEGREE LOAN- 225927', 'HELB 005376- DEGREE LOAN- 225927', 'CREDIT', 4000, 11000, '2023/2024', 2),
            (date(2024, 2, 8), '227170', 'EQUITY FEES COLLECTION ACCOUNT', '', 'CREDIT', 11000, 0, '2023/2024', 2),
            (date(2024, 3, 7), 'C89492', 'NYALI CONSTITUENCY- 229493', 'NYALI CONSTITUENCY- 229493', 'CREDIT', 10000, -10000, '2023/2024', 2),
            (date(2024, 4, 9), 'C91666', 'BOBASI CONSTITUENCY -235775', 'BOBASI CONSTITUENCY -235775', 'CREDIT', 10000, -20000, '2023/2024', 2),
            # SEMESTER 3 2023/2024
            (date(2024, 5, 9), 'SIA34742', 'INVOICE ADJUSTMENT', 'Window stay', 'DEBIT', 250, -19750, '2023/2024', 3),
            # SEMESTER 1 2024/2025
            (date(2024, 8, 29), 'SFI116785', 'STANDARD INVOICE', '', 'DEBIT', 30370, 10620, '2024/2025', 1),
            (date(2024, 9, 3), '253183', 'EQUITY FEES COLLECTION ACCOUNT', '', 'CREDIT', 6620, 4000, '2024/2025', 1),
            (date(2024, 9, 10), 'H100402', 'HELB BATCH 005784- DEGREE LOAN- 256940', 'HELB BATCH 005784- DEGREE LOAN- 256940', 'CREDIT', 4000, 0, '2024/2025', 1),
            # SEMESTER 2 2024/2025
            (date(2025, 1, 13), 'SFI126328', 'STANDARD INVOICE', '', 'DEBIT', 30370, 30370, '2024/2025', 2),
            (date(2025, 1, 15), '319421', 'EQUITY FEES COLLECTION ACCOUNT', '', 'CREDIT', 6000, 24370, '2024/2025', 2),
            (date(2025, 1, 15), 'H113588', 'HELB-006008- DEGREE LOAN- 318050', 'HELB-006008- DEGREE LOAN- 318050', 'CREDIT', 4000, 20370, '2024/2025', 2),
            (date(2025, 2, 5), '330679', 'EQUITY FEES COLLECTION ACCOUNT', '', 'CREDIT', 10000, 10370, '2024/2025', 2),
            (date(2025, 3, 3), '342920', 'KENYA COMMERCIAL BANK FEES', '', 'CREDIT', 10000, 370, '2024/2025', 2),
            (date(2025, 3, 31), '357910', 'CO-OPERATIVE FEES COLLECTION', '', 'CREDIT', 370, 0, '2024/2025', 2),
            # SEMESTER 3 2024/2025
            (date(2025, 8, 6), 'C130486', 'BOBASI CDF - 374259', 'BOBASI CDF - 374259', 'CREDIT', 10000, -10000, '2024/2025', 3),
            (date(2025, 8, 6), 'H129396', 'HELB BATCH 6356- DEGREE LOAN- 374469', 'HELB BATCH 6356- DEGREE LOAN- 374469', 'CREDIT', 4000, -14000, '2024/2025', 3),
            # SEMESTER 1 2025/2026
            (date(2025, 8, 25), 'SFI137901', 'STANDARD INVOICE', '', 'DEBIT', 29870, 15870, '2025/2026', 1),
            (date(2025, 9, 17), 'C138401', 'KISAUNI NGCDF-392925', 'KISAUNI NGCDF-392925', 'CREDIT', 10000, 5870, '2025/2026', 1),
            (date(2025, 9, 19), '400695', 'KENYA COMMERCIAL BANK FEES', '', 'CREDIT', 7480, -1610, '2025/2026', 1),
            # SEMESTER 2 2025/2026
            (date(2026, 1, 2), 'SFI145839', 'STANDARD INVOICE', '', 'DEBIT', 26870, 25260, '2025/2026', 2),
            (date(2026, 1, 25), '469681', 'EQUITY FEES COLLECTION ACCOUNT', '', 'CREDIT', 6000, 19260, '2025/2026', 2),
        ]

        for d, ref, desc, note, ttype, amt, bal, yr, sem in txns:
            FeeTransaction.objects.create(
                student=student, date=d, reference=ref,
                description=desc, note=note,
                transaction_type=ttype, amount=amt,
                balance=bal, academic_year=yr, semester=sem
            )
        self.stdout.write(f'  Created {len(txns)} fee transactions')

        self.stdout.write(self.style.SUCCESS(
            '\n✓ Seeding complete!\n'
            '  Login → Reg No: SC211/0530/2022  |  Password: 123456\n'
        ))