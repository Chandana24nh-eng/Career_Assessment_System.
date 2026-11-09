import json
import random
import os

# Define comprehensive skill sets for different job categories
technical_skills = {
    "JavaScript": {
        "description": "High-level programming language for web development",
        "job_roles": [
            "Software Engineer", "Frontend Developer", "Full Stack Developer",
            "React Developer", "Angular Developer", "Vue.js Developer",
            "Node.js Developer", "Web Developer", "UI Developer"
        ]
    },
    "Python": {
        "description": "High-level programming language known for its simplicity and versatility",
        "job_roles": [
            "Software Engineer", "Data Scientist", "Machine Learning Engineer",
            "AI Engineer", "Backend Developer", "Full Stack Developer",
            "Python Developer", "Data Engineer", "DevOps Engineer"
        ]
    },
    "Java": {
        "description": "Object-oriented programming language widely used for enterprise applications",
        "job_roles": [
            "Software Engineer", "Java Developer", "Backend Developer",
            "Full Stack Developer", "Android Developer", "Software Architect"
        ]
    },
    "C++": {
        "description": "General-purpose programming language with low-level memory manipulation capabilities",
        "job_roles": [
            "Software Engineer", "Game Developer", "System Programmer",
            "Embedded Systems Engineer", "High-frequency Trader", "Graphics Programmer"
        ]
    },
    "C#": {
        "description": "Modern, object-oriented programming language developed by Microsoft",
        "job_roles": [
            "Software Engineer", ".NET Developer", "Game Developer",
            "Desktop Application Developer", "Web Developer", "Software Architect"
        ]
    },
    "Go": {
        "description": "Open source programming language that makes it easy to build simple, reliable, and efficient software",
        "job_roles": [
            "Software Engineer", "Backend Developer", "DevOps Engineer",
            "Cloud Engineer", "Microservices Developer", "System Programmer"
        ]
    },
    "Ruby": {
        "description": "Dynamic, open source programming language with a focus on simplicity and productivity",
        "job_roles": [
            "Software Engineer", "Ruby Developer", "Web Developer",
            "Backend Developer", "Full Stack Developer", "DevOps Engineer"
        ]
    },
    "PHP": {
        "description": "Popular general-purpose scripting language that is especially suited to web development",
        "job_roles": [
            "Web Developer", "PHP Developer", "Backend Developer",
            "Full Stack Developer", "WordPress Developer", "Web Application Developer"
        ]
    },
    "Swift": {
        "description": "Powerful and intuitive programming language for iOS, iPadOS, macOS, watchOS, and tvOS",
        "job_roles": [
            "iOS Developer", "Mobile App Developer", "Software Engineer",
            "Mac Developer", "Apple Platform Developer", "Mobile Application Developer"
        ]
    },
    "Kotlin": {
        "description": "Cross-platform, statically typed, general-purpose programming language with type inference",
        "job_roles": [
            "Android Developer", "Mobile App Developer", "Software Engineer",
            "Backend Developer", "Full Stack Developer", "Kotlin Developer"
        ]
    },
    "TypeScript": {
        "description": "Typed superset of JavaScript that compiles to plain JavaScript",
        "job_roles": [
            "Frontend Developer", "Full Stack Developer", "Web Developer",
            "Software Engineer", "React Developer", "Angular Developer"
        ]
    },
    "Rust": {
        "description": "Systems programming language that runs blazingly fast, prevents segfaults, and guarantees thread safety",
        "job_roles": [
            "Systems Programmer", "Software Engineer", "Embedded Systems Engineer",
            "Blockchain Developer", "Game Developer", "Performance Engineer"
        ]
    },
    "R": {
        "description": "Programming language and free software environment for statistical computing and graphics",
        "job_roles": [
            "Data Scientist", "Statistician", "Data Analyst",
            "Research Scientist", "Quantitative Analyst", "Bioinformatician"
        ]
    },
    "SQL": {
        "description": "Standard language for storing, manipulating and retrieving data in databases",
        "job_roles": [
            "Database Administrator", "Data Analyst", "Data Engineer",
            "Business Intelligence Analyst", "Backend Developer", "Data Scientist"
        ]
    },
    "HTML": {
        "description": "Standard markup language for documents designed to be displayed in a web browser",
        "job_roles": [
            "Web Developer", "Frontend Developer", "UI Developer",
            "Full Stack Developer", "Web Designer", "Software Engineer"
        ]
    },
    "CSS": {
        "description": "Style sheet language used for describing the presentation of a document written in HTML",
        "job_roles": [
            "Web Developer", "Frontend Developer", "UI Developer",
            "Web Designer", "Full Stack Developer", "UX Designer"
        ]
    },
    "React": {
        "description": "JavaScript library for building user interfaces",
        "job_roles": [
            "Frontend Developer", "React Developer", "Web Developer",
            "Full Stack Developer", "UI Developer", "Software Engineer"
        ]
    },
    "Angular": {
        "description": "Platform for building mobile and desktop web applications",
        "job_roles": [
            "Frontend Developer", "Angular Developer", "Web Developer",
            "Full Stack Developer", "UI Developer", "Software Engineer"
        ]
    },
    "Vue.js": {
        "description": "Progressive framework for building user interfaces",
        "job_roles": [
            "Frontend Developer", "Vue.js Developer", "Web Developer",
            "Full Stack Developer", "UI Developer", "Software Engineer"
        ]
    },
    "Node.js": {
        "description": "JavaScript runtime built on Chrome's V8 JavaScript engine",
        "job_roles": [
            "Backend Developer", "Node.js Developer", "Full Stack Developer",
            "Software Engineer", "API Developer", "Web Developer"
        ]
    },
    "Docker": {
        "description": "Platform for developing, shipping, and running applications in containers",
        "job_roles": [
            "DevOps Engineer", "Site Reliability Engineer", "System Administrator",
            "Cloud Architect", "Software Engineer", "Backend Developer"
        ]
    },
    "Kubernetes": {
        "description": "Open-source container orchestration platform for automating deployment, scaling, and management of containerized applications",
        "job_roles": [
            "DevOps Engineer", "Site Reliability Engineer", "Cloud Architect",
            "System Administrator", "Platform Engineer", "Software Engineer"
        ]
    },
    "AWS": {
        "description": "Comprehensive, evolving cloud computing platform provided by Amazon",
        "job_roles": [
            "Cloud Architect", "DevOps Engineer", "Site Reliability Engineer",
            "System Administrator", "Software Engineer", "Backend Developer"
        ]
    },
    "Azure": {
        "description": "Cloud computing service created by Microsoft for building, testing, deploying, and managing applications and services",
        "job_roles": [
            "Cloud Architect", "DevOps Engineer", "Site Reliability Engineer",
            "System Administrator", "Software Engineer", ".NET Developer"
        ]
    },
    "GCP": {
        "description": "Suite of cloud computing services offered by Google",
        "job_roles": [
            "Cloud Architect", "DevOps Engineer", "Site Reliability Engineer",
            "System Administrator", "Software Engineer", "Data Engineer"
        ]
    },
    "Data Structures": {
        "description": "Fundamental concepts for organizing and storing data efficiently",
        "job_roles": [
            "Software Engineer", "Data Scientist", "Machine Learning Engineer",
            "AI Engineer", "Backend Developer", "Full Stack Developer",
            "Data Engineer", "Research Scientist"
        ]
    },
    "Algorithms": {
        "description": "Step-by-step procedures for solving computational problems",
        "job_roles": [
            "Software Engineer", "Data Scientist", "Machine Learning Engineer",
            "AI Engineer", "Backend Developer", "Full Stack Developer",
            "Data Engineer", "Research Scientist"
        ]
    },
    "Machine Learning": {
        "description": "Field of artificial intelligence that uses statistical techniques to enable machines to improve at tasks with experience",
        "job_roles": [
            "Data Scientist", "Machine Learning Engineer", "AI Engineer",
            "Data Analyst", "Research Scientist", "Data Engineer"
        ]
    },
    "Deep Learning": {
        "description": "Subset of machine learning using neural networks with multiple layers",
        "job_roles": [
            "Data Scientist", "Machine Learning Engineer", "AI Engineer",
            "Computer Vision Engineer", "NLP Engineer", "Research Scientist"
        ]
    },
    "Natural Language Processing": {
        "description": "Field of artificial intelligence that focuses on the interaction between computers and humans through natural language",
        "job_roles": [
            "NLP Engineer", "AI Engineer", "Data Scientist",
            "Machine Learning Engineer", "Research Scientist", "Computational Linguist"
        ]
    },
    "Computer Vision": {
        "description": "Field of artificial intelligence that trains computers to interpret and understand the visual world",
        "job_roles": [
            "Computer Vision Engineer", "AI Engineer", "Data Scientist",
            "Machine Learning Engineer", "Research Scientist", "Robotics Engineer"
        ]
    },
    "Database Management": {
        "description": "System for managing and organizing data in databases",
        "job_roles": [
            "Database Administrator", "Data Engineer", "Backend Developer",
            "Software Engineer", "Data Analyst", "Business Intelligence Analyst"
        ]
    },
    "Cloud Computing": {
        "description": "Delivery of computing services over the internet",
        "job_roles": [
            "Cloud Architect", "DevOps Engineer", "Site Reliability Engineer",
            "System Administrator", "Software Engineer", "Backend Developer"
        ]
    },
    "Cybersecurity": {
        "description": "Practice of protecting systems, networks, and programs from digital attacks",
        "job_roles": [
            "Cybersecurity Analyst", "Security Engineer", "Penetration Tester",
            "Ethical Hacker", "Security Consultant", "IT Auditor"
        ]
    },
    "DevOps": {
        "description": "Set of practices that combines software development and IT operations",
        "job_roles": [
            "DevOps Engineer", "Site Reliability Engineer", "System Administrator",
            "Cloud Architect", "Software Engineer", "Backend Developer"
        ]
    },
    "Git": {
        "description": "Distributed version control system for tracking changes in source code during software development",
        "job_roles": [
            "Software Engineer", "DevOps Engineer", "Full Stack Developer",
            "Backend Developer", "Frontend Developer", "Version Control Specialist"
        ]
    },
    "Linux": {
        "description": "Family of open-source Unix-like operating systems based on the Linux kernel",
        "job_roles": [
            "System Administrator", "DevOps Engineer", "Site Reliability Engineer",
            "Software Engineer", "Backend Developer", "Security Engineer"
        ]
    },
    "Networking": {
        "description": "Practice of connecting computers and other devices to share resources and communicate",
        "job_roles": [
            "Network Engineer", "System Administrator", "Security Engineer",
            "Cloud Architect", "DevOps Engineer", "Network Administrator"
        ]
    },
    "Blockchain": {
        "description": "Decentralized digital ledger technology that records transactions across multiple computers",
        "job_roles": [
            "Blockchain Developer", "Smart Contract Developer", "Cryptocurrency Developer",
            "Software Engineer", "Security Engineer", "Financial Technology Developer"
        ]
    },
    "IoT": {
        "description": "Network of physical objects embedded with sensors, software, and other technologies for connecting and exchanging data",
        "job_roles": [
            "IoT Developer", "Embedded Systems Engineer", "Software Engineer",
            "Hardware Engineer", "Firmware Developer", "Connected Device Developer"
        ]
    },
    "Mobile Development": {
        "description": "Process of creating software applications that run on mobile devices",
        "job_roles": [
            "Mobile App Developer", "iOS Developer", "Android Developer",
            "Cross-platform Developer", "Mobile UI/UX Designer", "Mobile Application Developer"
        ]
    },
    "Web Development": {
        "description": "Creation of websites and web applications that run on the internet",
        "job_roles": [
            "Web Developer", "Frontend Developer", "Backend Developer",
            "Full Stack Developer", "Web Application Developer", "Software Engineer"
        ]
    },
    "UI/UX Design": {
        "description": "Process of enhancing user satisfaction by improving the usability, accessibility, and pleasure provided in the interaction between the user and the product",
        "job_roles": [
            "UI/UX Designer", "Product Designer", "Interaction Designer",
            "User Experience Researcher", "User Interface Designer", "Design Strategist"
        ]
    },
    "Agile Methodology": {
        "description": "Project management approach that emphasizes flexibility, collaboration, and iterative development",
        "job_roles": [
            "Project Manager", "Scrum Master", "Product Manager",
            "Agile Coach", "Software Engineer", "Team Lead"
        ]
    },
    "Scrum": {
        "description": "Framework for managing and completing complex projects using iterative and incremental practices",
        "job_roles": [
            "Scrum Master", "Project Manager", "Product Owner",
            "Agile Coach", "Software Engineer", "Team Lead"
        ]
    },
    "Testing": {
        "description": "Process of evaluating and verifying that a software application or system works as expected",
        "job_roles": [
            "QA Engineer", "Test Automation Engineer", "Software Engineer",
            "Quality Assurance Analyst", "Performance Tester", "Manual Tester"
        ]
    },
    "API Development": {
        "description": "Process of creating interfaces that allow different software applications to communicate with each other",
        "job_roles": [
            "Backend Developer", "API Developer", "Software Engineer",
            "Integration Specialist", "Full Stack Developer", "Microservices Developer"
        ]
    },
    "Microservices": {
        "description": "Architectural style that structures an application as a collection of loosely coupled services",
        "job_roles": [
            "Software Architect", "Backend Developer", "DevOps Engineer",
            "System Designer", "Cloud Architect", "API Developer"
        ]
    },
    "RESTful Services": {
        "description": "Architectural style for designing networked applications using HTTP requests to access and use data",
        "job_roles": [
            "Backend Developer", "API Developer", "Software Engineer",
            "Web Developer", "Full Stack Developer", "Integration Specialist"
        ]
    },
    "GraphQL": {
        "description": "Query language for APIs and a runtime for fulfilling those queries with existing data",
        "job_roles": [
            "Backend Developer", "API Developer", "Software Engineer",
            "Web Developer", "Full Stack Developer", "Frontend Developer"
        ]
    },
    "NoSQL": {
        "description": "Class of database management systems that do not use the traditional relational database model",
        "job_roles": [
            "Database Administrator", "Data Engineer", "Backend Developer",
            "Software Engineer", "Big Data Engineer", "Database Architect"
        ]
    },
    "Big Data": {
        "description": "Field that deals with extremely large data sets that may be analyzed computationally to reveal patterns, trends, and associations",
        "job_roles": [
            "Data Engineer", "Big Data Engineer", "Data Scientist",
            "Data Analyst", "Business Intelligence Analyst", "Hadoop Developer"
        ]
    },
    "Hadoop": {
        "description": "Open-source framework that allows for the distributed processing of large data sets across clusters of computers",
        "job_roles": [
            "Big Data Engineer", "Data Engineer", "Hadoop Developer",
            "Data Scientist", "Data Analyst", "Cluster Administrator"
        ]
    },
    "Spark": {
        "description": "Unified analytics engine for large-scale data processing",
        "job_roles": [
            "Big Data Engineer", "Data Engineer", "Spark Developer",
            "Data Scientist", "Data Analyst", "Analytics Engineer"
        ]
    },
    "Data Warehousing": {
        "description": "Electronic storage system used for reporting and data analysis",
        "job_roles": [
            "Data Warehouse Architect", "Data Engineer", "ETL Developer",
            "Business Intelligence Analyst", "Data Analyst", "Database Administrator"
        ]
    },
    "ETL": {
        "description": "Process of extracting data from various sources, transforming it into a consistent format, and loading it into a target system",
        "job_roles": [
            "ETL Developer", "Data Engineer", "Data Warehouse Architect",
            "Business Intelligence Analyst", "Data Analyst", "Database Administrator"
        ]
    },
    "Business Intelligence": {
        "description": "Technologies, applications, and practices for the collection, integration, analysis, and presentation of business information",
        "job_roles": [
            "Business Intelligence Analyst", "Data Analyst", "BI Developer",
            "Data Scientist", "Business Analyst", "Reporting Analyst"
        ]
    },
    "Data Visualization": {
        "description": "Presentation of data in a graphical or pictorial format to communicate information clearly and efficiently",
        "job_roles": [
            "Data Analyst", "Data Scientist", "Business Intelligence Analyst",
            "Data Visualization Specialist", "BI Developer", "Reporting Analyst"
        ]
    },
    "Statistics": {
        "description": "Branch of mathematics dealing with the collection, analysis, interpretation, presentation, and organization of data",
        "job_roles": [
            "Data Scientist", "Statistician", "Data Analyst",
            "Research Scientist", "Quantitative Analyst", "Market Research Analyst"
        ]
    },
    "Mathematics": {
        "description": "Abstract science of number, quantity, and space",
        "job_roles": [
            "Data Scientist", "Research Scientist", "Quantitative Analyst",
            "Algorithm Engineer", "Machine Learning Engineer", "Cryptographer"
        ]
    },
    "Artificial Intelligence": {
        "description": "Simulation of human intelligence processes by machines, especially computer systems",
        "job_roles": [
            "AI Engineer", "Data Scientist", "Machine Learning Engineer",
            "Research Scientist", "Robotics Engineer", "Computer Vision Engineer"
        ]
    },
    "Robotics": {
        "description": "Interdisciplinary branch of engineering and science that includes mechanical engineering, electrical engineering, computer science, and others",
        "job_roles": [
            "Robotics Engineer", "Software Engineer", "Embedded Systems Engineer",
            "Control Systems Engineer", "Mechatronics Engineer", "Autonomous Systems Engineer"
        ]
    },
    "Embedded Systems": {
        "description": "Integrated computer hardware and software system designed for specific functions within a larger system",
        "job_roles": [
            "Embedded Systems Engineer", "Firmware Developer", "Hardware Engineer",
            "IoT Developer", "Control Systems Engineer", "Real-time Systems Engineer"
        ]
    },
    "Game Development": {
        "description": "Process of making video games including design, development, and release",
        "job_roles": [
            "Game Developer", "Game Designer", "Graphics Programmer",
            "Game Engine Developer", "Unity Developer", "Unreal Engine Developer"
        ]
    },
    "3D Graphics": {
        "description": "Computer graphics that use a three-dimensional representation of geometric data",
        "job_roles": [
            "3D Artist", "Graphics Programmer", "Game Developer",
            "Animation Specialist", "Visual Effects Artist", "Technical Artist"
        ]
    },
    "Animation": {
        "description": "Process of creating the illusion of motion and change by means of the rapid display of a sequence of static images",
        "job_roles": [
            "Animation Specialist", "3D Artist", "Motion Graphics Designer",
            "Character Animator", "Visual Effects Artist", "Technical Animator"
        ]
    },
    "Virtual Reality": {
        "description": "Simulated experience that can be similar to or completely different from the real world",
        "job_roles": [
            "VR Developer", "AR/VR Developer", "Game Developer",
            "3D Artist", "Interaction Designer", "Immersive Experience Developer"
        ]
    },
    "Augmented Reality": {
        "description": "Interactive experience of a real-world environment where the objects that reside in the real world are enhanced by computer-generated perceptual information",
        "job_roles": [
            "AR Developer", "AR/VR Developer", "Mobile App Developer",
            "Game Developer", "Computer Vision Engineer", "Immersive Experience Developer"
        ]
    },
    "System Design": {
        "description": "Process of defining the architecture, components, modules, interfaces, and data for a system to satisfy specified requirements",
        "job_roles": [
            "Software Architect", "System Designer", "Backend Developer",
            "DevOps Engineer", "Cloud Architect", "Technical Lead"
        ]
    },
    "Software Architecture": {
        "description": "Structure of a system and the discipline of creating such structures and systems",
        "job_roles": [
            "Software Architect", "System Designer", "Technical Lead",
            "Senior Software Engineer", "Solution Architect", "Enterprise Architect"
        ]
    },
    "Performance Optimization": {
        "description": "Process of improving the speed, efficiency, and resource usage of software applications",
        "job_roles": [
            "Performance Engineer", "Software Engineer", "Backend Developer",
            "System Administrator", "DevOps Engineer", "Site Reliability Engineer"
        ]
    },
    "Debugging": {
        "description": "Process of finding and resolving defects or problems within a computer program that prevent correct operation",
        "job_roles": [
            "Software Engineer", "Debugging Specialist", "Quality Assurance Engineer",
            "Backend Developer", "Frontend Developer", "Full Stack Developer"
        ]
    },
    "Code Review": {
        "description": "Systematic examination of computer source code to find and fix mistakes overlooked in initial development",
        "job_roles": [
            "Software Engineer", "Senior Developer", "Technical Lead",
            "Code Quality Specialist", "Software Architect", "Team Lead"
        ]
    },
    "Refactoring": {
        "description": "Process of restructuring existing computer code without changing its external behavior",
        "job_roles": [
            "Software Engineer", "Senior Developer", "Technical Lead",
            "Code Quality Specialist", "Software Architect", "Legacy Code Maintainer"
        ]
    },
    "Design Patterns": {
        "description": "General repeatable solution to a commonly occurring problem in software design",
        "job_roles": [
            "Software Engineer", "Software Architect", "Senior Developer",
            "System Designer", "Technical Lead", "Code Quality Specialist"
        ]
    },
    "Software Testing": {
        "description": "Investigation conducted to provide stakeholders with information about the quality of the software product or service",
        "job_roles": [
            "QA Engineer", "Test Automation Engineer", "Software Engineer",
            "Quality Assurance Analyst", "Performance Tester", "Manual Tester"
        ]
    },
    "Test Automation": {
        "description": "Use of software to control the execution of tests and the comparison of actual outcomes with predicted outcomes",
        "job_roles": [
            "Test Automation Engineer", "QA Engineer", "Software Engineer",
            "Quality Assurance Analyst", "DevOps Engineer", "SDET"
        ]
    },
    "CI/CD": {
        "description": "Combined practices of continuous integration and continuous delivery or deployment",
        "job_roles": [
            "DevOps Engineer", "Site Reliability Engineer", "Software Engineer",
            "Build Engineer", "Release Engineer", "Automation Engineer"
        ]
    },
    "Monitoring": {
        "description": "Process of observing and tracking the performance and operation of computer systems and networks",
        "job_roles": [
            "Site Reliability Engineer", "DevOps Engineer", "System Administrator",
            "Monitoring Engineer", "Platform Engineer", "Operations Engineer"
        ]
    },
    "Logging": {
        "description": "Process of recording events that occur during software execution for debugging and monitoring purposes",
        "job_roles": [
            "DevOps Engineer", "Site Reliability Engineer", "Software Engineer",
            "System Administrator", "Platform Engineer", "Observability Engineer"
        ]
    },
    "Security": {
        "description": "Protection of systems, networks, and data from digital attacks and unauthorized access",
        "job_roles": [
            "Security Engineer", "Cybersecurity Analyst", "Information Security Specialist",
            "Penetration Tester", "Security Consultant", "Security Architect"
        ]
    },
    "Encryption": {
        "description": "Process of encoding information so that only authorized parties can access it",
        "job_roles": [
            "Security Engineer", "Cryptographer", "Information Security Specialist",
            "Cybersecurity Analyst", "Security Architect", "Privacy Engineer"
        ]
    },
    "Authentication": {
        "description": "Process of verifying the identity of a user, device, or system",
        "job_roles": [
            "Security Engineer", "Identity and Access Management Specialist", "Software Engineer",
            "System Administrator", "Platform Engineer", "IAM Developer"
        ]
    },
    "Authorization": {
        "description": "Process of giving someone permission to access specific resources or perform certain actions",
        "job_roles": [
            "Security Engineer", "Identity and Access Management Specialist", "Software Engineer",
            "System Administrator", "Platform Engineer", "Access Control Specialist"
        ]
    },
    "Penetration Testing": {
        "description": "Authorized simulated cyberattack on a computer system to evaluate its security",
        "job_roles": [
            "Penetration Tester", "Ethical Hacker", "Security Engineer",
            "Cybersecurity Analyst", "Security Consultant", "Vulnerability Assessor"
        ]
    },
    "Vulnerability Assessment": {
        "description": "Process of identifying, quantifying, and prioritizing vulnerabilities in systems and applications",
        "job_roles": [
            "Security Engineer", "Cybersecurity Analyst", "Vulnerability Assessor",
            "Penetration Tester", "Security Consultant", "Risk Analyst"
        ]
    },
    "Incident Response": {
        "description": "Approach to addressing and managing the aftermath of a security breach or cyberattack",
        "job_roles": [
            "Incident Responder", "Security Engineer", "Cybersecurity Analyst",
            "Security Operations Center Analyst", "Forensic Analyst", "Threat Analyst"
        ]
    },
    "Digital Forensics": {
        "description": "Process of preserving, identifying, extracting, and documenting computer evidence",
        "job_roles": [
            "Forensic Analyst", "Digital Forensics Specialist", "Cybercrime Investigator",
            "Security Engineer", "Incident Responder", "Cybersecurity Analyst"
        ]
    },
    "Compliance": {
        "description": "Process of ensuring that an organization adheres to relevant laws, regulations, guidelines, and specifications",
        "job_roles": [
            "Compliance Analyst", "Security Engineer", "IT Auditor",
            "Risk Analyst", "Regulatory Affairs Specialist", "Privacy Officer"
        ]
    },
    "Risk Management": {
        "description": "Identification, assessment, and prioritization of risks followed by coordinated application of resources to minimize, monitor, and control the probability or impact of unfortunate events",
        "job_roles": [
            "Risk Analyst", "Security Engineer", "Compliance Analyst",
            "IT Auditor", "Risk Management Specialist", "Threat Analyst"
        ]
    },
    "IT Audit": {
        "description": "Examination and evaluation of an organization's information technology infrastructure, policies, and operations",
        "job_roles": [
            "IT Auditor", "Compliance Analyst", "Security Engineer",
            "Risk Analyst", "Internal Auditor", "Information Systems Auditor"
        ]
    },
    "Network Security": {
        "description": "Policies and practices adopted to prevent and monitor unauthorized access, misuse, modification, or denial of a computer network and network-accessible resources",
        "job_roles": [
            "Network Security Engineer", "Security Engineer", "Cybersecurity Analyst",
            "Network Administrator", "Security Consultant", "Infrastructure Security Specialist"
        ]
    },
    "Application Security": {
        "description": "Measures taken throughout the application lifecycle to prevent exceptions in data or code that could allow for attacks",
        "job_roles": [
            "Application Security Engineer", "Security Engineer", "Software Engineer",
            "DevSecOps Engineer", "Security Consultant", "Code Security Specialist"
        ]
    },
    "Cloud Security": {
        "description": "Set of procedures and technology that work to protect cloud computing environments against both external and internal cybersecurity threats",
        "job_roles": [
            "Cloud Security Engineer", "Security Engineer", "Cloud Architect",
            "DevSecOps Engineer", "Security Consultant", "Infrastructure Security Specialist"
        ]
    },
    "Identity Management": {
        "description": "Framework of policies and technologies for ensuring that the right individuals have the appropriate access to technology resources",
        "job_roles": [
            "Identity and Access Management Specialist", "Security Engineer", "System Administrator",
            "Platform Engineer", "IAM Developer", "Access Control Specialist"
        ]
    },
    "Data Protection": {
        "description": "Process of safeguarding important information from corruption, compromise or loss",
        "job_roles": [
            "Data Protection Officer", "Security Engineer", "Privacy Engineer",
            "Compliance Analyst", "Information Security Specialist", "Data Governance Specialist"
        ]
    },
    "Privacy": {
        "description": "Protection of personal data and ensuring that individuals have control over how their personal information is collected and used",
        "job_roles": [
            "Privacy Officer", "Data Protection Officer", "Security Engineer",
            "Compliance Analyst", "Privacy Engineer", "Legal Technology Specialist"
        ]
    },
    "Business Analysis": {
        "description": "Practice of enabling change in an organizational context by defining needs and recommending solutions that deliver value to stakeholders",
        "job_roles": [
            "Business Analyst", "Requirements Analyst", "Process Analyst",
            "Systems Analyst", "Product Manager", "Business Process Consultant"
        ]
    },
    "Requirements Gathering": {
        "description": "Process of determining user expectations for a new or modified product",
        "job_roles": [
            "Business Analyst", "Requirements Analyst", "Systems Analyst",
            "Product Manager", "Software Engineer", "Project Manager"
        ]
    },
    "Process Improvement": {
        "description": "Identification, analysis, and improvement of existing business processes",
        "job_roles": [
            "Process Improvement Specialist", "Business Analyst", "Quality Manager",
            "Operations Manager", "Lean Consultant", "Six Sigma Specialist"
        ]
    },
    "Lean Methodology": {
        "description": "Systematic method for waste minimization within manufacturing systems without sacrificing productivity",
        "job_roles": [
            "Lean Consultant", "Process Improvement Specialist", "Operations Manager",
            "Quality Manager", "Manufacturing Engineer", "Continuous Improvement Manager"
        ]
    },
    "Six Sigma": {
        "description": "Set of techniques and tools for process improvement aimed at eliminating defects",
        "job_roles": [
            "Six Sigma Specialist", "Process Improvement Specialist", "Quality Manager",
            "Operations Manager", "Lean Consultant", "Continuous Improvement Manager"
        ]
    },
    "Quality Assurance": {
        "description": "Way of preventing mistakes or defects in manufactured products and avoiding problems when delivering solutions or services to customers",
        "job_roles": [
            "Quality Assurance Manager", "QA Engineer", "Quality Manager",
            "Process Improvement Specialist", "Compliance Analyst", "Auditor"
        ]
    },
    "Quality Control": {
        "description": "Process of creating the look, feel, and functionality of a product",
        "job_roles": [
            "Product Designer", "UI/UX Designer", "Industrial Designer",
            "Interaction Designer", "Service Designer", "Design Strategist"
        ]
    },
    "User Research": {
        "description": "Study of user behaviors, needs, and motivations through observation techniques, task analysis, and other feedback methodologies",
        "job_roles": [
            "User Researcher", "UX Researcher", "User Experience Researcher",
            "Market Research Analyst", "Behavioral Scientist", "Design Researcher"
        ]
    },
    "Market Research": {
        "description": "Process of gathering information about consumers, competitors, and the industry as a whole to make informed business decisions",
        "job_roles": [
            "Market Research Analyst", "Research Analyst", "Business Analyst",
            "Marketing Specialist", "Competitive Intelligence Analyst", "Consumer Insights Manager"
        ]
    },
    "Competitive Analysis": {
        "description": "Assessment of the strengths and weaknesses of current and potential competitors",
        "job_roles": [
            "Competitive Intelligence Analyst", "Market Research Analyst", "Business Analyst",
            "Strategic Planner", "Marketing Specialist", "Product Manager"
        ]
    },
    "Strategic Planning": {
        "description": "Process of defining strategy and making decisions on allocating resources to pursue this strategy",
        "job_roles": [
            "Strategic Planner", "Business Consultant", "Management Consultant",
            "Strategy Consultant", "Chief Strategy Officer", "Business Analyst"
        ]
    },
    "Business Strategy": {
        "description": "Long-term plan of action designed to achieve a particular goal or set of goals",
        "job_roles": [
            "Strategy Consultant", "Business Consultant", "Management Consultant",
            "Chief Strategy Officer", "Strategic Planner", "Business Development Manager"
        ]
    },
    "Corporate Strategy": {
        "description": "Overall scope and direction of a corporation and the way in which its various business operations work together to achieve particular goals",
        "job_roles": [
            "Corporate Strategist", "Chief Strategy Officer", "Business Development Manager",
            "Mergers and Acquisitions Manager", "Business Consultant", "Management Consultant"
        ]
    },
    "Financial Planning": {
        "description": "Process of estimating the capital needed by a firm and determining its allocation among different assets",
        "job_roles": [
            "Financial Planner", "Financial Analyst", "Budget Manager",
            "Treasury Manager", "Corporate Financial Planner", "Investment Analyst"
        ]
    },
    "Budgeting": {
        "description": "Process of creating a plan to spend money",
        "job_roles": [
            "Budget Manager", "Financial Analyst", "Controller",
            "Finance Manager", "Cost Accountant", "Financial Planner"
        ]
    },
    "Forecasting": {
        "description": "Technique that uses historical data as inputs to make informed estimates about future trends",
        "job_roles": [
            "Forecasting Analyst", "Financial Analyst", "Business Analyst",
            "Data Analyst", "Market Research Analyst", "Planning Manager"
        ]
    },
    "Financial Analysis": {
        "description": "Process of evaluating businesses, projects, budgets, and other finance-related entities to determine their suitability for investment",
        "job_roles": [
            "Financial Analyst", "Investment Analyst", "Risk Analyst",
            "Actuary", "Financial Consultant", "Budget Manager"
        ]
    },
    "Investment Analysis": {
        "description": "Professional asset management service that evaluates different investment opportunities and makes recommendations",
        "job_roles": [
            "Investment Analyst", "Portfolio Manager", "Financial Analyst",
            "Research Analyst", "Investment Advisor", "Wealth Manager"
        ]
    },
    "Risk Assessment": {
        "description": "Systematic process of identifying and analyzing potential hazards that could negatively impact an organization",
        "job_roles": [
            "Risk Analyst", "Risk Manager", "Security Engineer",
            "Compliance Analyst", "Insurance Underwriter", "Threat Analyst"
        ]
    },
    "Insurance": {
        "description": "Contract between an individual or entity and an insurance company that protects the insured from losses",
        "job_roles": [
            "Insurance Underwriter", "Claims Adjuster", "Actuary",
            "Risk Analyst", "Insurance Specialist", "Underwriting Manager"
        ]
    },
    "Actuarial Science": {
        "description": "Discipline that assesses financial risks in the insurance and finance industries using mathematics, statistics, and financial theory",
        "job_roles": [
            "Actuary", "Actuarial Analyst", "Risk Analyst",
            "Insurance Underwriter", "Financial Analyst", "Quantitative Analyst"
        ]
    },
    "Quantitative Analysis": {
        "description": "Process of using mathematical and statistical modeling, measurement, and research to understand behavior",
        "job_roles": [
            "Quantitative Analyst", "Data Scientist", "Financial Analyst",
            "Risk Analyst", "Research Scientist", "Algorithmic Trader"
        ]
    },
    "Algorithmic Trading": {
        "description": "Process of using computers programmed to follow a defined set of instructions for placing a trade in order to generate profits at a speed and frequency that is impossible for a human trader",
        "job_roles": [
            "Algorithmic Trader", "Quantitative Analyst", "Financial Engineer",
            "High-frequency Trader", "Software Engineer", "Risk Analyst"
        ]
    },
    "High-frequency Trading": {
        "description": "Method of trading that uses powerful computers to transact a large number of orders at extremely high speeds",
        "job_roles": [
            "High-frequency Trader", "Algorithmic Trader", "Quantitative Analyst",
            "C++ Developer", "Financial Engineer", "Risk Analyst"
        ]
    },
    "Portfolio Management": {
        "description": "Art and science of making decisions about investment mix and policy, matching investments to objectives, asset allocation for individuals and institutions, and balancing risk against performance",
        "job_roles": [
            "Portfolio Manager", "Wealth Manager", "Investment Advisor",
            "Financial Advisor", "Asset Manager", "Fund Manager"
        ]
    },
    "Wealth Management": {
        "description": "Investment advisory discipline that combines other financial services to address the needs of affluent clients",
        "job_roles": [
            "Wealth Manager", "Financial Advisor", "Portfolio Manager",
            "Investment Advisor", "Private Banker", "Relationship Manager"
        ]
    },
    "Mergers and Acquisitions": {
        "description": "Aspects of corporate finance, management, and strategy that deal with buying, selling, dividing, and combining different companies",
        "job_roles": [
            "M&A Analyst", "Investment Banker", "Corporate Development Manager",
            "Business Development Manager", "Financial Analyst", "Due Diligence Specialist"
        ]
    },
    "Due Diligence": {
        "description": "Process of investigation and evaluation of a business or person prior to signing a contract, or an act with a certain standard of care",
        "job_roles": [
            "Due Diligence Specialist", "M&A Analyst", "Investment Banker",
            "Corporate Development Manager", "Financial Analyst", "Legal Analyst"
        ]
    },
    "Corporate Finance": {
        "description": "Area of finance dealing with the sources of funding and the capital structure of corporations",
        "job_roles": [
            "Corporate Financial Analyst", "Treasury Manager", "Financial Planner",
            "Controller", "CFO", "Financial Manager"
        ]
    },
    "Treasury Management": {
        "description": "Process of managing a company's holdings, with the ultimate goal of managing the firm's liquidity and mitigating financial risk",
        "job_roles": [
            "Treasury Manager", "Treasury Analyst", "Corporate Financial Analyst",
            "Cash Manager", "Financial Manager", "Risk Manager"
        ]
    },
    "Accounting": {
        "description": "Process of recording financial transactions pertaining to a business",
        "job_roles": [
            "Accountant", "Financial Accountant", "Management Accountant",
            "Cost Accountant", "Tax Accountant", "Auditor"
        ]
    },
    "Taxation": {
        "description": "System of government revenue based on the value of property, income, and transactions",
        "job_roles": [
            "Tax Accountant", "Tax Advisor", "Tax Consultant",
            "Tax Manager", "Compliance Analyst", "Financial Analyst"
        ]
    },
    "Auditing": {
        "description": "Examination and verification of a company's financial records and processes",
        "job_roles": [
            "Auditor", "Internal Auditor", "External Auditor",
            "Government Auditor", "Compliance Auditor", "Financial Analyst"
        ]
    },
    "Financial Reporting": {
        "description": "Process of producing statements that disclose an organization's financial status to management, investors, and government authorities",
        "job_roles": [
            "Financial Reporting Analyst", "Accountant", "Financial Accountant",
            "Controller", "Financial Manager", "Compliance Analyst"
        ]
    },
    "Regulatory Compliance": {
        "description": "Process of ensuring that a firm adheres to relevant laws, regulations, guidelines, and specifications",
        "job_roles": [
            "Compliance Analyst", "Regulatory Affairs Specialist", "Risk Analyst",
            "Legal Analyst", "IT Auditor", "Privacy Officer"
        ]
    },
    "Legal": {
        "description": "System of rules that are created and enforced through social or governmental institutions to regulate behavior",
        "job_roles": [
            "Legal Analyst", "Paralegal", "Legal Assistant",
            "Corporate Counsel", "Compliance Analyst", "Regulatory Affairs Specialist"
        ]
    },
    "Contract Management": {
        "description": "Process of systematically and efficiently managing contract creation, execution, and analysis",
        "job_roles": [
            "Contract Manager", "Legal Analyst", "Procurement Specialist",
            "Vendor Manager", "Compliance Analyst", "Business Analyst"
        ]
    },
    "Procurement": {
        "description": "Process of finding, agreeing terms, and acquiring goods, services, or works from an external source",
        "job_roles": [
            "Procurement Specialist", "Buyer", "Sourcing Specialist",
            "Purchasing Manager", "Supply Chain Manager", "Vendor Manager"
        ]
    },
    "Supply Chain Management": {
        "description": "Management of the flow of goods and services and includes all processes that transform raw materials into final products",
        "job_roles": [
            "Supply Chain Manager", "Logistics Manager", "Operations Manager",
            "Procurement Specialist", "Inventory Manager", "Distribution Manager"
        ]
    },
    "Logistics": {
        "description": "Management of the flow of things between the point of origin and the point of consumption",
        "job_roles": [
            "Logistics Manager", "Supply Chain Manager", "Transportation Manager",
            "Distribution Manager", "Warehouse Manager", "Fleet Manager"
        ]
    },
    "Inventory Management": {
        "description": "Process of ordering, storing, and using a company's inventory",
        "job_roles": [
            "Inventory Manager", "Supply Chain Manager", "Warehouse Manager",
            "Operations Manager", "Procurement Specialist", "Demand Planner"
        ]
    },
    "Operations Management": {
        "description": "Administration of business practices to create the highest level of efficiency possible within an organization",
        "job_roles": [
            "Operations Manager", "Operations Analyst", "Process Improvement Specialist",
            "Supply Chain Manager", "Quality Manager", "Production Manager"
        ]
    },
    "Production Management": {
        "description": "Process of planning, organizing, coordinating, and controlling the production operations of an organization",
        "job_roles": [
            "Production Manager", "Manufacturing Manager", "Operations Manager",
            "Plant Manager", "Process Engineer", "Quality Manager"
        ]
    },
    "Manufacturing": {
        "description": "Production of goods through the use of labor, machines, tools, and chemical or biological processing",
        "job_roles": [
            "Manufacturing Engineer", "Production Manager", "Process Engineer",
            "Quality Engineer", "Plant Manager", "Industrial Engineer"
        ]
    },
    "Quality Management": {
        "description": "Act of overseeing all activities and tasks needed to maintain a desired level of excellence",
        "job_roles": [
            "Quality Manager", "Quality Assurance Manager", "Quality Control Manager",
            "Process Improvement Specialist", "Compliance Analyst", "Auditor"
        ]
    },
    "Industrial Engineering": {
        "description": "Branch of engineering that concerns the optimization of complex processes, systems, or organizations",
        "job_roles": [
            "Industrial Engineer", "Process Engineer", "Manufacturing Engineer",
            "Systems Engineer", "Operations Research Analyst", "Production Engineer"
        ]
    },
    "Systems Engineering": {
        "description": "Interdisciplinary field of engineering that focuses on how to design and manage complex engineering systems over their life cycles",
        "job_roles": [
            "Systems Engineer", "Systems Architect", "Integration Engineer",
            "Technical Lead", "Project Engineer", "Systems Analyst"
        ]
    },
    "Project Engineering": {
        "description": "Process of managing engineering projects to ensure they are completed on time, within budget, and to the required quality standards",
        "job_roles": [
            "Project Engineer", "Project Manager", "Engineering Manager",
            "Construction Manager", "Technical Project Manager", "Program Manager"
        ]
    },
    "Construction Management": {
        "description": "Professional service that uses specialized project management techniques to oversee the planning, design, and construction of a project",
        "job_roles": [
            "Construction Manager", "Project Manager", "Site Manager",
            "Construction Engineer", "Building Engineer", "Facilities Manager"
        ]
    },
    "Facilities Management": {
        "description": "Coordinated management of people, place, process, and technology within an organization",
        "job_roles": [
            "Facilities Manager", "Building Engineer", "Property Manager",
            "Maintenance Manager", "Space Planner", "Operations Manager"
        ]
    },
    "Maintenance Management": {
        "description": "Process of managing the maintenance of equipment and facilities to ensure optimal performance and longevity",
        "job_roles": [
            "Maintenance Manager", "Maintenance Engineer", "Facilities Manager",
            "Plant Manager", "Reliability Engineer", "Operations Manager"
        ]
    },
    "Reliability Engineering": {
        "description": "Engineering discipline that deals with the study of the reliability of systems and engineering processes",
        "job_roles": [
            "Reliability Engineer", "Maintenance Engineer", "Systems Engineer",
            "Quality Engineer", "Process Engineer", "Safety Engineer"
        ]
    },
    "Safety Engineering": {
        "description": "Engineering discipline that ensures that engineered systems provide acceptable levels of safety",
        "job_roles": [
            "Safety Engineer", "Occupational Health and Safety Specialist", "Process Safety Engineer",
            "Environmental Health and Safety Specialist", "Risk Analyst", "Compliance Analyst"
        ]
    },
    "Environmental Engineering": {
        "description": "Branch of engineering that uses the principles of biology, chemistry, and soil science to develop solutions to environmental problems",
        "job_roles": [
            "Environmental Engineer", "Environmental Health and Safety Specialist", "Sustainability Specialist",
            "Water Resources Engineer", "Air Quality Engineer", "Waste Management Engineer"
        ]
    },
    "Sustainability": {
        "description": "Ability to exist constantly without depleting natural resources or causing ecological damage",
        "job_roles": [
            "Sustainability Specialist", "Environmental Engineer", "Corporate Social Responsibility Manager",
            "Energy Manager", "Green Building Specialist", "Climate Change Analyst"
        ]
    },
    "Energy Management": {
        "description": "Process of monitoring, controlling, and conserving energy in a building, organization, or system",
        "job_roles": [
            "Energy Manager", "Energy Engineer", "Sustainability Specialist",
            "Facilities Manager", "Operations Manager", "Environmental Engineer"
        ]
    },
    "Renewable Energy": {
        "description": "Energy that is collected from renewable resources that are naturally replenished on a human timescale",
        "job_roles": [
            "Renewable Energy Engineer", "Energy Engineer", "Solar Engineer",
            "Wind Energy Engineer", "Energy Systems Engineer", "Sustainability Specialist"
        ]
    },
    "Telecommunications": {
        "description": "Exchange of information over significant distances by electronic means",
        "job_roles": [
            "Telecommunications Engineer", "Network Engineer", "RF Engineer",
            "Systems Engineer", "Communications Engineer", "Wireless Engineer"
        ]
    },
    "Signal Processing": {
        "description": "Analysis, interpretation, and manipulation of signals such as sound, images, and scientific measurements",
        "job_roles": [
            "Signal Processing Engineer", "DSP Engineer", "Audio Engineer",
            "Image Processing Engineer", "Communications Engineer", "Research Scientist"
        ]
    },
    "Control Systems": {
        "description": "Devices or sets of devices that manage, command, direct, or regulate the behavior of other devices or systems",
        "job_roles": [
            "Control Systems Engineer", "Automation Engineer", "Process Control Engineer",
            "Systems Engineer", "Instrumentation Engineer", "Industrial Engineer"
        ]
    },
    "Instrumentation": {
        "description": "Science of measurement and control of process variables within a production or manufacturing area",
        "job_roles": [
            "Instrumentation Engineer", "Control Systems Engineer", "Process Engineer",
            "Automation Engineer", "Systems Engineer", "Measurement Engineer"
        ]
    },
    "Automation": {
        "description": "Technology that reduces human intervention in processes by using machines, computer software, and other technologies",
        "job_roles": [
            "Automation Engineer", "Control Systems Engineer", "Process Engineer",
            "Industrial Engineer", "Systems Engineer", "Robotics Engineer"
        ]
    },
    "Process Engineering": {
        "description": "Engineering discipline that deals with the design, operation, control, and optimization of chemical, physical, and biological processes",
        "job_roles": [
            "Process Engineer", "Chemical Engineer", "Manufacturing Engineer",
            "Process Safety Engineer", "Production Engineer", "Operations Engineer"
        ]
    },
    "Chemical Engineering": {
        "description": "Branch of engineering that deals with the technology of large-scale chemical production and the manufacture of products through chemical processes",
        "job_roles": [
            "Chemical Engineer", "Process Engineer", "Process Safety Engineer",
            "Production Engineer", "Research Engineer", "Plant Engineer"
        ]
    },
    "Biotechnology": {
        "description": "Use of living systems and organisms to develop or make products",
        "job_roles": [
            "Biotechnologist", "Biochemical Engineer", "Research Scientist",
            "Bioprocess Engineer", "Genetic Engineer", "Pharmaceutical Engineer"
        ]
    },
    "Pharmaceuticals": {
        "description": "Branch of medicine that deals with the preparation, uses, effects, and modes of action of drugs",
        "job_roles": [
            "Pharmaceutical Engineer", "Process Engineer", "Quality Assurance Manager",
            "Regulatory Affairs Specialist", "Validation Engineer", "Drug Development Scientist"
        ]
    },
    "Medical Devices": {
        "description": "Instruments, apparatus, appliances, software, materials, or other articles intended to be used, alone or in combination, for human beings for one or more specific medical purposes",
        "job_roles": [
            "Medical Device Engineer", "Biomedical Engineer", "Design Engineer",
            "Quality Engineer", "Regulatory Affairs Specialist", "Validation Engineer"
        ]
    },
    "Biomedical Engineering": {
        "description": "Application of engineering principles and design concepts to medicine and biology for healthcare purposes",
        "job_roles": [
            "Biomedical Engineer", "Medical Device Engineer", "Clinical Engineer",
            "Research Engineer", "Systems Engineer", "Product Development Engineer"
        ]
    },
    "Clinical Research": {
        "description": "Branch of healthcare science that determines the safety and effectiveness of medications, devices, diagnostic products, and treatment regimens intended for human use",
        "job_roles": [
            "Clinical Research Coordinator", "Clinical Data Manager", "Clinical Research Associate",
            "Clinical Project Manager", "Data Manager", "Regulatory Affairs Specialist"
        ]
    },
    "Healthcare Management": {
        "description": "Profession that provides leadership and direction to organizations that deliver personal health services",
        "job_roles": [
            "Healthcare Administrator", "Hospital Administrator", "Clinic Manager",
            "Healthcare Manager", "Medical Practice Manager", "Health Information Manager"
        ]
    },
    "Health Information Management": {
        "description": "Profession that focuses on the management of health information and delivery of healthcare services",
        "job_roles": [
            "Health Information Manager", "Medical Records Technician", "Health Data Analyst",
            "Clinical Informatics Specialist", "Health Information Technician", "Data Governance Specialist"
        ]
    },
    "Public Health": {
        "description": "Science and art of preventing disease, prolonging life, and promoting health through organized efforts and informed choices of society, organizations, public and private communities, and individuals",
        "job_roles": [
            "Public Health Specialist", "Epidemiologist", "Biostatistician",
            "Health Policy Analyst", "Community Health Worker", "Environmental Health Specialist"
        ]
    },
    "Epidemiology": {
        "description": "Study of the distribution and determinants of health-related states or events in specified populations",
        "job_roles": [
            "Epidemiologist", "Research Scientist", "Public Health Specialist",
            "Biostatistician", "Disease Surveillance Officer", "Health Data Analyst"
        ]
    },
    "Biostatistics": {
        "description": "Application of statistics to a wide range of topics in biology",
        "job_roles": [
            "Biostatistician", "Statistical Analyst", "Data Scientist",
            "Research Scientist", "Epidemiologist", "Quantitative Analyst"
        ]
    },
    "Genomics": {
        "description": "Study of the structure, function, evolution, mapping, and editing of genomes",
        "job_roles": [
            "Genomics Analyst", "Bioinformatics Specialist", "Computational Biologist",
            "Research Scientist", "Genetic Engineer", "Data Scientist"
        ]
    },
    "Bioinformatics": {
        "description": "Interdisciplinary field that develops methods and software tools for understanding biological data, especially when the data sets are large and complex",
        "job_roles": [
            "Bioinformatics Specialist", "Computational Biologist", "Data Scientist",
            "Genomics Analyst", "Research Scientist", "Algorithm Developer"
        ]
    },
    "Computational Biology": {
        "description": "Field of biology that uses computational methods to study biological systems",
        "job_roles": [
            "Computational Biologist", "Bioinformatics Specialist", "Research Scientist",
            "Data Scientist", "Algorithm Developer", "Systems Biologist"
        ]
    },
    "Agricultural Science": {
        "description": "Broad multidisciplinary field of biology that encompasses the parts of exact, natural, economic, and social sciences",
        "job_roles": [
            "Agricultural Scientist", "Agronomist", "Crop Scientist",
            "Soil Scientist", "Plant Breeder", "Agricultural Engineer"
        ]
    },
    "Food Science": {
        "description": "Study of food properties and production, combining aspects of chemistry, biology, and engineering",
        "job_roles": [
            "Food Scientist", "Food Technologist", "Quality Assurance Manager",
            "Product Development Scientist", "Research Scientist", "Food Safety Specialist"
        ]
    },
    "Nutrition": {
        "description": "Study of nutrients in food and how the body uses them",
        "job_roles": [
            "Nutritionist", "Dietitian", "Clinical Nutritionist",
            "Public Health Nutritionist", "Sports Nutritionist", "Research Scientist"
        ]
    },
    "Exercise Science": {
        "description": "Study of the acute responses and chronic adaptations to exercise",
        "job_roles": [
            "Exercise Physiologist", "Sports Scientist", "Fitness Researcher",
            "Clinical Exercise Physiologist", "Research Scientist", "Performance Analyst"
        ]
    },
    "Sports Science": {
        "description": "Study of how the healthy human body works during exercise, and how sport and physical activity promote health",
        "job_roles": [
            "Sports Scientist", "Exercise Physiologist", "Performance Analyst",
            "Sports Biomechanist", "Sports Nutritionist", "Strength and Conditioning Coach"
        ]
    },
    "Kinesiology": {
        "description": "Scientific study of human or non-human body movement",
        "job_roles": [
            "Kinesiologist", "Exercise Physiologist", "Sports Scientist",
            "Physical Therapist", "Occupational Therapist", "Biomechanist"
        ]
    },
    "Physical Therapy": {
        "description": "Healthcare profession that assesses and treats individuals with health problems resulting from injury or disease",
        "job_roles": [
            "Physical Therapist", "Clinical Specialist", "Rehabilitation Specialist",
            "Sports Physical Therapist", "Pediatric Physical Therapist", "Geriatric Physical Therapist"
        ]
    },
    "Occupational Therapy": {
        "description": "Healthcare profession that helps people with injuries, illnesses, or disabilities develop, recover, improve, and maintain the skills needed for daily living and working",
        "job_roles": [
            "Occupational Therapist", "Clinical Specialist", "Rehabilitation Specialist",
            "Pediatric Occupational Therapist", "Geriatric Occupational Therapist", "Hand Therapist"
        ]
    },
    "Speech Therapy": {
        "description": "Treatment for communication disorders and swallowing problems",
        "job_roles": [
            "Speech-Language Pathologist", "Speech Therapist", "Clinical Specialist",
            "Pediatric Speech Therapist", "Adult Speech Therapist", "Swallowing Disorders Specialist"
        ]
    },
    "Audiology": {
        "description": "Branch of science that studies hearing, balance, and related disorders",
        "job_roles": [
            "Audiologist", "Clinical Audiologist", "Hearing Aid Specialist",
            "Pediatric Audiologist", "Veterinary Audiologist", "Research Audiologist"
        ]
    },
    "Mental Health": {
        "description": "State of well-being in which an individual realizes his or her own abilities, can cope with the normal stresses of life, can work productively, and is able to make a contribution to his or her community",
        "job_roles": [
            "Mental Health Counselor", "Clinical Psychologist", "Psychiatrist",
            "Therapist", "Social Worker", "Behavioral Health Specialist"
        ]
    },
    "Psychology": {
        "description": "Scientific study of the mind and behavior",
        "job_roles": [
            "Psychologist", "Clinical Psychologist", "Research Psychologist",
            "Industrial Psychologist", "Organizational Psychologist", "Forensic Psychologist"
        ]
    },
    "Social Work": {
        "description": "Professional and academic discipline that concerns itself with individuals, families, groups, and communities in an effort to enhance social functioning and overall well-being",
        "job_roles": [
            "Social Worker", "Clinical Social Worker", "Medical Social Worker",
            "School Social Worker", "Child and Family Social Worker", "Mental Health Social Worker"
        ]
    },
    "Counseling": {
        "description": "Professional relationship that empowers diverse individuals, families, and groups to accomplish mental health, wellness, education, and career goals",
        "job_roles": [
            "Counselor", "Mental Health Counselor", "School Counselor",
            "Career Counselor", "Substance Abuse Counselor", "Marriage and Family Therapist"
        ]
    },
    "Education": {
        "description": "Process of facilitating learning, or the acquisition of knowledge, skills, values, beliefs, and habits",
        "job_roles": [
            "Teacher", "Professor", "Educational Administrator",
            "Curriculum Developer", "Instructional Designer", "Educational Technology Specialist"
        ]
    },
    "Curriculum Development": {
        "description": "Process of improving the quality of education by identifying, developing, implementing, and evaluating the workable set of curriculum/instructional materials",
        "job_roles": [
            "Curriculum Developer", "Instructional Designer", "Educational Administrator",
            "Learning Experience Designer", "Training Coordinator", "Educational Consultant"
        ]
    },
    "Instructional Design": {
        "description": "Systematic process of designing, developing, and delivering instructional materials and experiences",
        "job_roles": [
            "Instructional Designer", "Learning Experience Designer", "Educational Technologist",
            "Training Developer", "E-learning Specialist", "Curriculum Developer"
        ]
    },
    "Educational Technology": {
        "description": "Study and ethical practice of facilitating learning and improving performance by creating, using, and managing appropriate technological processes and resources",
        "job_roles": [
            "Educational Technology Specialist", "E-learning Specialist", "Instructional Technologist",
            "Learning Management System Administrator", "Digital Learning Coordinator", "EdTech Developer"
        ]
    },
    "Training and Development": {
        "description": "Process of enhancing the skills, knowledge, and abilities of employees through various forms of education and learning",
        "job_roles": [
            "Training Coordinator", "Corporate Trainer", "Learning and Development Specialist",
            "Organizational Development Specialist", "Talent Development Manager", "Instructional Designer"
        ]
    },
    "Human Resources": {
        "description": "Department in organizations that is responsible for finding, screening, recruiting, and training job applicants, as well as administering employee-benefit programs",
        "job_roles": [
            "HR Manager", "Recruiter", "Human Resources Specialist",
            "Training Coordinator", "Compensation Manager", "Employee Relations Manager"
        ]
    },
    "Recruitment": {
        "description": "Process of identifying, attracting, interviewing, selecting, hiring, and onboarding employees",
        "job_roles": [
            "Recruiter", "Talent Acquisition Specialist", "HR Manager",
            "Sourcing Specialist", "Campus Recruiter", "Executive Recruiter"
        ]
    },
    "Talent Management": {
        "description": "Systematic process of recruiting, onboarding, training, and developing employees to meet current and future organizational needs",
        "job_roles": [
            "Talent Management Specialist", "HR Business Partner", "Talent Development Manager",
            "Succession Planning Manager", "Workforce Planning Manager", "Organizational Development Manager"
        ]
    },
    "Performance Management": {
        "description": "Process of ensuring that a set of job responsibilities and expectations are understood by an employee and how they will be evaluated",
        "job_roles": [
            "Performance Management Specialist", "HR Manager", "Talent Management Specialist",
            "Organizational Development Manager", "Compensation Manager", "HR Business Partner"
        ]
    },
    "Compensation and Benefits": {
        "description": "Process of providing monetary and non-monetary rewards to employees in exchange for their work",
        "job_roles": [
            "Compensation Manager", "Benefits Manager", "Total Rewards Manager",
            "HR Manager", "Payroll Manager", "Compensation Analyst"
        ]
    },
    "Employee Relations": {
        "description": "Strategic and coherent approach to the management of an organization's most valued assets - the people working there who individually and collectively contribute to the achievement of its objectives",
        "job_roles": [
            "Employee Relations Manager", "HR Manager", "Labor Relations Manager",
            "Organizational Development Manager", "HR Business Partner", "People Operations Manager"
        ]
    },
    "Labor Relations": {
        "description": "Process of managing the relationship between an organization and its employees, particularly when employees are unionized",
        "job_roles": [
            "Labor Relations Manager", "Union Relations Specialist", "HR Manager",
            "Employee Relations Manager", "Collective Bargaining Specialist", "Industrial Relations Manager"
        ]
    },
    "Organizational Development": {
        "description": "Process of developing a culture in organizations that makes them more effective in achieving their goals",
        "job_roles": [
            "Organizational Development Manager", "OD Consultant", "Change Management Specialist",
            "HR Manager", "Business Consultant", "Transformation Manager"
        ]
    },
    "Diversity and Inclusion": {
        "description": "Process of creating an environment where all employees feel welcomed, appreciated, and accepted",
        "job_roles": [
            "Diversity and Inclusion Manager", "Chief Diversity Officer", "HR Manager",
            "Organizational Development Manager", "People Operations Manager", "DEI Consultant"
        ]
    },
    "Workforce Planning": {
        "description": "Process of aligning the right talent with the right roles at the right time to drive business results",
        "job_roles": [
            "Workforce Planning Manager", "HR Manager", "Talent Management Specialist",
            "HR Business Partner", "Strategic Workforce Planner", "People Analytics Manager"
        ]
    },
    "People Analytics": {
        "description": "Application of data analysis and statistics to human resources to improve decision-making and business outcomes",
        "job_roles": [
            "People Analytics Manager", "HR Data Analyst", "Workforce Analytics Manager",
            "HR Business Analyst", "Talent Analytics Specialist", "HR Technology Manager"
        ]
    },
    "HR Technology": {
        "description": "Use of technology to improve human resources processes and functions",
        "job_roles": [
            "HR Technology Manager", "HR Systems Manager", "HRIS Manager",
            "People Technology Specialist", "HR Digital Manager", "Workforce Technology Manager"
        ]
    },
    "Payroll": {
        "description": "Process of calculating and distributing employee compensation",
        "job_roles": [
            "Payroll Manager", "Payroll Specialist", "HR Manager",
            "Compensation Manager", "Payroll Administrator", "Payroll Coordinator"
        ]
    },
    "Benefits Administration": {
        "description": "Process of managing employee benefit programs and ensuring compliance with regulations",
        "job_roles": [
            "Benefits Manager", "Benefits Administrator", "HR Manager",
            "Compensation Manager", "Employee Benefits Specialist", "Benefits Coordinator"
        ]
    },
    "HR Compliance": {
        "description": "Process of ensuring that human resources practices and policies comply with applicable laws and regulations",
        "job_roles": [
            "HR Compliance Manager", "HR Manager", "Compliance Analyst",
            "Employment Law Specialist", "HR Auditor", "Legal Analyst"
        ]
    },
    "Employment Law": {
        "description": "Area of law that governs the relationship between employees and employers",
        "job_roles": [
            "Employment Law Specialist", "Legal Analyst", "HR Manager",
            "Compliance Analyst", "Labor Relations Manager", "Corporate Counsel"
        ]
    },
    "International HR": {
        "description": "Management of human resources across different countries and cultures",
        "job_roles": [
            "International HR Manager", "Global HR Manager", "Expatriate Manager",
            "International Recruitment Specialist", "Global Mobility Manager", "Cross-cultural Trainer"
        ]
    },
    "Leadership Development": {
        "description": "Process of expanding the collective capacities of organizational members to perform in leadership roles",
        "job_roles": [
            "Leadership Development Manager", "Leadership Coach", "Executive Coach",
            "Talent Development Manager", "Organizational Development Manager", "Training Manager"
        ]
    },
    "Executive Coaching": {
        "description": "Process of developing a leader's capability to achieve short- and long-term organizational goals",
        "job_roles": [
            "Executive Coach", "Leadership Coach", "Business Coach",
            "Organizational Development Manager", "Talent Development Manager", "HR Manager"
        ]
    },
    "Team Building": {
        "description": "Process of creating and maintaining effective teams",
        "job_roles": [
            "Team Building Specialist", "Organizational Development Manager", "HR Manager",
            "Training Coordinator", "Leadership Development Manager", "Facilitator"
        ]
    },
    "Conflict Resolution": {
        "description": "Process of resolving disputes between parties",
        "job_roles": [
            "Conflict Resolution Specialist", "Mediator", "HR Manager",
            "Employee Relations Manager", "Organizational Development Manager", "Dispute Resolution Specialist"
        ]
    },
    "Negotiation": {
        "description": "Process of discussing something with someone to reach an agreement",
        "job_roles": [
            "Negotiation Specialist", "Business Development Manager", "Sales Manager",
            "Procurement Specialist", "Contract Manager", "Diplomat"
        ]
    },
    "Presentation Skills": {
        "description": "Ability to deliver information and messages effectively to an audience",
        "job_roles": [
            "Public Speaking Coach", "Communication Specialist", "Trainer",
            "Sales Manager", "Marketing Manager", "Leadership Development Manager"
        ]
    },
    "Public Speaking": {
        "description": "Process of speaking to a live audience",
        "job_roles": [
            "Public Speaking Coach", "Communication Specialist", "Speaker",
            "Trainer", "Presenter", "Motivational Speaker"
        ]
    },
    "Writing": {
        "description": "Process of using written words to communicate ideas and information",
        "job_roles": [
            "Writer", "Content Writer", "Technical Writer",
            "Copywriter", "Editor", "Author"
        ]
    },
    "Technical Writing": {
        "description": "Process of creating documents that convey complex technical information in a clear and concise manner",
        "job_roles": [
            "Technical Writer", "Documentation Specialist", "Content Developer",
            "Information Developer", "Knowledge Management Specialist", "User Experience Writer"
        ]
    },
    "Content Writing": {
        "description": "Process of planning, writing, and editing web content",
        "job_roles": [
            "Content Writer", "Copywriter", "Content Strategist",
            "SEO Content Writer", "Digital Content Writer", "Marketing Copywriter"
        ]
    },
    "Copywriting": {
        "description": "Process of writing text for the purpose of advertising or other forms of marketing",
        "job_roles": [
            "Copywriter", "Advertising Copywriter", "Marketing Copywriter",
            "Content Writer", "Brand Copywriter", "Digital Copywriter"
        ]
    },
    "Editing": {
        "description": "Process of preparing text for publication by correcting errors and improving clarity",
        "job_roles": [
            "Editor", "Copy Editor", "Proofreader",
            "Content Editor", "Senior Editor", "Managing Editor"
        ]
    },
    "Proofreading": {
        "description": "Process of reviewing text for errors in spelling, grammar, punctuation, and formatting",
        "job_roles": [
            "Proofreader", "Copy Editor", "Editor",
            "Content Proofreader", "Technical Proofreader", "Document Reviewer"
        ]
    },
    "Translation": {
        "description": "Process of converting text from one language to another",
        "job_roles": [
            "Translator", "Language Specialist", "Localization Specialist",
            "Technical Translator", "Legal Translator", "Medical Translator"
        ]
    },
    "Interpretation": {
        "description": "Process of orally converting a speaker's language to another language in real-time",
        "job_roles": [
            "Interpreter", "Language Specialist", "Conference Interpreter",
            "Sign Language Interpreter", "Legal Interpreter", "Medical Interpreter"
        ]
    },
    "Journalism": {
        "description": "Production and distribution of reports on current events",
        "job_roles": [
            "Journalist", "Reporter", "News Anchor",
            "Broadcast Journalist", "Investigative Journalist", "Sports Journalist"
        ]
    },
    "Broadcasting": {
        "description": "Distribution of audio or video content to a dispersed audience via any electronic mass communications medium",
        "job_roles": [
            "Broadcast Journalist", "News Anchor", "Radio Host",
            "Television Producer", "Media Producer", "Content Creator"
        ]
    },
    "Digital Media": {
        "description": "Any form of media that is encoded in a machine-readable format that can be created, viewed, distributed, and accessed on digital devices",
        "job_roles": [
            "Digital Media Specialist", "Content Creator", "Social Media Manager",
            "Digital Marketing Manager", "Multimedia Designer", "Digital Content Manager"
        ]
    },
    "Social Media": {
        "description": "Interactive technologies that facilitate the creation and sharing of information, ideas, interests, and other forms of expression through virtual communities and networks",
        "job_roles": [
            "Social Media Manager", "Social Media Specialist", "Community Manager",
            "Digital Marketing Manager", "Content Creator", "Social Media Coordinator"
        ]
    },
    "Content Marketing": {
        "description": "Strategic marketing approach focused on creating and distributing valuable, relevant, and consistent content to attract and retain a clearly defined audience",
        "job_roles": [
            "Content Marketing Manager", "Content Strategist", "Marketing Specialist",
            "Digital Marketing Manager", "Brand Manager", "SEO Specialist"
        ]
    },
    "SEO": {
        "description": "Process of improving the quality and quantity of website traffic to a website",
        "job_roles": [
            "SEO Specialist", "Digital Marketing Manager", "Content Marketing Manager",
            "Marketing Specialist", "Web Analyst", "Digital Strategist"
        ]
    },
    "SEM": {
        "description": "Form of internet marketing that involves the promotion of websites by increasing their visibility in search engine results pages primarily through paid advertising",
        "job_roles": [
            "SEM Specialist", "PPC Specialist", "Digital Marketing Manager",
            "Search Marketing Manager", "Paid Search Specialist", "Marketing Analyst"
        ]
    },
    "PPC": {
        "description": "Advertising model used to direct traffic to websites, where an advertiser pays a publisher when the ad is clicked",
        "job_roles": [
            "PPC Specialist", "SEM Specialist", "Digital Marketing Manager",
            "Paid Search Manager", "Advertising Specialist", "Marketing Analyst"
        ]
    },
    "Email Marketing": {
        "description": "Form of direct marketing that uses electronic mail to communicate commercial or fundraising messages to an audience",
        "job_roles": [
            "Email Marketing Specialist", "Digital Marketing Manager", "Marketing Specialist",
            "Campaign Manager", "Marketing Coordinator", "CRM Specialist"
        ]
    },
    "Marketing Analytics": {
        "description": "Process of measuring, managing, and analyzing marketing performance to maximize its effectiveness and optimize return on investment",
        "job_roles": [
            "Marketing Analyst", "Marketing Data Analyst", "Digital Marketing Manager",
            "Marketing Specialist", "Business Analyst", "Data Scientist"
        ]
    },
    "Brand Management": {
        "description": "Application of marketing techniques to a specific product, product line, or brand",
        "job_roles": [
            "Brand Manager", "Marketing Manager", "Product Manager",
            "Brand Strategist", "Marketing Director", "Chief Marketing Officer"
        ]
    },
    "Product Marketing": {
        "description": "Process of driving awareness and demand for a company's products or services",
        "job_roles": [
            "Product Marketing Manager", "Marketing Manager", "Product Manager",
            "Growth Marketing Manager", "Marketing Specialist", "Brand Manager"
        ]
    },
    "Growth Marketing": {
        "description": "Data-driven approach to marketing that focuses on growing a business through experimentation and optimization",
        "job_roles": [
            "Growth Marketing Manager", "Marketing Manager", "Product Marketing Manager",
            "Digital Marketing Manager", "Marketing Specialist", "Business Development Manager"
        ]
    }
}

# Function to generate questions for each skill
def generate_questions(skill_type, skill_name, level, count):
    questions = []

    # Technical concepts for question generation
    technical_concepts = {
        "easy": [
            "variable", "string", "integer", "float", "boolean", "array", "class",
            "object", "method", "constructor", "interface", "package", "import",
            "public", "private", "protected", "static", "final", "void", "main"
        ],
        "medium": [
            "inheritance", "polymorphism", "encapsulation", "abstraction",
            "exception handling", "collection framework", "ArrayList", "HashMap",
            "LinkedList", "TreeMap", "HashSet", "TreeSet", "Iterator",
            "generics", "enum", "annotation", "reflection", "file handling"
        ],
        "advanced": [
            "JVM", "garbage collection", "multithreading", "synchronization",
            "thread pool", "concurrent collections", "volatile", "synchronized",
            "lock", "semaphore", "executor service", "stream API",
            "lambda expressions", "functional interface", "optional class",
            "nio", "nio.2", "serialization", "deserialization"
        ]
    }

    # Non-technical concepts for question generation
    non_technical_concepts = {
        "easy": [
            "communication", "teamwork", "problem solving", "time management",
            "leadership", "adaptability", "creativity", "critical thinking",
            "decision making", "emotional intelligence", "self motivation",
            "organization", "planning", "goal setting", "delegation", "feedback"
        ],
        "medium": [
            "conflict resolution", "negotiation", "project management", "budgeting",
            "strategic planning", "risk assessment", "change management", "innovation",
            "customer service", "sales techniques", "marketing principles", "branding",
            "market research", "competitive analysis", "business development", "networking"
        ],
        "advanced": [
            "corporate strategy", "mergers and acquisitions", "financial modeling",
            "investment analysis", "portfolio management", "risk management",
            "regulatory compliance", "corporate governance", "international business",
            "supply chain optimization", "quality management", "performance metrics",
            "talent development", "organizational culture", "change leadership",
            "crisis management", "business ethics", "sustainability"
        ]
    }

    # Select appropriate concepts based on skill type and difficulty level
    if skill_type == "technical":
        concepts = technical_concepts.get(level, [])
    else:
        concepts = non_technical_concepts.get(level, [])

    # Generate questions
    for i in range(count):
        if concepts:
            concept = random.choice(concepts)
            question_templates = [
                f"What is the purpose of {concept} in this context?",
                f"How would you implement {concept} in a real-world scenario?",
                f"What are the advantages and disadvantages of using {concept}?",
                f"Explain the concept of {concept} and provide an example.",
                f"When would you choose {concept} over alternative approaches?"
            ]
            question = random.choice(question_templates)
        else:
            question = f"General question about {skill_name} concept #{i+1}"

        # Generate options
        options = [
            f"Option A for {skill_name} question #{i+1}",
            f"Option B for {skill_name} question #{i+1}",
            f"Option C for {skill_name} question #{i+1}",
            f"Option D for {skill_name} question #{i+1}"
        ]

        questions.append({
            "id": f"{skill_name.lower()[:2]}-{level}-{i+1}",
            "question": question,
            "options": options,
            "correct_answer": random.randint(0, 3)
        })

    return questions

# Function to generate coding tasks for technical skills
def generate_coding_tasks(skill_name, count):
    tasks = []

    # Task templates for different programming concepts
    task_templates = [
        {
            "title": f"Implement a {skill_name} function to solve X problem",
            "description": f"Create a {skill_name} program that demonstrates understanding of core concepts.",
            "difficulty": "easy",
            "template": f"// TODO: Implement {skill_name} solution here\n// Function signature:\n// function solution() {{\n//   // Your code here\n// }}",
            "test_cases": [
                {"input": "test_input_1", "expected_output": "expected_output_1"},
                {"input": "test_input_2", "expected_output": "expected_output_2"}
            ]
        },
        {
            "title": f"Optimize this {skill_name} algorithm for better performance",
            "description": f"Refactor the given {skill_name} code to improve efficiency.",
            "difficulty": "medium",
            "template": f"// TODO: Optimize {skill_name} solution here\n// Original code:\n// function originalSolution() {{\n//   // Inefficient implementation\n// }}",
            "test_cases": [
                {"input": "test_input_1", "expected_output": "expected_output_1"},
                {"input": "test_input_2", "expected_output": "expected_output_2"}
            ]
        },
        {
            "title": f"Design a {skill_name} system architecture",
            "description": f"Create a scalable {skill_name} solution for enterprise-level requirements.",
            "difficulty": "advanced",
            "template": f"// TODO: Design {skill_name} architecture here\n// Requirements:\n// 1. Scalability\n// 2. Fault tolerance\n// 3. Performance optimization",
            "test_cases": [
                {"input": "complex_input_1", "expected_output": "complex_output_1"},
                {"input": "complex_input_2", "expected_output": "complex_output_2"}
            ]
        }
    ]

    # Generate tasks
    for i in range(count):
        template = task_templates[i % len(task_templates)]
        tasks.append({
            "id": f"{skill_name.lower()[:2]}-task-{i+1}",
            "title": template["title"],
            "description": template["description"],
            "difficulty": template["difficulty"],
            "template": template["template"],
            "test_cases": template["test_cases"]
        })

    return tasks

# Function to save skill data to JSON file
def save_skill_to_file(skill_name, skill_data):
    # Create directory if it doesn't exist
    os.makedirs("data/skills", exist_ok=True)

    # Save to file
    filename = f"data/skills/{skill_name.lower().replace(' ', '_').replace('/', '_')}.json"
    with open(filename, 'w') as f:
        json.dump(skill_data, f, indent=2)

    print(f"Generated {filename} with {len(skill_data.get('questions', {}).get('easy', [])) + len(skill_data.get('questions', {}).get('medium', [])) + len(skill_data.get('questions', {}).get('advanced', []))} questions and {len(skill_data.get('coding_tasks', []))} coding tasks")

# Function to generate all skills
def generate_all_skills():
    # Generate technical skills
    for skill_name, skill_info in technical_skills.items():
        print(f"Generating {skill_name}...")

        # Generate questions for each difficulty level
        questions = {
            "easy": generate_questions("technical", skill_name, "easy", 200),
            "medium": generate_questions("technical", skill_name, "medium", 200),
            "advanced": generate_questions("technical", skill_name, "advanced", 100)
        }

        # Generate coding tasks
        coding_tasks = generate_coding_tasks(skill_name, 50)

        # Create skill data structure
        skill_data = {
            "skill": skill_name,
            "description": skill_info["description"],
            "job_roles": skill_info["job_roles"],
            "questions": questions,
            "coding_tasks": coding_tasks
        }

        # Save to file
        save_skill_to_file(skill_name, skill_data)

    print("All technical skills generated successfully!")

# Run the generation process
if __name__ == "__main__":
    generate_all_skills()