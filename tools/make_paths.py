"""Builds curriculum/paths.json (run from the repo root: python tools/make_paths.py): the 75 career paths from blueprint section 6, plus an orientation path.

Steps use short keys: existing courses (cf, py, web, net, lnx, sql, sec, git) or planned courses from
PLANNED. A trailing "?" marks a step optional.
"""
import json
import sys
from collections import Counter

EXISTING = {
    "cf": "computer-fundamentals", "py": "programming-fundamentals-python", "web": "web-foundations",
    "net": "networking-fundamentals", "lnx": "linux-fundamentals", "sql": "sql-database-fundamentals",
    "sec": "introduction-to-cybersecurity", "git": "git-development-workflow",
    "c": "c-programming", "comms": "communication-and-teamwork-for-engineers",
    "testing": "software-testing-fundamentals",
    "linalg": "linear-algebra-for-computing", "ml": "machine-learning-foundations",
    "docker": "containers-with-docker", "netsec": "network-security-and-monitoring",
    "math-ml": "mathematics-for-machine-learning", "cloud": "cloud-fundamentals",
    "embedded": "embedded-systems-programming", "comp-arch": "computer-architecture-and-assembly",
    "api": "web-apis-with-python-and-fastapi", "scripting": "shell-scripting-and-automation", "dl": "deep-learning", "iac": "infrastructure-as-code", "winadmin": "windows-and-active-directory-administration", "k8s": "kubernetes-fundamentals", "observability": "monitoring-and-observability", "sysdesign": "system-design", "cicd": "ci-cd-pipelines", "cloud-arch": "cloud-architecture-and-design", "cloudsec": "cloud-security", "hardware": "pc-hardware-and-troubleshooting", "routing": "routing-and-switching", "js": "javascript-in-depth", "csharp": "csharp-programming", "aivideo": "ai-video-creation",
    "llm": "building-applications-with-llms",
    "viz": "data-visualisation-and-dashboards",
    "agile": "agile-and-scrum-in-practice",
    "cpp": "cpp-programming",
    "electronics": "digital-electronics",
    "iam": "identity-and-access-management",
    "research": "research-methods-and-scientific-writing",
    "soc": "security-operations-and-incident-response",
    "stats": "statistics-for-data-analysis",
    "pm": "it-project-management",
    "db-perf": "advanced-database-design-and-performance",
    "game": "game-development-with-a-game-engine",
    "oop": "object-oriented-design",
    "reverse": "reverse-engineering-fundamentals",
    "appsec": "secure-coding-and-application-security",
    "arch": "software-architecture",
    "storage": "storage-backup-and-data-centres",
    "react": "building-apps-with-react",
    "pandas": "data-analysis-with-pandas",
    "helpdesk": "help-desk-practice-and-itsm",
    "iot": "iot-systems-and-edge-computing",
    "endpoint": "managing-devices-and-endpoints",
    "net-services": "network-services-and-troubleshooting",
    "sci-py": "scientific-computing-with-python",
    "grc": "security-governance-risk-and-compliance",
    "solutions": "solutions-architecture",
    "lead": "technical-leadership",
    "product": "technology-product-management",
    "sec-arch": "security-architecture",
    "cv": "computer-vision",
    "malware": "malware-analysis-in-a-safe-lab",
    "hpc": "parallel-and-high-performance-computing",
    "perf": "performance-testing-and-tuning",
    "graphics": "computer-graphics-and-rendering",
    "dsa": "data-structures-and-algorithms",
    "dba": "database-administration-with-postgresql",
    "forensics": "digital-forensics",
    "pentest": "ethical-hacking-in-authorised-labs",
    "mlops": "mlops-deploying-machine-learning",
    "nlp": "natural-language-processing",
    "robotics": "robotics-fundamentals-with-ros-2",
    "test-auto": "test-automation",
    "virtualization": "virtualization-fundamentals",
    "arvr": "ar-and-vr-development",
    "android": "android-development",
    "ai": "artificial-intelligence-foundations",
    "auto": "automotive-software-systems",
}

PLANNED = {
    # IT support and operations
    "hardware": ("PC hardware and troubleshooting", "computer-hardware-architecture"),
    "helpdesk": ("Help desk practice and ITSM", "enterprise-it-itsm"),
    "winadmin": ("Windows and Active Directory administration", "it-support-it-administration"),
    "endpoint": ("Managing devices and endpoints", "it-support-it-administration"),
    "linux-admin": ("Linux system administration", "operating-systems"),
    "scripting": ("Shell scripting and automation", "operating-systems"),
    "virtualization": ("Virtualization fundamentals", "virtualization-containers"),
    "storage": ("Storage, backup and data centres", "storage-data-centers"),
    # networking
    "routing": ("Routing and switching", "networking-telecommunications"),
    "net-services": ("Network services and troubleshooting", "networking-telecommunications"),
    "net-design": ("Network design and architecture", "networking-telecommunications"),
    "net-auto": ("Network automation with Python", "networking-telecommunications"),
    # cloud and devops
    "cloud": ("Cloud fundamentals", "cloud-computing"),
    "cloud-arch": ("Cloud architecture and design", "cloud-computing"),
    "docker": ("Containers with Docker", "virtualization-containers"),
    "k8s": ("Kubernetes fundamentals", "virtualization-containers"),
    "cicd": ("CI/CD pipelines", "devops-sre-platform-engineering"),
    "iac": ("Infrastructure as code", "devops-sre-platform-engineering"),
    "platform": ("Building internal developer platforms", "devops-sre-platform-engineering"),
    "observability": ("Monitoring and observability", "performance-reliability-engineering"),
    "sre": ("Site reliability engineering practice", "performance-reliability-engineering"),
    # software
    "js": ("JavaScript in depth", "programming-languages"),
    "ts": ("TypeScript", "programming-languages"),
    "react": ("Building apps with React", "web-engineering"),
    "api": ("Web APIs with Python and FastAPI", "web-engineering"),
    "fullstack": ("Full-stack project: from database to deployment", "web-engineering"),
    "a11y": ("Web accessibility in practice", "web-engineering"),
    "dsa": ("Data structures and algorithms", "computer-science"),
    "cs-theory": ("How computers compute: CS foundations", "computer-science"),
    "oop": ("Object-oriented design", "software-engineering"),
    "testing": ("Software testing fundamentals", "software-engineering"),
    "test-auto": ("Test automation", "software-engineering"),
    "arch": ("Software architecture", "software-engineering"),
    "sysdesign": ("System design", "software-engineering"),
    "perf": ("Performance testing and tuning", "performance-reliability-engineering"),
    "c": ("C programming", "programming-languages"),
    "cpp": ("C++ programming", "programming-languages"),
    "csharp": ("C# programming", "programming-languages"),
    "kotlin": ("Kotlin programming", "programming-languages"),
    "swift": ("Swift programming", "programming-languages"),
    "android": ("Android development", "mobile-engineering"),
    "ios": ("iOS development", "mobile-engineering"),
    "flutter": ("Cross-platform apps with Flutter", "mobile-engineering"),
    "desktop": ("Desktop application development", "desktop-engineering"),
    "game": ("Game development with a game engine", "game-engineering"),
    "graphics": ("Computer graphics and rendering", "graphics-rendering"),
    "linalg": ("Linear algebra for computing", "mathematics-logic-physics"),
    "discrete": ("Discrete mathematics and logic", "mathematics-logic-physics"),
    # data
    "stats": ("Statistics for data analysis", "mathematics-logic-physics"),
    "pandas": ("Data analysis with pandas", "data-science-analytics"),
    "viz": ("Data visualisation and dashboards", "data-science-analytics"),
    "bi": ("Business intelligence and data modelling", "data-science-analytics"),
    "dba": ("Database administration with PostgreSQL", "database-systems"),
    "db-perf": ("Advanced database design and performance", "database-systems"),
    "nosql": ("NoSQL databases", "database-systems"),
    "pipelines": ("Data pipelines and ETL", "data-engineering"),
    "bigdata": ("Big data processing", "data-engineering"),
    # AI
    "math-ml": ("Mathematics for machine learning", "mathematics-logic-physics"),
    "ml": ("Machine learning foundations", "machine-learning-deep-learning"),
    "dl": ("Deep learning", "machine-learning-deep-learning"),
    "mlops": ("MLOps: deploying machine learning", "machine-learning-deep-learning"),
    "ai": ("Artificial intelligence foundations", "artificial-intelligence"),
    "llm": ("Building applications with large language models", "artificial-intelligence"),
    "nlp": ("Natural language processing", "artificial-intelligence"),
    "cv": ("Computer vision", "computer-vision"),
    "research": ("Research methods and scientific writing", "scientific-research-innovation"),
    # security
    "netsec": ("Network security and monitoring", "cybersecurity"),
    "soc": ("Security operations and incident response", "cybersecurity"),
    "appsec": ("Secure coding and application security", "cybersecurity"),
    "pentest": ("Ethical hacking in authorised labs", "cybersecurity"),
    "sec-arch": ("Security architecture", "cybersecurity"),
    "forensics": ("Digital forensics", "cybersecurity"),
    "malware": ("Malware analysis in a safe lab", "cybersecurity"),
    "reverse": ("Reverse engineering fundamentals", "cybersecurity"),
    "iam": ("Identity and access management", "cybersecurity"),
    "grc": ("Security governance, risk and compliance", "cybersecurity"),
    "cloudsec": ("Cloud security", "cybersecurity"),
    # hardware and emerging
    "comp-arch": ("Computer architecture and assembly", "computer-hardware-architecture"),
    "electronics": ("Digital electronics", "computer-hardware-architecture"),
    "hw-design": ("Hardware design with HDLs", "computer-hardware-architecture"),
    "embedded": ("Embedded systems programming", "robotics-embedded-systems"),
    "firmware": ("Firmware development", "robotics-embedded-systems"),
    "iot": ("IoT systems and edge computing", "iot-edge-computing"),
    "robotics": ("Robotics fundamentals with ROS 2", "robotics-embedded-systems"),
    "arvr": ("AR and VR development", "ar-vr-spatial-computing"),
    "blockchain": ("Blockchain and smart contracts", "blockchain-distributed-ledgers"),
    "gis": ("GIS and spatial data", "gis-geospatial-technology"),
    "hpc": ("Parallel and high-performance computing", "hpc-scientific-computing"),
    "sci-py": ("Scientific computing with Python", "hpc-scientific-computing"),
    "quantum": ("Quantum computing foundations", "quantum-computing"),
    # industries
    "fintech": ("Building financial software", "fintech"),
    "healthtech": ("Software for healthcare", "healthtech"),
    "ot": ("Industrial control systems and OT security", "industrial-manufacturing-technology"),
    "auto": ("Automotive software systems", "automotive-mobility-technology"),
    # people and business
    "product": ("Technology product management", "technology-product-management"),
    "pm": ("IT project management", "project-program-management"),
    "agile": ("Agile and Scrum in practice", "project-program-management"),
    "consulting": ("IT consulting practice", "it-consulting"),
    "solutions": ("Solutions architecture", "enterprise-architecture"),
    "ent-arch": ("Enterprise architecture", "enterprise-architecture"),
    "comms": ("Communication and teamwork for engineers", "professional-skills-ethics-leadership"),
    "lead": ("Technical leadership", "professional-skills-ethics-leadership"),
    "mgmt": ("Engineering management", "professional-skills-ethics-leadership"),
    "startup": ("Building a technology startup", "technology-entrepreneurship"),
}

A_START = "Getting started"
A_IT = "IT support and administration"
A_NET = "Networking"
A_OPS = "Cloud, DevOps and infrastructure"
A_SW = "Software development"
A_APPS = "Mobile, desktop and games"
A_QA = "Quality and performance"
A_DATA = "Data and databases"
A_AI = "AI and machine learning"
A_SEC = "Cybersecurity"
A_HW = "Hardware, embedded and emerging tech"
A_IND = "Industry specialisms"
A_LEAD = "Product, management and leadership"

PATHS = []


def P(slug, title, area, level, summary, description, outcomes, entry, steps, related=(), featured=False):
    PATHS.append(dict(slug=slug, title=title, area=area, level=level, summary=summary, description=description,
                      outcomes=outcomes, entry=entry, steps=steps, related=list(related), featured=featured))


BEGIN = "No experience needed. Start with Computer Fundamentals."

# ---- Getting started -------------------------------------------------------------------
P("start-in-tech", "Start in tech", A_START, "orientation",
  "Never studied IT before? Learn how computers, the internet and code work, and find the direction you enjoy.",
  "A short first route for complete beginners. You learn how a computer works, write your first Python programs and build a web page. Then pick any other path.",
  ["Explain how a computer, its operating system and the internet work", "Write small Python programs that make decisions and repeat work",
   "Build and publish a simple web page"],
  BEGIN, ["cf", "py", "web", "git?"], ["it-support-specialist", "backend-engineer", "frontend-engineer", "data-analyst"], featured=True)

# ---- IT support and administration ----------------------------------------------------------
P("it-support-specialist", "IT Support Specialist", A_IT, "beginner",
  "Help people and keep company computers working: hardware, networks, operating systems and security basics.",
  "IT support specialists set up computers and accounts, solve problems for colleagues and keep devices secure and up to date. It is one of the most common first jobs in tech.",
  ["Troubleshoot hardware, software and connection problems step by step", "Set up and fix small networks",
   "Manage users and permissions on Windows and Linux", "Protect accounts and devices from common threats"],
  BEGIN, ["cf", "net", "lnx", "sec", "hardware", "winadmin", "helpdesk"], ["help-desk-technician", "desktop-support-technician", "system-administrator"], featured=True)
P("help-desk-technician", "Help Desk Technician", A_IT, "beginner",
  "Be the first person colleagues call: solve common problems, log tickets and explain fixes clearly.",
  "Help desk technicians answer requests by phone, chat and tickets. They fix what they can, escalate what they can't and keep good records.",
  ["Diagnose common computer and account problems", "Handle tickets with clear notes and priorities", "Explain a fix to a non-technical person"],
  BEGIN, ["cf", "net", "sec", "helpdesk", "hardware", "comms?"], ["it-support-specialist", "desktop-support-technician"])
P("desktop-support-technician", "Desktop Support Technician", A_IT, "beginner",
  "Install, repair and manage the computers people use every day, in person and remotely.",
  "Desktop support technicians set up laptops and desktops, replace parts, install software and keep devices managed and patched.",
  ["Replace and upgrade common computer parts", "Install and update operating systems and software", "Manage many devices with central tools"],
  BEGIN, ["cf", "net", "hardware", "winadmin", "endpoint", "sec?"], ["it-support-specialist", "help-desk-technician", "system-administrator"])
P("system-administrator", "System Administrator", A_IT, "beginner",
  "Run the servers and services a company depends on: Linux, Windows, networks, backups and automation.",
  "System administrators install, configure and maintain servers, user accounts, backups and updates, and automate repetitive work.",
  ["Administer Linux and Windows servers", "Automate routine tasks with scripts", "Plan and test backups", "Secure servers against common attacks"],
  "Computer Fundamentals, or IT support experience.", ["cf", "net", "lnx", "sec", "winadmin", "scripting", "storage", "virtualization?"],
  ["linux-administrator", "windows-administrator", "infrastructure-engineer"])
P("linux-administrator", "Linux Administrator", A_IT, "beginner",
  "Specialise in Linux servers: the command line, services, users, security and automation.",
  "Linux administrators keep Linux servers healthy: they manage packages and services, users and permissions, logs, security updates and scripts.",
  ["Manage Linux users, permissions, services and packages", "Write shell scripts to automate administration", "Harden and monitor a Linux server"],
  "Computer Fundamentals.", ["cf", "lnx", "net", "git", "linux-admin", "scripting", "sec?", "observability?"],
  ["system-administrator", "devops-engineer", "site-reliability-engineer"])
P("windows-administrator", "Windows Administrator", A_IT, "beginner",
  "Manage Windows servers and company accounts: Active Directory, group policy, updates and security.",
  "Windows administrators run Windows Server, user directories, file shares and policies, and keep everything patched and backed up.",
  ["Manage users and computers in Active Directory", "Apply policies and updates across many machines", "Back up and restore Windows servers"],
  "Computer Fundamentals, or IT support experience.", ["cf", "net", "sec", "winadmin", "endpoint", "scripting", "storage?"],
  ["system-administrator", "iam-engineer"])

# ---- Networking ----------------------------------------------------------------------------
P("network-administrator", "Network Administrator", A_NET, "beginner",
  "Keep a company's network running: switches, routers, Wi-Fi, addressing and troubleshooting.",
  "Network administrators configure and monitor the equipment that connects people and servers, and fix problems when traffic stops flowing.",
  ["Configure IP addressing and core network services", "Troubleshoot connectivity layer by layer", "Monitor and secure a small business network"],
  BEGIN, ["cf", "net", "lnx", "routing", "net-services", "sec", "netsec?"], ["network-engineer", "system-administrator"])
P("network-engineer", "Network Engineer", A_NET, "intermediate",
  "Design and build networks: routing, switching, network services, security and automation.",
  "Network engineers plan, build and improve networks, from office LANs to data-centre and cloud links, and automate their configuration.",
  ["Configure routing and switching for multi-site networks", "Automate network changes with Python", "Secure a network with segmentation and monitoring"],
  "Networking Fundamentals, or network administration experience.", ["cf", "net", "lnx", "py", "routing", "net-services", "net-auto", "netsec"],
  ["network-administrator", "network-architect", "cloud-engineer"])
P("network-architect", "Network Architect", A_NET, "professional",
  "Plan large networks: design for capacity, resilience, security and cloud connectivity.",
  "Network architects decide how an organisation's networks fit together, write the designs and standards, and guide the engineers who build them.",
  ["Produce a network design for a multi-site organisation", "Evaluate trade-offs between resilience, cost and security", "Integrate on-premises and cloud networks"],
  "Several years as a network engineer.", ["net?", "routing", "net-design", "netsec", "cloud", "cloud-arch", "sec-arch?", "comms"],
  ["network-engineer", "cloud-architect", "solutions-architect"])

# ---- Cloud, DevOps and infrastructure ----------------------------------------------------------
P("cloud-engineer", "Cloud Engineer", A_OPS, "intermediate",
  "Build and run systems in the cloud: Linux, networking, containers and infrastructure as code.",
  "Cloud engineers deploy and operate applications on cloud platforms, automate infrastructure and keep costs and security under control.",
  ["Deploy applications to a cloud platform", "Describe infrastructure as code", "Run containers in production", "Apply cloud security basics"],
  "Computer Fundamentals; Linux and networking help.", ["cf", "lnx", "net", "py", "git", "cloud", "docker", "iac", "cloudsec?"],
  ["devops-engineer", "cloud-architect", "infrastructure-engineer"], featured=True)
P("cloud-architect", "Cloud Architect", A_OPS, "professional",
  "Design cloud systems that are reliable, secure and affordable, and guide teams that build them.",
  "Cloud architects choose cloud services and patterns, design for failure and cost, and set the standards engineering teams follow.",
  ["Design a multi-tier cloud architecture with failure in mind", "Estimate and control cloud costs", "Apply security and compliance controls in the cloud"],
  "Experience as a cloud or infrastructure engineer.", ["cloud?", "cloud-arch", "k8s", "iac", "cloudsec", "sysdesign", "comms"],
  ["cloud-engineer", "solutions-architect", "security-architect"])
P("devops-engineer", "DevOps Engineer", A_OPS, "intermediate",
  "Keep software shipping: Linux, Git, scripting, containers, CI/CD and monitoring.",
  "DevOps engineers build the pipelines and tools that test, ship and run software, so developers can release often and safely.",
  ["Administer Linux servers and write automation scripts", "Build a CI/CD pipeline", "Run applications in containers and Kubernetes", "Monitor services and respond to alerts"],
  "Computer Fundamentals; some Linux helps.", ["cf", "lnx", "net", "git", "py", "docker", "cicd", "k8s", "iac", "observability"],
  ["cloud-engineer", "platform-engineer", "site-reliability-engineer"], featured=True)
P("platform-engineer", "Platform Engineer", A_OPS, "advanced",
  "Build the internal platform developers use to ship: paved paths, self-service infrastructure and tooling.",
  "Platform engineers turn infrastructure into products for developers: templates, pipelines and self-service tools that make the right way the easy way.",
  ["Design self-service infrastructure for developers", "Operate Kubernetes-based platforms", "Measure developer experience and platform reliability"],
  "Experience in DevOps or backend engineering.", ["lnx?", "git?", "docker", "k8s", "cicd", "iac", "platform", "observability"],
  ["devops-engineer", "site-reliability-engineer"])
P("site-reliability-engineer", "Site Reliability Engineer", A_OPS, "advanced",
  "Keep services fast and available using software: monitoring, incident response and reliability targets.",
  "SREs apply software engineering to operations: they set reliability targets, build monitoring, lead incident response and remove repetitive work.",
  ["Define service level objectives and error budgets", "Build monitoring and alerting that finds real problems", "Run incident response and blameless reviews"],
  "Experience in DevOps, system administration or backend development.", ["lnx", "net", "py", "git", "docker", "k8s", "observability", "sre", "perf?"],
  ["devops-engineer", "performance-engineer", "platform-engineer"])
P("infrastructure-engineer", "Infrastructure Engineer", A_OPS, "intermediate",
  "Build the servers, storage, networks and virtual machines that everything else runs on.",
  "Infrastructure engineers design and maintain compute, storage and network resources, on-premises and in the cloud, and automate how they are provisioned.",
  ["Provision servers, storage and networks automatically", "Run virtualised and cloud infrastructure", "Plan capacity, backups and recovery"],
  "Computer Fundamentals; system administration helps.", ["cf", "lnx", "net", "virtualization", "storage", "cloud", "iac", "scripting"],
  ["system-administrator", "cloud-engineer", "devops-engineer"])

# ---- Software development ------------------------------------------------------------------
P("backend-engineer", "Backend Engineer", A_SW, "beginner",
  "Build the server side of apps: Python, databases, Linux, Git and web APIs, up to a deployed service.",
  "Backend engineers write the code that runs on servers: it stores data, checks who is allowed to do what and answers the requests apps and websites send.",
  ["Write clean, tested Python programs", "Design a relational database and query it with SQL", "Build and deploy a web API", "Work in a team with Git"],
  BEGIN, ["cf", "py", "git", "sql", "lnx", "web?", "api", "testing", "docker"], ["full-stack-engineer", "software-engineer", "database-engineer"], featured=True)
P("frontend-engineer", "Frontend Engineer", A_SW, "beginner",
  "Build the part of websites people see and use: HTML, CSS, JavaScript, accessibility and React.",
  "Frontend engineers turn designs into fast, accessible interfaces that work on every screen and connect them to backend APIs.",
  ["Build responsive, accessible pages", "Write modern JavaScript and TypeScript", "Build an app with React", "Work in a team with Git"],
  BEGIN, ["cf", "web", "git", "js", "ts", "react", "a11y", "testing?"], ["full-stack-engineer", "software-engineer"], featured=True)
P("full-stack-engineer", "Full-Stack Engineer", A_SW, "intermediate",
  "Build complete web applications: the interface, the API, the database and the deployment.",
  "Full-stack engineers work across the whole web application, from the page in the browser to the server and database behind it.",
  ["Build a web interface and the API behind it", "Model data in a relational database", "Deploy and maintain a complete web app"],
  BEGIN, ["cf", "py", "web", "git", "sql", "js", "react", "api", "docker", "fullstack"], ["frontend-engineer", "backend-engineer"])
P("software-engineer", "Software Engineer", A_SW, "beginner",
  "Learn to build software properly: programming, data structures, design, testing and teamwork.",
  "Software engineers design, write, test and maintain software, and work with others to keep it correct and easy to change.",
  ["Solve problems with appropriate data structures and algorithms", "Design code that is easy to test and change", "Write automated tests", "Collaborate through code review"],
  BEGIN, ["cf", "py", "git", "sql", "dsa", "oop", "testing", "cs-theory?", "arch?"], ["backend-engineer", "software-architect", "technical-lead"])
P("software-architect", "Software Architect", A_SW, "professional",
  "Shape how large systems are built: architecture styles, trade-offs, quality attributes and documentation.",
  "Software architects make the high-level design decisions for systems, document them and help teams build software that stays reliable and changeable.",
  ["Compare architecture styles for a given problem", "Document decisions and their trade-offs", "Design for scalability, security and maintainability"],
  "Several years as a software engineer.", ["dsa?", "oop", "arch", "sysdesign", "sec-arch?", "cloud-arch?", "comms"],
  ["software-engineer", "solutions-architect", "technical-lead"])

# ---- Mobile, desktop and games ---------------------------------------------------------------
P("mobile-engineer", "Mobile Engineer", A_APPS, "beginner",
  "Build apps for phones: programming, app design, APIs and publishing to app stores.",
  "Mobile engineers build apps for Android and iOS, often with a cross-platform toolkit, and connect them to backend services.",
  ["Build a cross-platform mobile app", "Connect an app to a web API", "Publish and update an app"],
  BEGIN, ["cf", "py", "git", "flutter", "api?", "testing?"], ["android-engineer", "ios-engineer"])
P("android-engineer", "Android Engineer", A_APPS, "beginner",
  "Build native Android apps with Kotlin: layouts, data, networking and publishing.",
  "Android engineers build and maintain apps for Android phones and tablets using Kotlin and Android's own tools.",
  ["Write Kotlin programs", "Build native Android screens and navigation", "Store data and call APIs from an app"],
  BEGIN, ["cf", "py", "git", "kotlin", "android", "testing?"], ["mobile-engineer", "ios-engineer"])
P("ios-engineer", "iOS Engineer", A_APPS, "beginner",
  "Build native iPhone and iPad apps with Swift.",
  "iOS engineers build and maintain apps for Apple devices using Swift and Apple's frameworks.",
  ["Write Swift programs", "Build native iOS screens", "Store data and call APIs from an app"],
  BEGIN, ["cf", "py", "git", "swift", "ios", "testing?"], ["mobile-engineer", "android-engineer"])
P("desktop-developer", "Desktop Developer", A_APPS, "beginner",
  "Build applications that run on Windows, macOS and Linux computers.",
  "Desktop developers build installable applications for computers, from office tools to creative software.",
  ["Build a desktop application with a graphical interface", "Package and distribute it", "Store data locally and safely"],
  BEGIN, ["cf", "py", "git", "csharp", "desktop", "oop?"], ["software-engineer", "game-developer"])
P("game-developer", "Game Developer", A_APPS, "beginner",
  "Make games: programming, game engines, maths for games and graphics basics.",
  "Game developers program gameplay, physics, interfaces and tools, usually inside a game engine.",
  ["Build a small game in a game engine", "Use vectors and transforms for movement", "Structure game code so it can grow"],
  BEGIN, ["cf", "py", "git", "csharp", "linalg", "game", "graphics?"], ["graphics-engineer", "ar-vr-developer"])

# ---- Quality and performance ------------------------------------------------------------------
P("qa-engineer", "QA Engineer", A_QA, "beginner",
  "Find problems before users do: test design, bug reports, web basics and automation.",
  "QA engineers plan and run tests, report bugs clearly and help teams decide when software is ready to release.",
  ["Design test cases from requirements", "Write clear, reproducible bug reports", "Automate simple tests"],
  BEGIN, ["cf", "web", "sql", "git", "py", "testing", "test-auto?"], ["test-automation-engineer", "performance-engineer"])
P("test-automation-engineer", "Test Automation Engineer", A_QA, "intermediate",
  "Write code that tests code: test frameworks, browser automation and tests in CI pipelines.",
  "Test automation engineers build automated test suites and run them in pipelines so every change is checked.",
  ["Write automated unit, API and browser tests", "Run tests automatically in CI", "Keep test suites fast and reliable"],
  "Basic programming.", ["cf", "py", "web", "git", "testing", "test-auto", "cicd"], ["qa-engineer", "software-engineer"])
P("performance-engineer", "Performance Engineer", A_QA, "advanced",
  "Make systems fast: measure, load-test, find bottlenecks and fix them.",
  "Performance engineers measure how software behaves under load, find what slows it down and work with teams to fix it.",
  ["Design and run load tests", "Find bottlenecks with profiling and monitoring", "Recommend and verify fixes"],
  "Programming and Linux experience.", ["lnx", "py", "sql", "net", "perf", "observability", "db-perf?"], ["site-reliability-engineer", "test-automation-engineer"])

# ---- Data and databases -----------------------------------------------------------------------
P("database-administrator", "Database Administrator", A_DATA, "beginner",
  "Keep databases fast, safe and available: SQL, backups, users, performance and Linux.",
  "Database administrators install and maintain database servers, manage access, run backups and tune performance.",
  ["Write and optimise SQL queries", "Back up and restore databases", "Manage users and permissions", "Monitor and tune a PostgreSQL server"],
  BEGIN, ["cf", "sql", "lnx", "dba", "db-perf", "sec?"], ["database-engineer", "data-engineer"])
P("database-engineer", "Database Engineer", A_DATA, "intermediate",
  "Design databases and the code around them: modelling, performance, NoSQL and migrations.",
  "Database engineers design schemas, choose the right database for each job and make data access fast and reliable.",
  ["Model data for relational and NoSQL databases", "Plan safe schema migrations", "Tune queries and indexes"],
  BEGIN, ["cf", "sql", "py", "git", "db-perf", "nosql", "dba?"], ["database-administrator", "data-engineer", "backend-engineer"])
P("data-engineer", "Data Engineer", A_DATA, "intermediate",
  "Build the pipelines that move and clean data so others can analyse it.",
  "Data engineers collect data from many sources, clean and transform it, and load it into systems where analysts and scientists can use it.",
  ["Build an ETL pipeline in Python", "Model data for analytics", "Schedule and monitor data jobs"],
  "Basic SQL and Python help.", ["cf", "sql", "py", "lnx", "git", "pipelines", "bigdata", "cloud?", "docker?"], ["data-analyst", "ml-engineer", "database-engineer"])
P("data-analyst", "Data Analyst", A_DATA, "beginner",
  "Answer real questions with data: SQL, Python, statistics and clear charts.",
  "Data analysts collect, clean and explore data, then explain what it means to people who make decisions.",
  ["Query and summarise data with SQL", "Process data with Python and pandas", "Apply basic statistics", "Present findings with clear charts"],
  BEGIN, ["cf", "sql", "py", "stats", "pandas", "viz"], ["bi-developer", "data-scientist", "data-engineer"], featured=True)
P("bi-developer", "BI Developer", A_DATA, "intermediate",
  "Turn company data into dashboards and reports people use to make decisions.",
  "BI developers model business data, build dashboards and reports and make sure the numbers are correct.",
  ["Model data for reporting", "Build interactive dashboards", "Check that reported numbers are correct"],
  BEGIN, ["cf", "sql", "stats", "bi", "viz", "py?"], ["data-analyst", "data-engineer"])
P("data-scientist", "Data Scientist", A_DATA, "intermediate",
  "Use statistics and machine learning to find patterns and make predictions from data.",
  "Data scientists frame questions, explore data, build models and explain results honestly, including their limits.",
  ["Explore and clean data with Python", "Choose and evaluate machine learning models", "Communicate results and their uncertainty"],
  "Basic Python helps.", ["cf", "py", "sql", "stats", "pandas", "math-ml", "ml", "viz"], ["data-analyst", "ml-engineer", "ai-researcher"])

# ---- AI and machine learning ----------------------------------------------------------------------
P("ml-engineer", "ML Engineer", A_AI, "intermediate",
  "Build, deploy and maintain machine learning models in real systems.",
  "ML engineers turn models into dependable products: they build training pipelines, serve models and monitor them in production.",
  ["Train and evaluate machine learning models", "Deploy a model behind an API", "Monitor models for drift and errors"],
  "Python programming.", ["cf", "py", "sql", "git", "math-ml", "ml", "dl", "docker", "mlops"], ["data-scientist", "ai-engineer"])
P("ai-engineer", "AI Engineer", A_AI, "intermediate",
  "Build AI systems: machine learning foundations, deep learning and language-model applications.",
  "AI engineers design and build systems that use machine learning and large language models, and evaluate whether they work safely.",
  ["Explain how modern AI models are trained and used", "Build an application on a language model", "Evaluate AI output for quality and safety"],
  "Python programming.", ["cf", "py", "git", "ai", "math-ml", "ml", "dl", "llm", "mlops?"], ["ml-engineer", "ai-application-engineer", "nlp-engineer"])
P("ai-application-engineer", "AI Application Engineer", A_AI, "beginner",
  "Build useful apps on top of AI models: APIs, prompts, retrieval and evaluation.",
  "AI application engineers connect language models to real products: they design prompts, connect data and tools, and test results.",
  ["Call AI model APIs from your own code", "Ground model answers in your own data", "Test and evaluate AI features"],
  BEGIN, ["cf", "py", "git", "web?", "api", "llm", "testing?"], ["ai-engineer", "backend-engineer"])
P("ai-video-creator", "AI Video Creator", A_AI, "beginner",
  "Make films, adverts and social videos with generative AI, from script to published portfolio.",
  "AI video creators plan stories, generate footage with AI tools, edit and sound-design it, and publish it responsibly for brands, clients and their own channels.",
  ["Plan short films and adverts with scripts, storyboards and shot lists", "Generate consistent footage with AI video tools and ComfyUI", "Edit, mix and export finished videos for every platform", "Publish responsibly with disclosure and licensed assets"],
  BEGIN, ["cf", "aivideo", "py?", "llm?", "comms?"], ["ai-application-engineer"])
P("ai-researcher", "AI Researcher", A_AI, "expert",
  "Push AI forward: mathematics, deep learning, research methods and reproducible experiments.",
  "AI researchers study how learning systems work, propose new methods and test them with careful, reproducible experiments.",
  ["Read and reproduce published results", "Design and run controlled experiments", "Write up research clearly"],
  "Strong programming and mathematics.", ["py", "math-ml", "linalg", "ml", "dl", "research", "nlp?", "cv?"], ["ml-engineer", "research-software-engineer"])
P("nlp-engineer", "NLP Engineer", A_AI, "advanced",
  "Build systems that work with human language: text processing, language models and evaluation.",
  "NLP engineers build software that understands, classifies, searches or generates text, and measure how well it works.",
  ["Process and represent text for machine learning", "Fine-tune or adapt language models", "Evaluate language systems fairly"],
  "Python and machine learning basics.", ["py", "math-ml", "ml", "dl", "nlp", "llm"], ["ai-engineer", "ai-researcher"])
P("computer-vision-engineer", "Computer Vision Engineer", A_AI, "advanced",
  "Build systems that understand images and video.",
  "Computer vision engineers build software that detects, recognises and tracks things in images and video, from quality control to robotics.",
  ["Process images with classical techniques", "Train deep learning models for vision tasks", "Deploy a vision model on real data"],
  "Python and machine learning basics.", ["py", "linalg", "math-ml", "ml", "dl", "cv", "robotics?"], ["ai-engineer", "robotics-engineer"])

# ---- Cybersecurity -----------------------------------------------------------------------------
P("cybersecurity-analyst", "Cybersecurity Analyst", A_SEC, "beginner",
  "Learn to defend systems: networks, Linux and security basics first, then monitoring and incident response.",
  "Cybersecurity analysts watch for attacks, investigate alerts and help fix weaknesses before someone uses them.",
  ["Explain how networks carry traffic and where attacks happen", "Investigate a Linux system from the command line", "Triage alerts and follow an incident response process"],
  BEGIN, ["cf", "net", "lnx", "sec", "py?", "netsec", "soc"], ["soc-analyst", "security-engineer", "digital-forensics-analyst"], featured=True)
P("soc-analyst", "SOC Analyst", A_SEC, "beginner",
  "Work in a security operations centre: monitor alerts, investigate incidents and escalate threats.",
  "SOC analysts watch security tools around the clock, separate real attacks from noise and start the response.",
  ["Read logs and alerts from security tools", "Investigate and document an incident", "Escalate with clear evidence"],
  BEGIN, ["cf", "net", "lnx", "sec", "netsec", "soc", "forensics?"], ["cybersecurity-analyst", "digital-forensics-analyst"])
P("security-engineer", "Security Engineer", A_SEC, "intermediate",
  "Build security into systems: hardening, identity, network security, cloud security and automation.",
  "Security engineers design and run the controls that protect systems: secure configurations, identity, monitoring and automated checks.",
  ["Harden servers and networks", "Set up identity and access controls", "Automate security checks in pipelines"],
  "Networking and Linux basics.", ["cf", "net", "lnx", "py", "sec", "netsec", "iam", "cloudsec", "appsec?"], ["cybersecurity-analyst", "security-architect", "application-security-engineer"])
P("application-security-engineer", "Application Security Engineer", A_SEC, "intermediate",
  "Help developers write secure software: common vulnerabilities, secure code review and testing.",
  "Application security engineers find and prevent weaknesses in software, review code and teach teams to build securely.",
  ["Find common web vulnerabilities in code", "Recommend and verify fixes", "Add security testing to development"],
  "Programming and web basics.", ["cf", "py", "web", "sql", "git", "net", "sec", "appsec", "pentest?"], ["security-engineer", "penetration-tester"])
P("penetration-tester", "Penetration Tester (authorised labs)", A_SEC, "intermediate",
  "Learn how attackers work so you can find weaknesses first, always with permission and in legal labs.",
  "Penetration testers are hired to test systems the way an attacker would, with written permission, and report how to fix what they find. All practice in this path uses your own machines or legal practice targets.",
  ["Plan a test within an agreed, written scope", "Find and explain common vulnerabilities in lab systems", "Write a report with clear fixes"],
  "Networking, Linux and security basics.", ["cf", "net", "lnx", "py", "web", "sec", "netsec", "appsec", "pentest"], ["application-security-engineer", "security-engineer"])
P("security-architect", "Security Architect", A_SEC, "professional",
  "Design security for whole organisations: architecture, identity, cloud and risk.",
  "Security architects design how an organisation's systems are protected, set security standards and review designs for risk.",
  ["Design layered security for a system", "Assess and prioritise risks", "Set security standards teams can follow"],
  "Several years in security or infrastructure.", ["sec?", "netsec", "iam", "cloudsec", "sec-arch", "grc", "comms"], ["security-engineer", "cloud-architect", "enterprise-architect"])
P("digital-forensics-analyst", "Digital Forensics Analyst", A_SEC, "intermediate",
  "Investigate what happened on a computer after an incident, preserving evidence properly.",
  "Digital forensics analysts collect and examine evidence from computers, phones and networks, and document findings so they stand up to scrutiny.",
  ["Collect and preserve digital evidence correctly", "Rebuild a timeline of events from artefacts", "Write a clear forensic report"],
  "Operating system and security basics.", ["cf", "lnx", "net", "sec", "forensics", "soc", "malware?"], ["soc-analyst", "malware-analyst"])
P("malware-analyst", "Malware Analyst", A_SEC, "advanced",
  "Understand how malicious software works, safely, in an isolated lab, and how to detect it.",
  "Malware analysts examine malicious programs in isolated labs to understand what they do and write detections that stop them.",
  ["Set up an isolated analysis lab", "Analyse malware behaviour safely", "Write detection rules from findings"],
  "Security, operating system and programming basics.", ["lnx", "net", "py", "sec", "c", "comp-arch", "malware", "reverse"], ["reverse-engineer", "digital-forensics-analyst"])
P("reverse-engineer", "Reverse Engineer", A_SEC, "advanced",
  "Work out how compiled software works from the inside: assembly, debuggers and disassemblers.",
  "Reverse engineers study compiled programs to understand them, for security research, compatibility or malware analysis.",
  ["Read assembly code", "Use a debugger and a disassembler", "Explain what an unknown program does"],
  "Programming in C helps.", ["cf", "py", "c", "comp-arch", "reverse", "malware?"], ["malware-analyst", "firmware-engineer"])
P("iam-engineer", "IAM Engineer", A_SEC, "intermediate",
  "Control who can access what: identity, single sign-on, multi-factor authentication and access reviews.",
  "IAM engineers run identity systems: accounts, groups, single sign-on, multi-factor authentication and the rules for who gets access.",
  ["Design roles and access rules", "Set up single sign-on and multi-factor authentication", "Run access reviews"],
  "IT administration or security basics.", ["cf", "net", "sec", "winadmin", "iam", "cloudsec?"], ["security-engineer", "windows-administrator"])
P("security-grc-specialist", "Security GRC Specialist", A_SEC, "intermediate",
  "Manage security governance, risk and compliance: policies, risk assessments and audits.",
  "GRC specialists turn laws, standards and risks into policies and controls, and check that the organisation follows them.",
  ["Run a security risk assessment", "Write security policies people can follow", "Prepare for an audit"],
  BEGIN, ["cf", "sec", "grc", "comms", "pm?"], ["security-architect", "it-consultant"])

# ---- Hardware, embedded and emerging tech --------------------------------------------------------
P("embedded-engineer", "Embedded Engineer", A_HW, "intermediate",
  "Program the small computers inside devices: C, electronics and microcontrollers.",
  "Embedded engineers write software for microcontrollers in devices from thermostats to cars, working close to the hardware.",
  ["Write C for microcontrollers", "Read datasheets and use hardware peripherals", "Debug software running on a device"],
  "Programming basics.", ["cf", "py", "c", "electronics", "comp-arch", "embedded", "git?"], ["firmware-engineer", "iot-engineer", "robotics-engineer"])
P("firmware-engineer", "Firmware Engineer", A_HW, "advanced",
  "Write the low-level software that starts and controls hardware.",
  "Firmware engineers write the code stored on chips that boots devices and controls their hardware, where reliability and size matter most.",
  ["Write and debug firmware in C", "Work with bootloaders and hardware drivers", "Update firmware safely in the field"],
  "C and embedded basics.", ["c", "electronics", "comp-arch", "embedded", "firmware", "reverse?"], ["embedded-engineer", "computer-hardware-engineer"])
P("iot-engineer", "IoT Engineer", A_HW, "intermediate",
  "Connect devices to the internet: sensors, networks, cloud services and security.",
  "IoT engineers build connected devices and the systems that collect and use their data, from sensors to dashboards.",
  ["Build a connected sensor device", "Send device data to a cloud service", "Secure devices and their data"],
  "Programming basics.", ["cf", "py", "net", "c", "embedded", "iot", "cloud?", "sec?"], ["embedded-engineer", "industrial-ot-engineer"])
P("robotics-engineer", "Robotics Engineer", A_HW, "advanced",
  "Build robots that sense, plan and act: programming, maths, embedded systems and ROS 2.",
  "Robotics engineers combine software, electronics and mechanics so machines can perceive their surroundings and act on their own.",
  ["Program a robot with ROS 2", "Use sensors for localisation and mapping", "Plan and control robot motion"],
  "Programming and maths basics.", ["cf", "py", "lnx", "cpp", "linalg", "embedded", "robotics", "cv?"], ["embedded-engineer", "computer-vision-engineer"])
P("computer-hardware-engineer", "Computer Hardware Engineer", A_HW, "advanced",
  "Design computer hardware: digital electronics, computer architecture and hardware description languages.",
  "Computer hardware engineers design processors, boards and devices, and test that they work as intended.",
  ["Design digital circuits", "Explain how a processor executes instructions", "Describe hardware in an HDL and simulate it"],
  "Maths and programming basics.", ["cf", "c", "electronics", "comp-arch", "hw-design", "embedded?"], ["firmware-engineer", "embedded-engineer"])
P("graphics-engineer", "Graphics Engineer", A_HW, "advanced",
  "Make images on screen fast: linear algebra, rendering pipelines and GPU programming.",
  "Graphics engineers write the rendering code behind games, films, design tools and visualisations.",
  ["Use linear algebra for 3D transforms", "Explain and program a rendering pipeline", "Optimise rendering for real time"],
  "Programming and maths basics.", ["py", "cpp", "linalg", "graphics", "game?"], ["game-developer", "ar-vr-developer"])
P("ar-vr-developer", "AR/VR Developer", A_HW, "intermediate",
  "Build augmented and virtual reality experiences.",
  "AR/VR developers build interactive 3D experiences for headsets and phones, from training simulations to games.",
  ["Build an interactive 3D scene", "Handle input and movement in VR", "Design for comfort and accessibility"],
  "Programming basics.", ["cf", "py", "csharp", "linalg", "game", "arvr"], ["game-developer", "graphics-engineer"])
P("blockchain-engineer", "Blockchain Engineer", A_HW, "intermediate",
  "Understand and build on distributed ledgers: cryptography basics, smart contracts and security.",
  "Blockchain engineers build applications on distributed ledgers and smart-contract platforms, where security mistakes are costly.",
  ["Explain how a blockchain reaches agreement", "Write and test a simple smart contract", "Recognise common smart-contract vulnerabilities"],
  "Programming basics.", ["cf", "py", "web", "git", "sec", "js", "blockchain"], ["backend-engineer", "fintech-engineer"])
P("gis-developer", "GIS Developer", A_HW, "intermediate",
  "Build software for maps and location data.",
  "GIS developers build tools that store, analyse and display location data, from delivery routing to environmental monitoring.",
  ["Work with spatial data formats and coordinate systems", "Run spatial queries in a database", "Build an interactive web map"],
  "Programming basics.", ["cf", "py", "sql", "web", "gis", "viz?"], ["data-analyst", "backend-engineer"])
P("hpc-engineer", "HPC Engineer", A_HW, "advanced",
  "Run big computations fast on clusters: Linux, parallel programming and performance.",
  "HPC engineers build and use computing clusters for science and engineering, and make programs run in parallel efficiently.",
  ["Run jobs on a Linux cluster", "Write parallel programs", "Measure and improve performance"],
  "Programming and Linux basics.", ["cf", "lnx", "py", "c", "sci-py", "hpc", "perf?"], ["research-software-engineer", "quantum-computing-researcher"])
P("quantum-computing-researcher", "Quantum Computing Researcher", A_HW, "expert",
  "Study quantum computing: linear algebra, quantum circuits, algorithms and research methods.",
  "Quantum computing researchers develop and test quantum algorithms and study how to make quantum hardware useful.",
  ["Describe qubits, gates and measurement with linear algebra", "Build and simulate quantum circuits", "Read and reproduce quantum computing research"],
  "Strong mathematics.", ["py", "linalg", "discrete", "quantum", "research", "hpc?"], ["hpc-engineer", "ai-researcher"])

# ---- Industry specialisms ---------------------------------------------------------------------
P("fintech-engineer", "FinTech Engineer", A_IND, "intermediate",
  "Build software for money: payments, accounts, security and regulation.",
  "FinTech engineers build systems that move and record money, where correctness, security and audit trails are essential.",
  ["Model money and transactions correctly", "Build secure payment-style APIs", "Explain the rules financial software must follow"],
  "Programming basics.", ["cf", "py", "sql", "git", "sec", "api", "fintech"], ["backend-engineer", "blockchain-engineer"])
P("healthtech-engineer", "HealthTech Engineer", A_IND, "intermediate",
  "Build software for healthcare, where privacy, safety and interoperability matter.",
  "HealthTech engineers build systems for clinics, patients and researchers, protecting sensitive data and exchanging it in standard formats.",
  ["Protect sensitive health data", "Exchange data using healthcare standards", "Design software with patient safety in mind"],
  "Programming basics.", ["cf", "py", "sql", "web", "sec", "api", "healthtech"], ["backend-engineer", "data-engineer"])
P("industrial-ot-engineer", "Industrial/OT Engineer", A_IND, "intermediate",
  "Work with the computers that run factories and utilities: control systems, networks and OT security.",
  "Industrial and OT engineers keep control systems in factories, power and water plants running safely and securely.",
  ["Explain how industrial control systems work", "Segment and monitor OT networks", "Apply safety-first security practices"],
  "Networking basics.", ["cf", "net", "lnx", "sec", "embedded?", "iot", "ot"], ["iot-engineer", "security-engineer"])
P("automotive-software-engineer", "Automotive Software Engineer", A_IND, "advanced",
  "Write software for vehicles: embedded C and C++, real-time systems and safety standards.",
  "Automotive software engineers build the software inside cars, from engine control to driver assistance, under strict safety rules.",
  ["Write embedded C/C++ for vehicle systems", "Explain vehicle networks and real-time constraints", "Follow safety-focused development practices"],
  "Programming basics.", ["cf", "c", "cpp", "embedded", "auto", "testing"], ["embedded-engineer", "robotics-engineer"])

# ---- Product, management and leadership -------------------------------------------------------------
P("technical-product-manager", "Technical Product Manager", A_LEAD, "intermediate",
  "Decide what to build and why, working closely with engineers.",
  "Technical product managers understand users and technology well enough to choose the right problems, set priorities and guide a team to good outcomes.",
  ["Turn user problems into a clear product plan", "Write requirements engineers can build from", "Measure whether a product works"],
  "Some technical background helps.", ["cf", "web", "sql", "product", "agile", "comms"], ["it-project-manager", "technology-entrepreneur"])
P("it-project-manager", "IT Project Manager", A_LEAD, "intermediate",
  "Deliver IT projects on time: planning, risks, budgets, teams and agile methods.",
  "IT project managers plan and run technology projects, coordinate people, manage risks and keep stakeholders informed.",
  ["Plan a project with scope, schedule and budget", "Run an agile team", "Manage risks and stakeholders"],
  BEGIN, ["cf", "pm", "agile", "comms", "net?", "sec?"], ["technical-product-manager", "engineering-manager"])
P("it-consultant", "IT Consultant", A_LEAD, "advanced",
  "Advise organisations on technology: analyse problems, recommend solutions and guide change.",
  "IT consultants study how organisations use technology, recommend improvements and help put them in place.",
  ["Analyse an organisation's technology needs", "Recommend options with costs and risks", "Present recommendations clearly"],
  "Experience in an IT role.", ["cf", "net", "sec", "cloud", "consulting", "comms", "pm?"], ["solutions-architect", "enterprise-architect"])
P("solutions-architect", "Solutions Architect", A_LEAD, "professional",
  "Design technology solutions for business problems and explain them to engineers and customers.",
  "Solutions architects turn business requirements into technical designs, choose components and stay with the project until it works.",
  ["Translate requirements into a solution design", "Compare build, buy and cloud options", "Present designs to technical and business audiences"],
  "Several years as an engineer.", ["cloud", "sysdesign", "solutions", "cloud-arch", "sec?", "comms"], ["cloud-architect", "software-architect", "enterprise-architect"])
P("enterprise-architect", "Enterprise Architect", A_LEAD, "professional",
  "Align an organisation's technology with its strategy: capabilities, roadmaps and standards.",
  "Enterprise architects map how business capabilities, applications, data and infrastructure fit together, and plan how they should change.",
  ["Map business capabilities to systems", "Build a technology roadmap", "Set and govern architecture standards"],
  "Senior experience in architecture.", ["solutions", "ent-arch", "sec-arch?", "cloud-arch?", "comms"], ["solutions-architect", "security-architect"])
P("technical-lead", "Technical Lead", A_LEAD, "professional",
  "Lead a team's technical work: design decisions, code review, mentoring and delivery.",
  "Technical leads guide how a team builds software: they make design calls, review code, mentor others and keep delivery on track.",
  ["Make and explain technical decisions for a team", "Run effective code reviews", "Mentor other engineers"],
  "Several years as an engineer.", ["git?", "testing?", "arch", "sysdesign", "lead", "comms"], ["engineering-manager", "software-architect"])
P("engineering-manager", "Engineering Manager", A_LEAD, "professional",
  "Lead engineers as people: hiring, growth, feedback, planning and team health.",
  "Engineering managers help engineers do their best work: they hire, coach, plan with product partners and keep the team healthy.",
  ["Run effective one-to-ones and feedback", "Plan work with product and stakeholders", "Build a healthy, productive team"],
  "Experience as an engineer or technical lead.", ["agile", "pm", "lead", "mgmt", "comms"], ["technical-lead", "it-project-manager"])
P("technology-entrepreneur", "Technology Entrepreneur", A_LEAD, "beginner",
  "Start a technology business: find a real problem, build a first product and find customers.",
  "Technology entrepreneurs build companies around products: they test ideas with customers, build lean first versions and grow from there.",
  ["Test a business idea with real customers", "Build a simple first version of a product", "Plan how the business makes money"],
  BEGIN, ["cf", "web", "py?", "product", "startup", "comms"], ["technical-product-manager", "it-consultant"])
P("research-software-engineer", "Research Software Engineer", A_LEAD, "intermediate",
  "Write reliable software for research: scientific Python, data, testing and reproducibility.",
  "Research software engineers build and maintain the software scientists use, so results are correct and can be reproduced.",
  ["Write tested, documented scientific code", "Make analyses reproducible", "Process large research datasets"],
  "Programming basics.", ["cf", "py", "git", "lnx", "sql?", "testing", "sci-py", "research", "hpc?"], ["hpc-engineer", "data-scientist", "ai-researcher"])


def build():
    used = Counter()
    out = []
    for p in PATHS:
        steps = []
        for key in p["steps"]:
            optional = key.endswith("?")
            key = key.rstrip("?")
            if key in EXISTING:
                st = {"course": EXISTING[key]}
            else:
                title, school = PLANNED[key]
                st = {"title": title, "division": school, "note": "Coming soon."}
                if not optional:
                    used[key] += 1
            if optional:
                st["optional"] = True
            steps.append(st)
        rec = {k: p[k] for k in ("slug", "title", "area", "level", "summary", "description", "outcomes", "entry", "related")}
        rec["roles"] = [p["title"]] if p["slug"] != "start-in-tech" else ["Any IT direction"]
        if p["featured"]:
            rec["featured"] = True
        rec["steps"] = steps
        out.append(rec)
    return out, used


if __name__ == "__main__":
    paths, used = build()
    slugs = [p["slug"] for p in paths]
    assert len(slugs) == len(set(slugs)), "duplicate slug"
    for p in paths:
        for r in p["related"]:
            assert r in slugs, (p["slug"], r)
    out = sys.argv[1] if len(sys.argv) > 1 else "curriculum/paths.json"
    json.dump({"schema": 1, "paths": paths}, open(out, "w"), indent=1, ensure_ascii=False)
    print(len(paths), "paths;", sum(1 for p in paths if p["slug"] != "start-in-tech"), "from the blueprint")
    print("Most-needed planned courses (required in N paths):")
    for k, n in used.most_common(25):
        print(f"  {n:2d}  {PLANNED[k][0]}  ({PLANNED[k][1]})")
