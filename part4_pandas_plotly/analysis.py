"""
Задание 4. Анализ данных (Pandas + Plotly). Датасет: Titanic (Kaggle, файл train.csv)."""
import sys
import pandas as pd
import plotly.express as px
import plotly.io as pio

pio.templates.default = "plotly_white"
pd.set_option("display.width", 150)
pd.set_option("display.max_columns", 30)

path = sys.argv[1] if len(sys.argv) > 1 else "train.csv"

df = pd.read_csv(path)
print("Размер:", df.shape)
print("\nПервые строки:\n", df.head())
print("\nТипы данных:\n", df.dtypes)
print("\nОписательная статистика (числа):\n", df.describe())
print("\nОписательная статистика (категории):\n", df.describe(exclude="number"))


print("\nПропущенные значения:\n", df.isna().sum()[df.isna().sum() > 0])
df = df.drop(columns=["PassengerId"])
num_cols = df.select_dtypes(include="number").columns
cat_cols = df.select_dtypes(exclude="number").columns
for col in num_cols:
    if df[col].isna().any():
        df[col] = df[col].fillna(df[col].median())
for col in cat_cols:
    if df[col].isna().any():
        df[col] = df[col].fillna(df[col].mode()[0])
print("Пропусков после заполнения:", int(df.isna().sum().sum()))

dups = df.duplicated().sum()
df = df.drop_duplicates()
print(f"Удалено полных дубликатов: {dups}")

corr = df[num_cols].corr()
print("\nМатрица корреляции:\n", corr.round(2))
px.imshow(corr.round(2), text_auto=True, color_continuous_scale="RdBu_r", zmin=-1, zmax=1,
          title="Матрица корреляции числовых признаков").write_html("corr_matrix.html")

df["FamilySize"] = df["SibSp"] + df["Parch"] + 1

group = df.groupby("Pclass")["Fare"].agg(count="count", mean="mean", median="median").round(2)
print("\nСтатистика Fare по классам (Pclass):\n", group)

pivot = df.pivot_table(values="Fare", index="Pclass", columns="Sex", aggfunc="mean").round(2)
print("\nСводная таблица (средний Fare):\n", pivot)

adults = df[df["Age"] >= 18]
top5 = adults.nlargest(5, "Fare")[["Name", "Sex", "Age", "Pclass", "Fare"]]
print("\nТоп-5 взрослых пассажиров по цене билета:\n", top5)

labels = {"Pclass": "Класс билета", "Fare": "Цена билета, £", "Age": "Возраст, лет", "Sex": "Пол"}

bar_data = pivot.reset_index().melt(id_vars="Pclass", var_name="Sex", value_name="Fare")
fig = px.bar(bar_data, x="Pclass", y="Fare", color="Sex", barmode="group", text="Fare",
             labels=labels, title="Средняя цена билета по классам и полу")
fig.update_xaxes(type="category")
fig.update_traces(textposition="outside")
fig.write_html("bar_fare.html")

fig = px.box(df, x="Pclass", y="Fare", color="Pclass", labels=labels,
             title="Распределение цены билета по классам")
fig.update_xaxes(type="category")
fig.update_layout(showlegend=False)
fig.write_html("box_fare.html")

fig = px.scatter(df[df["Fare"] < 300], x="Age", y="Fare", trendline="ols", opacity=0.6,
                 labels=labels, title="Зависимость цены билета от возраста")
fig.write_html("scatter_age_fare.html")

fig = px.imshow(pivot, text_auto=True, color_continuous_scale="Viridis",
                labels=dict(x="Пол", y="Класс билета", color="Ср. цена, £"),
                title="Тепловая карта: средняя цена билета (класс × пол)")
fig.update_yaxes(type="category")
fig.write_html("heatmap_pivot.html")

df.to_csv("titanic_clean.csv", index=False)
print("\nГотово: corr_matrix.html, bar_fare.html, box_fare.html, scatter_age_fare.html, heatmap_pivot.html")
