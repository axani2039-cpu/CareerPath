from pathlib import Path
import re

from pyswip import Prolog


# ==========================================
# CUSTOM ERRORS
# ==========================================

class PrologError(Exception):
    pass


class ValidationError(Exception):
    pass


# ==========================================
# STUDENT VALIDATION
# ==========================================

def validate_student(student):

    if not isinstance(student, dict):
        raise ValidationError("Invalid student information.")

    name = str(student.get("name", "")).strip()

    if not name:
        raise ValidationError("Please enter your name.")

    year = str(student.get("year", ""))

    if year not in ["1", "2", "3", "4", "5"]:
        raise ValidationError("Invalid academic year.")

    list_fields = [
        "interests",
        "skills",
        "courses",
        "projects"
    ]

    for field in list_fields:

        if not isinstance(student.get(field, []), list):
            raise ValidationError(
                f"{field} must be a list."
            )

        for item in student.get(field, []):

            if not isinstance(item, str):
                raise ValidationError(
                    f"Invalid value in {field}."
                )

            if not re.fullmatch(r"[a-zA-Z0-9_]+", item):
                raise ValidationError(
                    f"Invalid value: {item}"
                )

    student["name"] = name

    return student


# ==========================================
# PROLOG BRIDGE
# ==========================================

class PrologBridge:

    STUDENT_ID = "current_student"

    def __init__(self):

        self.prolog = Prolog()

        base_path = Path(__file__).resolve().parent

        knowledge_base = base_path / "knowledge_base.pl"
        profile_file = base_path / "studentprofile.pl"
        recommendation_file = base_path / "career_recommendation.pl"
        roadmap_file = base_path / "skill_gap_roadmap.pl"

        for path in (
            knowledge_base,
            profile_file,
            recommendation_file,
            roadmap_file
        ):
            if not path.exists():
                raise PrologError(f"{path.name} was not found.")

        try:
            self.prolog.consult(str(knowledge_base))
            self.prolog.consult(str(profile_file))
            self.prolog.consult(str(recommendation_file))
            self.prolog.consult(str(roadmap_file))

        except Exception as error:
            raise PrologError(
                f"Could not load Prolog files: {error}"
            )

    # ======================================
    # QUERY HELPERS
    # ======================================

    def _query(self, query):

        try:
            return list(self.prolog.query(query))

        except Exception as error:
            raise PrologError(
                f"Prolog query failed: {error}"
            )

    def _safe_query(self, query):

        try:
            return list(self.prolog.query(query))

        except Exception:
            return []

    def _text(self, value):

        return str(value)

    def _list(self, value):

        if value is None:
            return []

        return [
            self._text(item)
            for item in value
        ]

    # ======================================
    # CATALOG
    # ======================================

    def catalog(self):

        careers = [
            self._text(result["Career"])
            for result in self._query(
                "career(Career)"
            )
        ]

        descriptions = {}

        for career in careers:

            results = self._query(
                f"career_description({career}, Description)"
            )

            if results:
                descriptions[career] = self._text(
                    results[0]["Description"]
                )

        interests = sorted(set(
            self._text(result["Interest"])
            for result in self._query(
                "career_interest(_, Interest)"
            )
        ))

        career_skills = {}

        for career in careers:

            career_skills[career] = [
                self._text(result["Skill"])
                for result in self._query(
                    f"required_skill({career}, Skill)"
                )
            ]

        courses = [
            (
                self._text(result["Course"]),
                self._text(result["Skill"])
            )
            for result in self._query(
                "course(Course, Skill)"
            )
        ]

        projects = [
            (
                self._text(result["Project"]),
                self._text(result["Skill"])
            )
            for result in self._query(
                "project(Project, Skill)"
            )
        ]

        skills = set()

        for career_skills_list in career_skills.values():
            skills.update(career_skills_list)

        for course, skill in courses:
            skills.add(skill)

        for project, skill in projects:
            skills.add(skill)

        for result in self._safe_query(
            "prerequisites(Skill, _)"
        ):
            skills.add(self._text(result["Skill"]))

        return {
            "careers": careers,
            "career_descriptions": descriptions,
            "interests": interests,
            "career_skills": career_skills,
            "skills": sorted(skills),
            "courses": courses,
            "projects": projects
        }

    # ======================================
    # LOAD STUDENT DATA (studentprofile.pl)
    # ======================================

    @staticmethod
    def _quote(value):

        text = str(value).replace("\\", "\\\\").replace("'", "\\'")

        return f"'{text}'"

    def _load_student(self, student):

        student = validate_student(student)
        sid = self.STUDENT_ID

        self._query(f"delete_student({sid})")

        self._query(
            f"add_student({sid}, {self._quote(student['name'])}, "
            f"{student['year']}, {self._quote(student.get('major', ''))})"
        )

        for field, predicate in (
            ("interests", "add_interest"),
            ("skills", "add_skill"),
            ("courses", "add_completed_courses"),
            ("projects", "add_completed_projects"),
        ):
            for item in student.get(field, []):
                self._query(f"{predicate}({sid}, {item})")

    # ======================================
    # CAREER RECOMMENDATIONS (career_recommendation.pl)
    # ======================================

    def recommend(self, student):

        self._load_student(student)

        # One result row per career, already ranked by Prolog
        rows = self._query(
            f"ranked_careers({self.STUDENT_ID}, Sorted), "
            "member(_-r(Career, Score, Percent, Shared), Sorted)"
        )

        return [
            {
                "career": self._text(row["Career"]),
                "score": round(float(row["Score"]), 2),
                "percent": int(row["Percent"]),
                "shared": self._list(row["Shared"])
            }
            for row in rows
        ]

    # ======================================
    # BUILD LEARNING ROADMAP
    # ======================================

    def roadmap(self, student, career):

        self._load_student(student)

        student_id = self.STUDENT_ID

        # Get progress information
        progress_results = self._query(
            f"skill_progress({student_id}, {career}, Have, Missing, Percentage)"
        )

        if not progress_results:
            raise PrologError(
                "Could not calculate student progress."
            )

        progress = progress_results[0]

        have = self._list(progress["Have"])
        missing = self._list(progress["Missing"])
        percent = int(progress["Percentage"])

        # Get ordered roadmap
        roadmap_results = self._query(
            f"roadmap({student_id}, {career}, Ordered)"
        )

        ordered_skills = (
            self._list(roadmap_results[0]["Ordered"])
            if roadmap_results else []
        )

        steps = []

        for index, skill in enumerate(ordered_skills, start=1):

            # Get prerequisites
            prereq_results = self._safe_query(
                f"skill_prerequisites({skill}, Prerequisites)"
            )

            prereqs = (
                self._list(prereq_results[0]["Prerequisites"])
                if prereq_results else []
            )

            # Get related courses
            course_results = self._safe_query(
                f"course(Course, {skill})"
            )

            courses = [
                self._text(result["Course"])
                for result in course_results
            ]

            # Get related projects
            project_results = self._safe_query(
                f"project(Project, {skill})"
            )

            projects = [
                self._text(result["Project"])
                for result in project_results
            ]

            # Check whether the skill can be learned now
            ready_results = self._safe_query(
                f"can_learn_now({student_id}, {skill})"
            )

            ready = bool(ready_results)

            steps.append({
                "n": index,
                "skill": skill,
                "prereqs": prereqs,
                "courses": courses,
                "projects": projects,
                "ready": ready
            })

        return {
            "percent": percent,
            "done_count": len(have),
            "total": len(have) + len(missing),
            "have": have,
            "missing": missing,
            "steps": steps
        }