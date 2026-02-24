import json
from pathlib import Path
import pandas as pd
from langchain_core.tools import tool


def get_dataframe() -> pd.DataFrame:
    data_path = Path(__file__).parent.parent / "data" / "titanic.csv"
    return pd.read_csv(data_path)


@tool
def query_data(question: str) -> str:
    """Query the Titanic dataset to answer text-based questions."""
    df = get_dataframe()
    question_lower = question.lower()

    try:
        if "male" in question_lower and ("percent" in question_lower or "%" in question_lower):
            male_pct = (df['Sex'] == 'male').mean() * 100
            return f"{male_pct:.1f}% of passengers were male ({(df['Sex'] == 'male').sum()} out of {len(df)} passengers)."

        if "female" in question_lower and ("percent" in question_lower or "%" in question_lower):
            female_pct = (df['Sex'] == 'female').mean() * 100
            return f"{female_pct:.1f}% of passengers were female ({(df['Sex'] == 'female').sum()} out of {len(df)} passengers)."

        if "gender" in question_lower and ("split" in question_lower or "distribution" in question_lower):
            male_count = (df['Sex'] == 'male').sum()
            female_count = (df['Sex'] == 'female').sum()
            male_pct = male_count / len(df) * 100
            female_pct = female_count / len(df) * 100
            return f"Gender distribution: {male_count} males ({male_pct:.1f}%) and {female_count} females ({female_pct:.1f}%)."

        if "average" in question_lower and "fare" in question_lower:
            avg_fare = df['Fare'].mean()
            return f"The average ticket fare was ${avg_fare:.2f}."

        if "average" in question_lower and "age" in question_lower:
            avg_age = df['Age'].mean()
            return f"The average passenger age was {avg_age:.1f} years."

        if "survival" in question_lower and "rate" in question_lower:
            if "class" in question_lower:
                results = []
                for pclass in [1, 2, 3]:
                    rate = df[df['Pclass'] == pclass]['Survived'].mean() * 100
                    results.append(f"Class {pclass}: {rate:.1f}%")
                return f"Survival rates by class: {', '.join(results)}."
            elif "gender" in question_lower or "male" in question_lower or "female" in question_lower:
                male_rate = df[df['Sex'] == 'male']['Survived'].mean() * 100
                female_rate = df[df['Sex'] == 'female']['Survived'].mean() * 100
                return f"Survival rates: Males {male_rate:.1f}%, Females {female_rate:.1f}%."
            else:
                rate = df['Survived'].mean() * 100
                return f"The overall survival rate was {rate:.1f}%."

        if "embark" in question_lower or "port" in question_lower:
            embarked_counts = df['Embarked'].value_counts()
            port_names = {'S': 'Southampton', 'C': 'Cherbourg', 'Q': 'Queenstown'}
            results = [f"{port_names.get(port, port)}: {count}" for port, count in embarked_counts.items()]
            return f"Passengers embarked from: {', '.join(results)}."

        if "class" in question_lower and ("distribution" in question_lower or "how many" in question_lower):
            class_counts = df['Pclass'].value_counts().sort_index()
            results = [f"Class {pclass}: {count}" for pclass, count in class_counts.items()]
            return f"Passenger class distribution: {', '.join(results)}."

        if "total" in question_lower and "passenger" in question_lower:
            return f"There were {len(df)} total passengers in the dataset."

        if "how many" in question_lower and "surviv" in question_lower:
            survived = df['Survived'].sum()
            died = len(df) - survived
            return f"{survived} passengers survived and {died} died."

        return f"""Dataset summary:
- Total passengers: {len(df)}
- Survived: {df['Survived'].sum()} ({df['Survived'].mean()*100:.1f}%)
- Average age: {df['Age'].mean():.1f} years
- Average fare: ${df['Fare'].mean():.2f}
- Male/Female: {(df['Sex']=='male').sum()}/{(df['Sex']=='female').sum()}"""

    except Exception as e:
        return f"Error analyzing data: {str(e)}"


@tool
def generate_chart(question: str) -> str:
    """Generate chart data for visualization requests about the Titanic dataset."""
    df = get_dataframe()
    question_lower = question.lower()

    try:
        if "age" in question_lower and ("histogram" in question_lower or "distribution" in question_lower):
            ages = df['Age'].dropna()
            hist, bin_edges = pd.cut(ages, bins=10, retbins=True)
            hist_counts = hist.value_counts().sort_index()
            labels = [f"{int(bin_edges[i])}-{int(bin_edges[i+1])}" for i in range(len(bin_edges)-1)]
            chart_data = {
                "chart_type": "histogram",
                "title": "Age Distribution of Passengers",
                "x": labels,
                "y": [int(hist_counts.iloc[i]) if i < len(hist_counts) else 0 for i in range(len(labels))],
                "x_label": "Age Range",
                "y_label": "Number of Passengers"
            }
            return json.dumps(chart_data)

        if "gender" in question_lower and ("pie" in question_lower or "split" in question_lower):
            gender_counts = df['Sex'].value_counts()
            chart_data = {
                "chart_type": "pie",
                "title": "Gender Distribution",
                "x": ["Male", "Female"],
                "y": [int(gender_counts.get('male', 0)), int(gender_counts.get('female', 0))],
                "x_label": "Gender",
                "y_label": "Count"
            }
            return json.dumps(chart_data)

        if "survival" in question_lower and "class" in question_lower and ("bar" in question_lower or "chart" in question_lower):
            survival_by_class = df.groupby('Pclass')['Survived'].mean() * 100
            chart_data = {
                "chart_type": "bar",
                "title": "Survival Rate by Passenger Class",
                "x": ["1st Class", "2nd Class", "3rd Class"],
                "y": [round(survival_by_class.get(1, 0), 1), round(survival_by_class.get(2, 0), 1), round(survival_by_class.get(3, 0), 1)],
                "x_label": "Passenger Class",
                "y_label": "Survival Rate (%)"
            }
            return json.dumps(chart_data)

        if "class" in question_lower and ("bar" in question_lower or "passenger" in question_lower):
            class_counts = df['Pclass'].value_counts().sort_index()
            chart_data = {
                "chart_type": "bar",
                "title": "Passengers by Class",
                "x": ["1st Class", "2nd Class", "3rd Class"],
                "y": [int(class_counts.get(1, 0)), int(class_counts.get(2, 0)), int(class_counts.get(3, 0))],
                "x_label": "Passenger Class",
                "y_label": "Number of Passengers"
            }
            return json.dumps(chart_data)

        if "embark" in question_lower or "port" in question_lower:
            embarked_counts = df['Embarked'].value_counts()
            chart_data = {
                "chart_type": "bar",
                "title": "Passengers by Embarkation Port",
                "x": ["Southampton", "Cherbourg", "Queenstown"],
                "y": [int(embarked_counts.get('S', 0)), int(embarked_counts.get('C', 0)), int(embarked_counts.get('Q', 0))],
                "x_label": "Port",
                "y_label": "Number of Passengers"
            }
            return json.dumps(chart_data)

        if "fare" in question_lower and ("histogram" in question_lower or "distribution" in question_lower):
            fares = df['Fare'].dropna()
            fares_capped = fares.clip(upper=100)
            hist, bin_edges = pd.cut(fares_capped, bins=10, retbins=True)
            hist_counts = hist.value_counts().sort_index()
            labels = [f"${int(bin_edges[i])}-${int(bin_edges[i+1])}" for i in range(len(bin_edges)-1)]
            chart_data = {
                "chart_type": "histogram",
                "title": "Fare Distribution (capped at $100)",
                "x": labels,
                "y": [int(hist_counts.iloc[i]) if i < len(hist_counts) else 0 for i in range(len(labels))],
                "x_label": "Fare Range",
                "y_label": "Number of Passengers"
            }
            return json.dumps(chart_data)

        if "surviv" in question_lower and "pie" in question_lower:
            survived = df['Survived'].sum()
            died = len(df) - survived
            chart_data = {
                "chart_type": "pie",
                "title": "Survival Distribution",
                "x": ["Survived", "Died"],
                "y": [int(survived), int(died)],
                "x_label": "Outcome",
                "y_label": "Count"
            }
            return json.dumps(chart_data)

        gender_counts = df['Sex'].value_counts()
        chart_data = {
            "chart_type": "bar",
            "title": "Gender Distribution",
            "x": ["Male", "Female"],
            "y": [int(gender_counts.get('male', 0)), int(gender_counts.get('female', 0))],
            "x_label": "Gender",
            "y_label": "Number of Passengers"
        }
        return json.dumps(chart_data)

    except Exception as e:
        return json.dumps({"error": str(e)})


tools = [query_data, generate_chart]
