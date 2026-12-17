
import re
from difflib import SequenceMatcher


class PlagiarismDetector:

    def normalize_code(self, code):
        code = re.sub(r'#.*', '', code)
        code = re.sub(r'\s+', '', code)
        return code.lower()

    def calculate_similarity(self, code1, code2):
        code1 = self.normalize_code(code1)
        code2 = self.normalize_code(code2)

        if not code1 and not code2:
            return 100.0

        if not code1 or not code2:
            return 0.0

        similarity = SequenceMatcher(
            None, code1, code2
        ).ratio()

        return round(similarity * 100, 2)

    def check_plagiarism(self, submitted_code, existing_codes):
        results = []

        for user_id, existing_code in existing_codes.items():
            similarity = self.calculate_similarity(
                submitted_code,
                existing_code
            )

            results.append({
                "user_id": user_id,
                "similarity": similarity,
                "plagiarism_detected": similarity >= 80
            })

        return results


if __name__ == "__main__":

    detector = PlagiarismDetector()

    submitted_code = """
    def add(a, b):
        return a + b
    """

    existing_codes = {
        "user101": """
        def add(a, b):
            return a + b
        """,
        "user102": """
        def multiply(a, b):
            return a * b
        """
    }

    results = detector.check_plagiarism(
        submitted_code,
        existing_codes
    )

    for result in results:
        print(result)
