#!/usr/bin/env python3
"""
Resume Parser Service for AI Career Coach Bot
Extracts structured information from resumes (PDF/text) including skills, experience, education, and projects
"""
import re
import json
from pathlib import Path
import PyPDF2
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class ResumeParser:
    def __init__(self):
        """Initialize the resume parser"""
        self.skills_keywords = {
            # Technical Skills
            "Programming Languages": [
                "python", "java", "javascript", "c++", "c#", "ruby", "php", "go", "rust", "swift",
                "kotlin", "scala", "r", "matlab", "typescript", "dart", "perl", "shell"
            ],
            "Web Technologies": [
                "html", "css", "react", "angular", "vue", "node.js", "express", "django", "flask",
                "spring", "asp.net", "bootstrap", "jquery", "ajax", "rest", "api", "graphql"
            ],
            "Databases": [
                "sql", "mysql", "postgresql", "mongodb", "redis", "oracle", "sqlite", "firebase",
                "elasticsearch", "cassandra", "dynamodb"
            ],
            "Cloud & DevOps": [
                "aws", "azure", "gcp", "docker", "kubernetes", "jenkins", "git", "github", "gitlab",
                "ci/cd", "terraform", "ansible", "puppet", "chef", "openshift"
            ],
            "Data Science & ML": [
                "pandas", "numpy", "scikit-learn", "tensorflow", "pytorch", "keras", "matplotlib",
                "seaborn", "jupyter", "spark", "hadoop", "tableau", "power bi"
            ],
            "Mobile Development": [
                "android", "ios", "flutter", "react native", "xamarin", "swiftui", "kotlin multiplatform"
            ],
            # Non-Technical Skills
            "Leadership": [
                "leadership", "team lead", "manager", "supervisor", "mentor", "coach", "director"
            ],
            "Communication": [
                "communication", "presentation", "public speaking", "writing", "documentation"
            ],
            "Project Management": [
                "project management", "agile", "scrum", "kanban", "waterfall", "pmo", "pmp"
            ],
            "Problem Solving": [
                "problem solving", "analytical", "critical thinking", "troubleshooting", "debugging"
            ]
        }

    def parse_resume_text(self, resume_text):
        """
        Parse resume text and extract structured information

        Args:
            resume_text (str): The raw text content of the resume

        Returns:
            dict: Structured resume information
        """
        # Normalize text
        normalized_text = self._normalize_text(resume_text)

        # Extract sections
        sections = self._extract_sections(normalized_text)

        # Extract skills
        skills = self._extract_skills(normalized_text)

        # Extract experience
        experience = self._extract_experience(sections.get('experience', ''))

        # Extract education
        education = self._extract_education(sections.get('education', ''))

        # Extract projects
        projects = self._extract_projects(sections.get('projects', ''))

        return {
            'raw_text': resume_text,
            'skills': skills,
            'experience': experience,
            'education': education,
            'projects': projects,
            'sections': list(sections.keys())
        }

    def parse_pdf_resume(self, pdf_path):
        """
        Parse PDF resume and extract structured information

        Args:
            pdf_path (str): Path to the PDF resume file

        Returns:
            dict: Structured resume information
        """
        try:
            # Extract text from PDF
            with open(pdf_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                text = ""
                for page in pdf_reader.pages:
                    text += page.extract_text() + "\n"

            return self.parse_resume_text(text)
        except Exception as e:
            print(f"Error parsing PDF resume: {e}")
            return {
                'error': f"Failed to parse PDF: {str(e)}",
                'skills': {},
                'experience': [],
                'education': [],
                'projects': []
            }

    def _normalize_text(self, text):
        """Normalize text for processing"""
        # Convert to lowercase
        text = text.lower()
        # Remove extra whitespace
        text = re.sub(r'\s+', ' ', text)
        # Remove special characters but keep alphanumeric and spaces
        text = re.sub(r'[^a-zA-Z0-9\s\-.,]', ' ', text)
        return text.strip()

    def _extract_sections(self, text):
        """Extract common resume sections"""
        sections = {}

        # Common section headers
        section_patterns = {
            'summary': r'(summary|objective|profile)',
            'experience': r'(experience|work history|employment)',
            'education': r'(education|academic)',
            'skills': r'(skills|technical skills|competencies)',
            'projects': r'(projects|portfolio)',
            'certifications': r'(certifications|certificates)',
            'languages': r'(languages)'
        }

        # Split text into lines for easier processing
        lines = text.split('\n')

        current_section = None
        section_content = {}

        for line in lines:
            line = line.strip()
            if not line:
                continue

            # Check if this line is a section header
            is_header = False
            for section_name, pattern in section_patterns.items():
                if re.search(pattern, line, re.IGNORECASE):
                    current_section = section_name
                    section_content[current_section] = []
                    is_header = True
                    break

            # If it's not a header and we're in a section, add to content
            if current_section and not is_header:
                section_content[current_section].append(line)

        # Convert lists back to strings
        for section_name, content_lines in section_content.items():
            sections[section_name] = '\n'.join(content_lines)

        return sections

    def _extract_skills(self, text):
        """Extract skills from resume text"""
        skills_found = {}

        # Look for each skill category
        for category, keywords in self.skills_keywords.items():
            found_skills = []
            for keyword in keywords:
                # Look for the keyword in the text
                if re.search(r'\b' + re.escape(keyword) + r'\b', text):
                    found_skills.append(keyword)

            if found_skills:
                skills_found[category] = found_skills

        # Also extract skills from a dedicated skills section
        skills_section_match = re.search(r'skills.*?(?:experience|education|projects|$)', text, re.DOTALL | re.IGNORECASE)
        if skills_section_match:
            skills_text = skills_section_match.group(0)
            # Extract individual skills (assuming they're separated by commas, newlines, or bullets)
            potential_skills = re.split(r'[,;\n•●○■▪–—]', skills_text)
            additional_skills = []
            for skill in potential_skills:
                skill = skill.strip()
                if skill and len(skill) > 2 and skill not in additional_skills:
                    # Only add if it's not already captured
                    category_found = False
                    for cat_skills in skills_found.values():
                        if skill.lower() in [s.lower() for s in cat_skills]:
                            category_found = True
                            break
                    if not category_found:
                        additional_skills.append(skill)

            if additional_skills:
                skills_found['Additional Skills'] = additional_skills

        return skills_found

    def _extract_experience(self, experience_text):
        """Extract work experience information"""
        experiences = []

        if not experience_text:
            return experiences

        # Look for job entries (typically have company names, dates, positions)
        # This is a simplified approach - in a real implementation, you'd use more sophisticated NLP
        job_pattern = r'(.*?)\s*(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)\s*\d{2,4}'
        job_matches = re.finditer(job_pattern, experience_text, re.IGNORECASE)

        for match in job_matches:
            job_entry = match.group(0)
            # Extract position (often comes before the date)
            position_match = re.search(r'^(.*?)(?:\s*-|\s*at)?\s*(?:jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec)', job_entry, re.IGNORECASE)
            position = position_match.group(1).strip() if position_match else "Position not specified"

            experiences.append({
                'position': position,
                'description': job_entry
            })

        # If no structured matches found, return the whole text as one experience
        if not experiences and experience_text.strip():
            experiences.append({
                'position': 'Experience',
                'description': experience_text.strip()
            })

        return experiences

    def _extract_education(self, education_text):
        """Extract education information"""
        educations = []

        if not education_text:
            return educations

        # Look for degree patterns
        degree_patterns = [
            r'bachelor.*?[,\n]',
            r'master.*?[,\n]',
            r'phd.*?[,\n]',
            r'associate.*?[,\n]',
            r'diploma.*?[,\n]'
        ]

        for pattern in degree_patterns:
            matches = re.finditer(pattern, education_text, re.IGNORECASE)
            for match in matches:
                educations.append({
                    'degree': match.group(0).strip().rstrip(','),
                    'details': education_text
                })
                break  # Just take the first match for simplicity

        # If no degree found, return the whole text
        if not educations and education_text.strip():
            educations.append({
                'degree': 'Education',
                'details': education_text.strip()
            })

        return educations

    def _extract_projects(self, projects_text):
        """Extract project information"""
        projects = []

        if not projects_text:
            return projects

        # Split by common project delimiters
        project_entries = re.split(r'\n\s*\n|\n-{3,}\n', projects_text)

        for entry in project_entries:
            entry = entry.strip()
            if entry:
                # Extract project title (first line or bold text)
                lines = entry.split('\n')
                title = lines[0] if lines else "Project"

                projects.append({
                    'title': title,
                    'description': entry
                })

        return projects

def main():
    """Main function for testing"""
    parser = ResumeParser()

    # Example usage with sample text
    sample_resume = """
    John Doe
    Software Engineer

    Skills:
    Python, JavaScript, React, Node.js, SQL, Docker, AWS

    Experience:
    Senior Software Engineer at Tech Corp (2020-Present)
    - Developed web applications using React and Node.js
    - Implemented CI/CD pipelines with Docker and Jenkins
    - Managed cloud infrastructure on AWS

    Education:
    Bachelor of Science in Computer Science
    University of Technology (2016-2020)

    Projects:
    E-commerce Platform
    - Built a full-stack e-commerce solution using React and Node.js
    - Integrated payment processing and inventory management

    Task Management App
    - Developed a React-based task management application
    - Implemented real-time updates using WebSockets
    """

    parsed_resume = parser.parse_resume_text(sample_resume)

    print("Parsed Resume:")
    print(json.dumps(parsed_resume, indent=2))

if __name__ == "__main__":
    main()