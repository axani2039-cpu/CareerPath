# 🎓 Student Career Recommendation System

A rule-based system built with **Prolog** and **Python** that recommends a career path to a student and builds a personalized learning roadmap.

## ✨ Features

- 👤 Student profile: interests, skills, courses and projects
- 🧭 Ranked career recommendations with a match score
- 📊 Skill gap analysis and progress tracking
- 🗺️ Learning roadmap ordered by prerequisites
- 📚 Suggested courses and projects for each missing skill

## 💼 Career Paths

| Career | Required Skills |
|---|---|
| Software Engineer | Programming, Data Structures, Algorithms, Databases, Web Development |
| Data Scientist | Python, Statistics, Mathematics, Data Analysis, Machine Learning |
| Cybersecurity Specialist | Networking, Linux, Programming, Cryptography, Ethical Hacking |
| AI Engineer | Python, Mathematics, Statistics, Machine Learning, Deep Learning |

## 🧮 Match Score

| Factor | Weight |
|---|---|
| Matching interests | 50% |
| Direct skills | 35% |
| Courses and projects | 15% |

## 🛠️ Tech Stack

- **SWI-Prolog:** knowledge base and reasoning
- **PySwip:** Python to Prolog bridge
- **Streamlit:** web interface
- **Tkinter:** desktop interface

## 📁 Project Structure

```
├── app.py                      # Web interface
├── gui.py                      # Desktop interface
├── prolog_bridge.py            # Python and Prolog connection
├── knowledge_base.pl           # Careers, skills, courses, projects
├── studentprofile.pl           # Student data
├── career_recommendation.pl    # Recommendation rules
├── skill_gap_roadmap.pl        # Skill gap and roadmap rules
├── requirements.txt            # Python packages
└── packages.txt                # System packages for deployment
```

## 🚀 Getting Started

1. Install [SWI-Prolog](https://www.swi-prolog.org/download/stable).

2. Clone the repository and install the packages:

```bash
git clone https://github.com/axani2039-cpu/CareerPath.git
cd CareerPath
pip install -r requirements.txt
```

3. Run the web app:

```bash
streamlit run app.py
```

Or run the desktop app:

```bash
python gui.py
```
