"""Задание 2. Аналитика успеваемости (NumPy)."""
import numpy as np

rng = np.random.default_rng(42)

students = np.array([
    "Иванов", "Петров", "Сидоров", "Смирнова", "Кузнецов", "Попова", "Васильев",
    "Соколова", "Михайлов", "Новикова", "Фёдоров", "Морозова", "Волков", "Алексеева",
    "Лебедев", "Семёнова", "Егоров", "Павлова", "Козлов", "Степанова", "Николаев", "Орлова",
])  # 22 студента
subjects = np.array(["Математика", "Физика", "Программирование", "Английский", "История"])

grades = rng.choice([2, 3, 4, 5], size=(len(students), len(subjects)), p=[0.05, 0.25, 0.40, 0.30])

student_avg = grades.mean(axis=1)

order = np.argsort(student_avg)[::-1]
best, worst = order[:3], order[-3:][::-1]

subject_avg = grades.mean(axis=0)
easiest = subjects[subject_avg.argmax()]
hardest = subjects[subject_avg.argmin()]

FUND = 100_000
eligible = (student_avg >= 4.0) & (grades.min(axis=1) > 2)
weights = np.where(eligible, student_avg - 3.0, 0.0)
payout = np.round(FUND * weights / weights.sum(), 2) if weights.sum() > 0 else np.zeros(len(students))

print("Таблица оценок")
print(f"{'Студент':<12}" + "".join(f"{s[:9]:>11}" for s in subjects) + f"{'Средний':>9}")
for name, row, avg in zip(students, grades, student_avg):
    print(f"{name:<12}" + "".join(f"{g:>11}" for g in row) + f"{avg:>9.2f}")

print("\nЛучшие студенты:")
for i in best:
    print(f"  {students[i]}: {student_avg[i]:.2f}")
print("Худшие студенты:")
for i in worst:
    print(f"  {students[i]}: {student_avg[i]:.2f}")

print("\nСредний балл по предметам:")
for s, a in zip(subjects, subject_avg):
    print(f"  {s}: {a:.2f}")
print(f"Самая простая дисциплина: {easiest} ({subject_avg.max():.2f})")
print(f"Самая сложная дисциплина: {hardest} ({subject_avg.min():.2f})")

print(f"\nСтипендиальный фонд: {FUND:,} руб. Получают: {eligible.sum()} чел.")
for i in np.flatnonzero(eligible):
    print(f"  {students[i]}: {payout[i]:.2f} руб.")
print(f"Итого выплачено: {payout.sum():.2f} руб.")
