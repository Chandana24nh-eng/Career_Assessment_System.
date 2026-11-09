#!/usr/bin/env python3
"""
Job Availability Engine for AI Career Coach Bot
Matches user's resume and skills to available job listings
"""
import json
import random
from pathlib import Path
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

class JobAvailabilityEngine:
    def __init__(self):
        """Initialize the job availability engine"""
        self.job_listings = []
        self.vectorizer = TfidfVectorizer(stop_words='english', max_features=1000)
        self._load_sample_job_listings()

    def _load_sample_job_listings(self):
        """Load sample job listings (in a real implementation, this would connect to a job database)"""
        # Sample job listings data
        self.job_listings = [
            {
                "id": "J001",
                "title": "Senior Full Stack Developer",
                "company": "Tech Innovations Inc.",
                "location": "San Francisco, CA",
                "description": "We are looking for an experienced Full Stack Developer with expertise in React, Node.js, and cloud technologies. The ideal candidate will have 5+ years of experience building scalable web applications.",
                "requirements": ["React", "Node.js", "JavaScript", "AWS", "MongoDB", "Docker"],
                "salary": "$120,000 - $150,000",
                "posted_date": "2025-12-01"
            },
            {
                "id": "J002",
                "title": "Data Scientist",
                "company": "Analytics Pro",
                "location": "New York, NY",
                "description": "Join our data science team to build predictive models and derive insights from large datasets. Experience with Python, machine learning, and statistical analysis required.",
                "requirements": ["Python", "Machine Learning", "Statistics", "Pandas", "Scikit-learn", "SQL"],
                "salary": "$110,000 - $140,000",
                "posted_date": "2025-12-10"
            },
            {
                "id": "J003",
                "title": "Frontend Developer",
                "company": "Creative Web Solutions",
                "location": "Austin, TX",
                "description": "Create beautiful and responsive user interfaces using modern JavaScript frameworks. Experience with React, CSS, and responsive design principles required.",
                "requirements": ["JavaScript", "React", "CSS", "HTML", "Redux", "Webpack"],
                "salary": "$90,000 - $120,000",
                "posted_date": "2025-12-15"
            },
            {
                "id": "J004",
                "title": "DevOps Engineer",
                "company": "Cloud Systems Ltd.",
                "location": "Seattle, WA",
                "description": "Design and implement CI/CD pipelines and cloud infrastructure. Experience with Docker, Kubernetes, and cloud platforms (AWS/GCP) required.",
                "requirements": ["Docker", "Kubernetes", "AWS", "CI/CD", "Terraform", "Linux"],
                "salary": "$115,000 - $145,000",
                "posted_date": "2025-12-05"
            },
            {
                "id": "J005",
                "title": "Backend Developer",
                "company": "ServerStack Co.",
                "location": "Boston, MA",
                "description": "Develop and maintain scalable backend services and APIs. Experience with Python, databases, and distributed systems required.",
                "requirements": ["Python", "SQL", "REST APIs", "Django", "PostgreSQL", "Redis"],
                "salary": "$100,000 - $130,000",
                "posted_date": "2025-12-18"
            }
        ]

    def match_jobs_to_resume(self, resume_data, top_n=5):
        """
        Match available jobs to user's resume

        Args:
            resume_data (dict): Parsed resume data
            top_n (int): Number of top matches to return

        Returns:
            list: Ranked list of matching job opportunities
        """
        # Extract user's skills from resume
        user_skills = self._extract_user_skills(resume_data)

        # Calculate matches for each job
        job_matches = []

        for job in self.job_listings:
            # Calculate skill match score
            skill_match_score = self._calculate_skill_match(user_skills, job["requirements"])

            # Calculate text similarity score (between resume and job description)
            text_similarity_score = self._calculate_text_similarity(
                resume_data.get("raw_text", ""),
                job["description"]
            )

            # Combined score (weighted average)
            combined_score = (skill_match_score * 0.7) + (text_similarity_score * 0.3)

            job_matches.append({
                "job": job,
                "skill_match_score": round(skill_match_score * 100, 2),
                "text_similarity_score": round(text_similarity_score * 100, 2),
                "combined_score": round(combined_score * 100, 2)
            })

        # Sort by combined score and return top N
        job_matches.sort(key=lambda x: x["combined_score"], reverse=True)
        return job_matches[:top_n]

    def _extract_user_skills(self, resume_data):
        """
        Extract user's skills from resume data

        Args:
            resume_data (dict): Parsed resume data

        Returns:
            list: List of user's skills
        """
        skills = []

        # Get skills from parsed resume
        if "skills" in resume_data:
            for category_skills in resume_data["skills"].values():
                if isinstance(category_skills, list):
                    skills.extend([skill.lower() for skill in category_skills])
                else:
                    skills.append(category_skills.lower())

        # Also include skills mentioned in experience and projects
        if "experience" in resume_data:
            for exp in resume_data["experience"]:
                exp_text = exp.get("description", "").lower()
                # Extract potential skills from experience text
                potential_skills = self._extract_skills_from_text(exp_text)
                skills.extend(potential_skills)

        if "projects" in resume_data:
            for project in resume_data["projects"]:
                proj_text = project.get("description", "").lower()
                # Extract potential skills from project text
                potential_skills = self._extract_skills_from_text(proj_text)
                skills.extend(potential_skills)

        # Remove duplicates and return
        return list(set(skills))

    def _extract_skills_from_text(self, text):
        """
        Extract potential skills from text

        Args:
            text (str): Text to extract skills from

        Returns:
            list: Potential skills found in text
        """
        # This is a simplified approach - in a real implementation, you'd use NLP techniques
        common_skills = [
            "python", "java", "javascript", "react", "node.js", "sql", "docker", "aws",
            "machine learning", "data science", "html", "css", "django", "flask",
            "kubernetes", "terraform", "git", "linux", "mongodb", "postgresql"
        ]

        found_skills = []
        for skill in common_skills:
            if skill in text:
                found_skills.append(skill)

        return found_skills

    def _calculate_skill_match(self, user_skills, job_requirements):
        """
        Calculate skill match score between user and job requirements

        Args:
            user_skills (list): User's skills
            job_requirements (list): Job requirements

        Returns:
            float: Skill match score (0-1)
        """
        if not job_requirements:
            return 0.5  # Neutral score if no requirements specified

        matched_skills = 0
        for req_skill in job_requirements:
            req_skill_lower = req_skill.lower()
            # Check for direct match or partial match
            for user_skill in user_skills:
                if (req_skill_lower == user_skill or
                    req_skill_lower in user_skill or
                    user_skill in req_skill_lower):
                    matched_skills += 1
                    break

        return matched_skills / len(job_requirements)

    def _calculate_text_similarity(self, resume_text, job_description):
        """
        Calculate text similarity between resume and job description

        Args:
            resume_text (str): User's resume text
            job_description (str): Job description text

        Returns:
            float: Text similarity score (0-1)
        """
        if not resume_text or not job_description:
            return 0.5  # Neutral score if missing text

        try:
            # Vectorize both texts
            vectors = self.vectorizer.fit_transform([resume_text.lower(), job_description.lower()])

            # Calculate cosine similarity
            similarity = cosine_similarity(vectors[0], vectors[1])[0][0]

            return float(similarity)
        except Exception as e:
            print(f"Error calculating text similarity: {e}")
            return 0.5  # Neutral score on error

def main():
    """Main function for testing"""
    engine = JobAvailabilityEngine()

    # Example resume data
    sample_resume = {
        "raw_text": "Experienced software developer with skills in Python, JavaScript, React, and Node.js. Worked on full-stack web applications and cloud deployments.",
        "skills": {
            "Programming Languages": ["Python", "JavaScript"],
            "Web Technologies": ["React", "Node.js", "HTML", "CSS"],
            "Cloud & DevOps": ["AWS", "Docker"]
        },
        "experience": [
            {
                "position": "Software Developer",
                "description": "Developed web applications using React and Node.js. Deployed applications on AWS with Docker containers."
            }
        ],
        "projects": [
            {
                "title": "E-commerce Platform",
                "description": "Built a full-stack e-commerce solution using React, Node.js, and MongoDB. Deployed on AWS with Docker."
            }
        ]
    }

    matching_jobs = engine.match_jobs_to_resume(sample_resume, top_n=3)

    print("Top Job Matches:")
    for i, match in enumerate(matching_jobs, 1):
        job = match["job"]
        print(f"\n{i}. {job['title']} at {job['company']}")
        print(f"   Location: {job['location']}")
        print(f"   Salary: {job['salary']}")
        print(f"   Match Score: {match['combined_score']}%")
        print(f"   Skill Match: {match['skill_match_score']}%")
        print(f"   Description: {job['description'][:100]}...")

if __name__ == "__main__":
    main()