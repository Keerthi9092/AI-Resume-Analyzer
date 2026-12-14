import unittest
from analyzer import extract_skills, analyze_resume


class AnalyzerTests(unittest.TestCase):
    def test_extract_skills(self):
        text = "Built APIs using Python, Flask, MySQL and scikit-learn."
        skills = extract_skills(text)
        self.assertIn("python", skills)
        self.assertIn("flask", skills)
        self.assertIn("mysql", skills)

    def test_match_report(self):
        resume = "Python developer with Flask, SQL and Git experience. Built a web project."
        job = "We need a Python developer with Flask, SQL, AWS and Docker skills."
        report = analyze_resume(resume, job)
        self.assertIn("python", report["matched_skills"])
        self.assertIn("aws", report["missing_skills"])
        self.assertGreaterEqual(report["match_score"], 0)
        self.assertLessEqual(report["match_score"], 100)


if __name__ == "__main__":
    unittest.main()
